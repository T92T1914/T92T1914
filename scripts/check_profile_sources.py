"""Check that no section of the profile README has gone stale.

Every pinned link in README.md is listed in assets/profile-sources.json, grouped by
section and repository, with the head I last reviewed. The explainer inputs in
assets/profile-explainers-input.json are listed the same way. For each group this
script asks the GitHub API what changed between the reviewed head and the default
branch of that repository. A section is stale when its README or any path it cites
changed after the reviewed head.

A pinned link always resolves, so a link checker cannot see this kind of drift.

The measured results table is checked against assets/profile-results.json: each row
must show what its record says, and the record must quote the results file.

--check     read the manifest, the README and the explainer inputs, then compare
--generate  write the manifest from the README and the explainer inputs. A section's
            reviewed head is the newest commit it cites today.

Set GITHUB_TOKEN, or GH_TOKEN, to read with a higher rate limit. The script only reads.

Exit codes: 0 nothing is stale, 1 a section is stale or the manifest does not match
the README or the inputs, 2 a read was refused, rate limited or failed, so the check
could not finish.
"""

import argparse
import base64
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
README = "README.md"
INPUTS = "assets/profile-explainers-input.json"
MANIFEST = "assets/profile-sources.json"
RESULTS = "assets/profile-results.json"
CELLS = ("project", "metric", "value", "hardware", "baseline")
SLOT = re.compile(r"\{(\d)\}")
NUMBER = re.compile(r"\d+(?:[,.]\d+)*(?:e-?\d+)?")
OWNER = "T92T1914"
API = "https://api.github.com"
OK, STALE, REFUSED = 0, 1, 2
COMPARE_FILE_LIMIT = 300  # the compare endpoint lists at most this many files
PAGE = 100  # files asked for on each page of a compare

END = r"[^\s\"')\]>`*<]+"  # a link ends at a space, a quote, a bracket or a backtick
PINNED = re.compile(
    r"https?://(?:www\.)?(?:github\.com/" + OWNER + r"/(?P<repo>[\w.-]+)/"
    r"(?P<kind>blob|tree|commit|releases/tag)/(?P<ref>" + END + r")"
    r"|raw\.githubusercontent\.com/" + OWNER + r"/(?P<rawrepo>[\w.-]+)/"
    r"(?P<rawref>[0-9a-fA-F]{7,40})/(?P<rawpath>" + END + r"))",
    re.IGNORECASE,
)
SHA = re.compile(r"^[0-9a-fA-F]{7,40}$")


class Refused(Exception):
    """A read the API refused, rate limited or could not complete."""


class Missing(Exception):
    """A commit or repository the API says does not exist."""


def diff_too_slow(error):
    """Say whether a 422 means GitHub could not build the diff in time."""
    try:
        body = json.loads(error.read().decode("utf-8"))
        return any(item.get("field") == "diff" and item.get("code") == "not_available"
                   for item in body["errors"])
    except (AttributeError, KeyError, OSError, TypeError, ValueError):
        return False


def http_get(path):
    """Read one API path and return the decoded JSON. Tests replace this function."""
    request = urllib.request.Request(API + path, headers={
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "profile-source-check",
    })
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        request.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except ValueError as error:
        raise Refused(f"unreadable answer on {path}: {error}") from error
    except urllib.error.HTTPError as error:
        if error.code in (401, 403, 429):
            raise Refused(f"{error.code} on {path}") from error
        if error.code == 422 and diff_too_slow(error):
            raise Refused(f"422 on {path}: the diff took too long to generate") from error
        if error.code in (404, 422):
            raise Missing(f"{error.code} on {path}") from error
        raise Refused(f"{error.code} on {path}") from error
    except (urllib.error.URLError, TimeoutError) as error:
        raise Refused(f"no answer on {path}: {error}") from error


def split_ref(kind, ref):
    """Return the sha or tag and the cited path of one pinned link."""
    ref = re.split(r"[#?]", ref, maxsplit=1)[0].rstrip(".,;")
    if kind == "releases/tag" or kind == "commit":
        return ref.lower() if kind == "commit" else ref, ""
    head, _, path = ref.partition("/")
    return head.lower(), urllib.parse.unquote(path)


def readme_pins(text):
    """Return the pinned links of the README as dicts, in order, with their section."""
    pins, heading, seen = [], "", set()  # seen holds (section, url) pairs
    fenced = False
    for line in text.split("\n"):
        if line.startswith("```"):
            fenced = not fenced
        heading_match = None if fenced else re.match(r"#{1,3} (.+)", line)
        if heading_match:
            heading = heading_match.group(1).strip()
        for match in PINNED.finditer(line):
            url = re.split(r"[#?]", match.group(0), maxsplit=1)[0].rstrip(".,;")
            if (heading, url) in seen:
                continue
            seen.add((heading, url))
            if match.group("repo"):
                kind = match.group("kind")
                repo = match.group("repo")
                ref, path = split_ref(kind, match.group("ref"))
            else:
                kind, repo = "raw", match.group("rawrepo")
                ref = match.group("rawref").lower()
                path = urllib.parse.unquote(
                    re.split(r"[#?]", match.group("rawpath"), maxsplit=1)[0].rstrip(".,;"))
            if kind in ("blob", "tree", "raw") and not SHA.match(ref):
                continue  # a branch name is not a pin
            pins.append({"section": heading, "repository": repo, "kind": kind,
                         "ref": ref, "path": path, "url": url})
    return pins


def newest(repo, shas, cache):
    """Return the full sha of the newest commit among the cited shas."""
    best = None
    for sha in sorted(shas):
        key = (repo, sha)
        if key not in cache:
            data = http_get(f"/repos/{OWNER}/{repo}/commits/{sha}")
            cache[key] = (data["commit"]["committer"]["date"], data["sha"])
        if best is None or cache[key] > best:
            best = cache[key]
    return best[1]


def build_manifest(readme_text, inputs):
    cache, sections = {}, []
    groups = {}
    for pin in readme_pins(readme_text):
        groups.setdefault((pin["section"], pin["repository"]), []).append(pin)
    for (heading, repo), pins in groups.items():
        shas = {p["ref"] for p in pins}  # a release tag resolves to its commit
        paths = ["README.md"] + sorted({p["path"] for p in pins if p["path"]} - {"README.md"})
        entry = {"section": heading, "repository": repo,
                 "reviewed_head": newest(repo, shas, cache),
                 "paths": paths,
                 "pins": [{"url": p["url"], "kind": p["kind"], "ref": p["ref"],
                           "path": p["path"]} for p in pins]}
        sections.append(entry)
    explainers = [{"id": p["id"], "repository": p["repository"],
                   "reviewed_head": p["source_revision"], "paths": list(p["source_paths"])}
                  for p in inputs["projects"]]
    return {"schema_version": 1, "owner": OWNER, "readme": README, "inputs": INPUTS,
            "sections": sections, "explainers": explainers}


def changed_since(repo, base, default_branch, cache):
    """Return the set of file names changed after base on the default branch."""
    key = (repo, base)
    if key not in cache:
        names, count, status = set(), 0, ""
        for page in range(1, COMPARE_FILE_LIMIT // PAGE + 1):
            data = http_get(f"/repos/{OWNER}/{repo}/compare/{base}...{default_branch}"
                            f"?per_page={PAGE}&page={page}")
            status = data["status"]
            files = data.get("files", [])
            count += len(files)
            for item in files:
                names.add(item["filename"])
                if item.get("previous_filename"):
                    names.add(item["previous_filename"])
            if len(files) < PAGE:
                break
        cache[key] = (names, count >= COMPARE_FILE_LIMIT, status)
    return cache[key]


def cited_paths_changed(paths, names):
    hits = []
    for path in paths:
        prefix = path.rstrip("/") + "/"
        if any(name == path or name.startswith(prefix) for name in names):
            hits.append(path)
    return hits


def result_url(row, head):
    return f"https://github.com/{OWNER}/{row['repository']}/blob/{head}/{row['path']}"


def full_sections(readme_text, repo):
    """Return the headings of the project sections that link the repository."""
    link = re.compile(rf"(?:github\.com/{OWNER}|{OWNER.lower()}\.github\.io)/"
                      rf"{re.escape(repo)}(?![\w-])", re.IGNORECASE)
    heading, found, fenced = None, [], False
    for line in readme_text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        elif not fenced and line.startswith("### "):
            heading = line[4:].strip()
        elif not fenced and line.startswith(("# ", "## ")):
            title = line.lstrip("#").strip()
            heading = title if title.lower().replace(" ", "-") == repo else None
        if heading and link.search(line) and heading not in found:
            found.append(heading)
    return found


def check_results(readme_text, results, manifest):
    """Return (bad, refused, checked) for the measured results table.

    A row passes when the README shows it cell for cell, every number in its cells
    appears in its quoted evidence, and the evidence is in the results file at the
    reviewed head. Each number in the value and the baseline is also put into a slot
    of a quote from that file, and the filled quote has to be there, so a swapped or
    changed number fails. The words around the numbers are not checked.
    """
    bad, refused, checked = [], [], []
    heading = results["heading"]
    heads = {e["repository"]: e["reviewed_head"] for e in manifest["sections"]
             if e["section"] == heading}
    table, inside = [], False
    for line in readme_text.splitlines():
        if line.startswith("## "):
            inside = line[3:].strip() == heading
        elif inside and "|" in line:
            table.append(line.strip())
    expected = []
    for row in results["rows"]:
        label, already = f"Result {row['project']}", len(bad)
        head = heads.get(row["repository"])
        if head is None:
            bad.append(f"{label}: the manifest has no reviewed head for it under {heading}")
            continue
        cells = [row[name] for name in CELLS]
        expected.append("| " + " | ".join(cells) + f" | [file]({result_url(row, head)}) |")
        if expected[-1] not in table:
            bad.append(f"{label}: the README row differs from the record")
        quoted = set(NUMBER.findall(" ".join(row["evidence"])))
        templates = []
        for name in ("value", "baseline"):
            numbers = NUMBER.findall(row[name])
            slots = set()
            for template in row.get("binds", {}).get(name, []):
                for index in map(int, SLOT.findall(template)):
                    slots.add(index)
                if slots and max(slots) >= len(numbers):
                    bad.append(f"{label}: a {name} quote has more slots than the cell has numbers")
                    break
                templates.append(SLOT.sub(lambda m: numbers[int(m.group(1))], template))
            loose = [n for index, n in enumerate(numbers) if index not in slots]
            if loose:
                bad.append(f"{label}: the {name} number {', '.join(loose)} is not tied to a quote")
        unsupported = [n for cell in cells for n in NUMBER.findall(cell) if n not in quoted]
        if unsupported:
            bad.append(f"{label}: no quoted evidence holds " + ", ".join(unsupported))
        try:
            data = http_get(f"/repos/{OWNER}/{row['repository']}/contents/"
                            f"{urllib.parse.quote(row['path'])}?ref={head}")
            text = " ".join(base64.b64decode(data["content"]).decode("utf-8").split())
        except Missing:
            bad.append(f"{label}: {row['path']} is not in the reviewed head")
            continue
        except (Refused, KeyError, TypeError, ValueError) as error:
            refused.append(f"{label}: read refused or unreadable ({error!r})")
            continue
        absent = [quote for quote in row["evidence"] + templates
                  if " ".join(quote.split()) not in text]
        if absent or not row["evidence"]:
            bad.append(f"{label}: {row['path']} at {head[:7]} does not say: "
                       + (absent[0] if absent else "(no evidence listed)"))
        elif len(bad) == already:
            checked.append(f"match  {label} against {row['path']} at {head[:7]}")
    measured = {row["repository"] for row in results["rows"]}
    for repo in results.get("line_only", []):
        for section in full_sections(readme_text, repo):
            if repo not in measured:
                bad.append(f"README section {section} is a full section for {repo}, "
                           "which has no measured result in the record")
    for line in table[2:]:
        if line not in expected:
            bad.append(f"The results table has a row the record does not list: {line}")
    return bad, refused, checked


def check(readme_text, inputs, manifest, results=None):
    """Return (exit code, report lines)."""
    lines, stale, refused, bad = [], [], [], []
    listed = {(entry["section"], pin["url"]) for entry in manifest["sections"]
              for pin in entry["pins"]}
    found = {(pin["section"], pin["url"]) for pin in readme_pins(readme_text)}
    for section, url in sorted(found - listed):
        bad.append(f"README section {section} pins a link the manifest does not list: {url}")
    for section, url in sorted(listed - found):
        bad.append(f"The manifest lists a link README section {section} no longer has: {url}")
    for entry in manifest["sections"]:
        for pin in entry["pins"]:
            if pin["path"] and pin["path"] not in entry["paths"]:
                bad.append(f"Section {entry['section']} does not list the path of {pin['url']}")
    by_id = {entry["id"]: entry for entry in manifest["explainers"]}
    for project in inputs["projects"]:
        entry = by_id.get(project["id"])
        if entry is None:
            bad.append(f"Explainer {project['id']} is not in the manifest")
        elif (entry["reviewed_head"] != project["source_revision"]
              or entry["repository"] != project["repository"]
              or entry["paths"] != list(project["source_paths"])):
            bad.append(f"Explainer {project['id']} differs from the manifest")
    branches, compares = {}, {}
    groups = [(f"README section {e['section']}", e) for e in manifest["sections"]]
    groups += [(f"Explainer {e['id']}", e) for e in manifest["explainers"]]
    for label, entry in groups:
        repo = entry["repository"]
        if "id" in entry and f"explainers/{entry['id']}-obscur-wide.png" not in readme_text:
            lines.append(f"skip   {label} ({repo}): the README does not show its figure")
            continue
        try:
            if repo not in branches:
                branches[repo] = http_get(f"/repos/{OWNER}/{repo}")["default_branch"]  # KeyError is refused
            names, truncated, status = changed_since(
                repo, entry["reviewed_head"], branches[repo], compares)
        except (Refused, KeyError, TypeError) as error:
            refused.append(f"{label}: read refused or unreadable ({error!r})")
            continue
        except Missing as error:
            bad.append(f"{label}: reviewed head or repository not found ({error})")
            continue
        hits = cited_paths_changed(sorted(set(entry["paths"]) | {"README.md"}), names)
        if status not in ("ahead", "identical"):
            stale.append(f"{label} ({repo}): the reviewed head {entry['reviewed_head'][:7]} is "
                         f"not an ancestor of {branches[repo]} (compare says {status})")
        elif truncated:
            stale.append(f"{label} ({repo}): the compare lists {COMPARE_FILE_LIMIT} files, "
                         "so the check cannot prove no cited path changed")
        elif hits:
            stale.append(f"{label} ({repo}): changed after {entry['reviewed_head'][:7]}: "
                         + ", ".join(hits))
        else:
            lines.append(f"fresh  {label} ({repo}) at {entry['reviewed_head'][:7]}")
    if results is None:
        if (re.search(r"(?m)^## Measured results\s*$", readme_text)
                or any(e["section"] == "Measured results" for e in manifest["sections"])):
            bad.append(f"The README has a results table and {RESULTS} is missing")
    else:
        result_bad, result_refused, checked = check_results(readme_text, results, manifest)
        lines += checked
        bad += result_bad
        refused += result_refused
    for item in stale:
        lines.append("STALE  " + item)
    for item in bad:
        lines.append("BAD    " + item)
    for item in refused:
        lines.append("REFUSED " + item)
    if refused:
        return REFUSED, lines
    return (STALE if stale or bad else OK), lines


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--generate", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    root = args.root
    readme_text = (root / README).read_text(encoding="utf-8")
    inputs = json.loads((root / INPUTS).read_text(encoding="utf-8"))
    try:
        if args.generate:
            manifest = build_manifest(readme_text, inputs)
            (root / MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n",
                                         encoding="utf-8", newline="\n")
            print(f"Wrote {MANIFEST}: {len(manifest['sections'])} sections and "
                  f"{len(manifest['explainers'])} explainers")
            return OK
        manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
        results_path = root / RESULTS
        results = (json.loads(results_path.read_text(encoding="utf-8"))
                   if results_path.exists() else None)
        code, lines = check(readme_text, inputs, manifest, results)
    except (Refused, Missing) as error:
        print("REFUSED " + str(error))
        return REFUSED
    print("\n".join(lines))
    print({OK: "No section is stale.", STALE: "A section is stale or the manifest is out of date.",
           REFUSED: "A read was refused, so the check did not finish."}[code])
    return code


if __name__ == "__main__":
    sys.exit(main())
