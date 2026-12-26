"""Tests for scripts/check_profile_sources.py. No test reads the network.

Run from the repository root with: python -m unittest discover -s tests
"""

import base64
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock
import urllib.error

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_profile_sources as cps  # noqa: E402

OLD = "a" * 40
NEW = "b" * 40
URL = f"https://github.com/T92T1914/demo/blob/{OLD[:7]}/docs/results.md"
README = f"""# Profile

### Demo

[Project README](https://github.com/T92T1914/demo/blob/{OLD[:7]}/README.md)
[Results]({URL}#table)
<img src="https://raw.githubusercontent.com/T92T1914/demo/{OLD[:7]}/docs/chart.png">
[Release](https://github.com/T92T1914/demo/releases/tag/v1.0.0)
[Moving link](https://github.com/T92T1914/demo/blob/main/README.md)
<img src="assets/explainers/demo-obscur-wide.png">
"""


def make_inputs(revision=OLD):
    return {"projects": [{"id": "demo", "repository": "demo", "source_revision": revision,
                          "source_paths": ["README.md", "docs/results.md"]}]}


def make_manifest():
    pins = [
        {"url": f"https://github.com/T92T1914/demo/blob/{OLD[:7]}/README.md",
         "kind": "blob", "ref": OLD[:7], "path": "README.md"},
        {"url": URL, "kind": "blob", "ref": OLD[:7], "path": "docs/results.md"},
        {"url": f"https://raw.githubusercontent.com/T92T1914/demo/{OLD[:7]}/docs/chart.png",
         "kind": "raw", "ref": OLD[:7], "path": "docs/chart.png"},
        {"url": "https://github.com/T92T1914/demo/releases/tag/v1.0.0",
         "kind": "releases/tag", "ref": "v1.0.0", "path": ""},
    ]
    return {"schema_version": 1, "owner": "T92T1914", "readme": "README.md",
            "inputs": "assets/profile-explainers-input.json",
            "sections": [{"section": "Demo", "repository": "demo", "reviewed_head": OLD,
                          "paths": ["README.md", "docs/chart.png", "docs/results.md"],
                          "pins": pins}],
            "explainers": [{"id": "demo", "repository": "demo", "reviewed_head": OLD,
                            "paths": ["README.md", "docs/results.md"]}]}


def fake_api(changed, *, files_count=None, status="ahead"):
    """Return a stand in for http_get. changed lists files changed after OLD.

    Like the real compare endpoint it answers in pages of the size asked for.
    """
    def get(path):
        if path == "/repos/T92T1914/demo":
            return {"default_branch": "main"}
        base, _, query = path.partition("?")
        if base == f"/repos/T92T1914/demo/compare/{OLD}...main":
            names = [f"f{i}" for i in range(files_count)] if files_count else list(changed)
            args = dict(part.split("=") for part in query.split("&"))
            size, page = int(args["per_page"]), int(args["page"])
            window = names[(page - 1) * size:page * size]
            return {"status": status, "files": [{"filename": name} for name in window]}
        raise AssertionError("unexpected read " + path)
    return get


class CheckTests(unittest.TestCase):
    def run_check(self, api, readme=README, inputs=None, manifest=None):
        with mock.patch.object(cps, "http_get", api):
            return cps.check(readme, inputs or make_inputs(), manifest or make_manifest())

    def test_fresh_when_nothing_cited_changed(self):
        code, lines = self.run_check(fake_api(["docs/unrelated.md"]))
        self.assertEqual(code, cps.OK, lines)

    def test_cited_path_changed_after_the_reviewed_head_exits_1(self):
        code, lines = self.run_check(fake_api(["docs/results.md"]))
        self.assertEqual(code, cps.STALE)
        self.assertTrue(any("STALE" in line and "docs/results.md" in line for line in lines))

    def test_readme_changed_after_the_reviewed_head_exits_1(self):
        code, _ = self.run_check(fake_api(["README.md"]))
        self.assertEqual(code, cps.STALE)

    def test_rename_of_a_cited_path_counts(self):
        def api(path):
            if "...main" in path:
                return {"status": "ahead", "files": [
                    {"filename": "docs/new.md", "previous_filename": "docs/chart.png"}]}
            return {"default_branch": "main"}
        code, _ = self.run_check(api)
        self.assertEqual(code, cps.STALE)

    def test_pinned_link_missing_from_the_manifest_exits_1(self):
        manifest = make_manifest()
        manifest["sections"][0]["pins"].pop(1)
        code, lines = self.run_check(fake_api([]), manifest=manifest)
        self.assertEqual(code, cps.STALE)
        self.assertTrue(any("BAD" in line and URL in line for line in lines))

    def test_cited_path_on_a_later_page_of_the_compare_is_found(self):
        names = [f"other{i}" for i in range(150)] + ["docs/results.md"]
        code, _ = self.run_check(fake_api(names))
        self.assertEqual(code, cps.STALE)

    def test_reviewed_head_that_is_not_an_ancestor_exits_1(self):
        for status in ("behind", "diverged"):
            code, lines = self.run_check(fake_api([], status=status))
            self.assertEqual(code, cps.STALE)
            self.assertTrue(any("not an ancestor" in line for line in lines))

    def test_manifest_pin_the_readme_no_longer_has_exits_1(self):
        readme = README.replace("[Release](https://github.com/T92T1914/demo/releases/tag/v1.0.0)", "")
        code, lines = self.run_check(fake_api([]), readme=readme)
        self.assertEqual(code, cps.STALE)
        self.assertTrue(any("no longer has" in line for line in lines))

    def test_pin_moved_to_another_section_exits_1(self):
        readme = README.replace("### Demo", "### Elsewhere")
        code, _ = self.run_check(fake_api([]), readme=readme)
        self.assertEqual(code, cps.STALE)

    def test_unreadable_answer_exits_2(self):
        def broken(path):
            return {"default_branch": "main"} if path.count("/") == 3 else {}
        code, _ = self.run_check(broken)
        self.assertEqual(code, cps.REFUSED)

    def test_compare_that_may_hide_files_exits_1(self):
        code, _ = self.run_check(fake_api([], files_count=cps.COMPARE_FILE_LIMIT))
        self.assertEqual(code, cps.STALE)

    def test_explainer_revision_that_differs_from_the_manifest_exits_1(self):
        code, lines = self.run_check(fake_api([]), inputs=make_inputs(NEW))
        self.assertEqual(code, cps.STALE)
        self.assertTrue(any("differs from the manifest" in line for line in lines))

    def test_explainer_stale_after_its_source_revision_exits_1(self):
        code, lines = self.run_check(fake_api(["README.md"]), readme=README.replace(
            "[Project README](https://github.com/T92T1914/demo/blob/aaaaaaa/README.md)", ""))
        self.assertEqual(code, cps.STALE)
        self.assertTrue(any(line.startswith("STALE  Explainer demo") for line in lines))

    def test_figure_the_readme_does_not_show_is_skipped(self):
        readme = README.replace('<img src="assets/explainers/demo-obscur-wide.png">', "")
        code, lines = self.run_check(fake_api([]), readme=readme)
        self.assertEqual(code, cps.OK)
        self.assertTrue(any(line.startswith("skip") for line in lines))

    def test_refused_read_exits_2(self):
        def refuse(path):
            raise cps.Refused("403 on " + path)
        code, lines = self.run_check(refuse)
        self.assertEqual(code, cps.REFUSED)
        self.assertTrue(any("REFUSED" in line for line in lines))

    def test_refused_wins_over_stale(self):
        def mixed(path):
            if "...main" in path:
                raise cps.Refused("429")
            return {"default_branch": "main"}
        code, _ = self.run_check(mixed)
        self.assertEqual(code, cps.REFUSED)


class HttpTests(unittest.TestCase):
    def raise_http(self, status):
        error = urllib.error.HTTPError("https://api.github.com/x", status, "no", {}, None)
        return mock.patch.object(cps.urllib.request, "urlopen", side_effect=error)

    def test_403_and_429_are_refused(self):
        for status in (403, 429):
            with self.raise_http(status), self.assertRaises(cps.Refused):
                cps.http_get("/repos/T92T1914/demo")

    def test_404_is_missing(self):
        with self.raise_http(404), self.assertRaises(cps.Missing):
            cps.http_get("/repos/T92T1914/demo")

    def test_422_for_a_diff_that_took_too_long_exits_2(self):
        body = json.dumps({"message": "Server Error: Sorry, this diff is taking too long "
                           "to generate.", "errors": [{"resource": "Comparison",
                           "field": "diff", "code": "not_available"}]}).encode("utf-8")

        def slow(request, timeout):
            if "/compare/" in request.full_url:
                raise urllib.error.HTTPError(request.full_url, 422, "no", {}, io.BytesIO(body))
            return io.BytesIO(b'{"default_branch": "main"}')

        with mock.patch.object(cps.urllib.request, "urlopen", slow):
            code, lines = cps.check(README, make_inputs(), make_manifest())
        self.assertEqual(code, cps.REFUSED, lines)
        self.assertFalse(any("not found" in line for line in lines), lines)

    def test_any_other_422_is_still_missing(self):
        with self.raise_http(422), self.assertRaises(cps.Missing):
            cps.http_get("/repos/T92T1914/demo")

    def test_main_exits_2_on_a_simulated_403(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "assets").mkdir()
            (root / "README.md").write_text(README, encoding="utf-8")
            (root / cps.INPUTS).write_text(json.dumps(make_inputs()), encoding="utf-8")
            (root / cps.MANIFEST).write_text(json.dumps(make_manifest()), encoding="utf-8")
            out = io.StringIO()
            with self.raise_http(403), contextlib.redirect_stdout(out):
                code = cps.main(["--check", "--root", str(root)])
            self.assertEqual(code, 2)


class ParseTests(unittest.TestCase):
    def test_pins_are_found_in_order_with_anchors_and_branches_handled(self):
        pins = cps.readme_pins(README)
        self.assertEqual([p["kind"] for p in pins], ["blob", "blob", "raw", "releases/tag"])
        self.assertEqual(pins[1]["url"], URL)
        self.assertEqual(pins[1]["path"], "docs/results.md")
        self.assertEqual(pins[2]["path"], "docs/chart.png")
        self.assertEqual({p["section"] for p in pins}, {"Demo"})

    def test_uppercase_owner_and_hex_and_encoded_paths_are_read(self):
        text = ("### A\n<a href='HTTPS://GITHUB.COM/t92t1914/demo/blob/ABCDEF1/docs/a%20b.md'>x</a>\n"
                "[y](https://github.com/T92T1914/demo/blob/abcdef1/docs/c.md) `z`\n")
        pins = cps.readme_pins(text)
        self.assertEqual([p["path"] for p in pins], ["docs/a b.md", "docs/c.md"])
        self.assertEqual({p["ref"] for p in pins}, {"abcdef1"})

    def test_the_same_link_in_two_sections_is_kept_in_both(self):
        text = f"### A\n[x]({URL})\n### B\n[y]({URL})\n"
        self.assertEqual([p["section"] for p in cps.readme_pins(text)], ["A", "B"])

    def test_a_tree_link_matches_every_file_below_it(self):
        self.assertEqual(cps.cited_paths_changed(["docs/"], {"docs/a.md"}), ["docs/"])
        self.assertEqual(cps.cited_paths_changed(["docs"], {"docs2/a.md"}), [])


class LineOnlyTests(unittest.TestCase):
    RESULTS = {"heading": "Measured results", "rows": [], "line_only": ["new-thing"]}

    def bad(self, readme):
        return cps.check_results(readme, self.RESULTS, {"sections": []})[0]

    def test_a_planted_full_section_fails(self):
        readme = "### New thing\n\n[Code](https://github.com/T92T1914/new-thing)\n"
        self.assertTrue(any("full section" in item for item in self.bad(readme)))

    def test_a_comment_in_a_code_block_does_not_end_the_section(self):
        readme = ("### New thing\n\n```\n# run it\n```\n\n"
                  "[Code](https://github.com/T92T1914/new-thing)\n")
        self.assertTrue(any("full section" in item for item in self.bad(readme)))

    def test_a_section_one_level_up_named_for_the_project_fails(self):
        readme = "## New thing\n\n[Code](https://github.com/T92T1914/new-thing)\n"
        self.assertTrue(any("full section" in item for item in self.bad(readme)))

    def test_one_line_outside_a_project_section_passes(self):
        readme = ("### Other\n\ntext\n\n## Newer projects\n\n"
                  "- [New](https://github.com/T92T1914/new-thing) is new.\n")
        self.assertEqual(self.bad(readme), [])


class ResultsTests(unittest.TestCase):
    HEAD = "c" * 40
    TEXT = "The median was 12.5 ms over 40 runs.\n"

    def run_results(self, *, value="12.5 ms", shown=None, evidence=None, api=None,
                    binds=None, extra=""):
        row = {"project": "Demo", "repository": "demo", "path": "docs/results.md",
               "metric": "Median of 40 runs", "value": value, "hardware": "One machine",
               "baseline": "None",
               "binds": {"value": ["median was {0} ms"]} if binds is None else binds,
               "evidence": ["median was 12.5 ms over 40 runs"] if evidence is None else evidence}
        cells = ["Demo", row["metric"], shown or value, "One machine", "None"]
        readme = ("## Measured results\n\n| a | b | c | d | e | f |\n| - | - | - | - | - | - |\n| "
                  + " | ".join(cells) + f" | [file]({cps.result_url(row, self.HEAD)}) |\n" + extra)
        manifest = {"sections": [{"section": "Measured results", "repository": "demo",
                                  "reviewed_head": self.HEAD}]}
        content = base64.b64encode(self.TEXT.encode()).decode()
        with mock.patch.object(cps, "http_get", api or (lambda path: {"content": content})):
            return cps.check_results(readme, {"heading": "Measured results", "rows": [row]},
                                     manifest)

    def test_a_row_the_file_supports_passes(self):
        bad, refused, checked = self.run_results()
        self.assertEqual((bad, refused, len(checked)), ([], [], 1))

    def test_a_planted_value_in_the_readme_fails(self):
        bad, _, _ = self.run_results(shown="9.5 ms")
        self.assertTrue(any("differs" in item for item in bad), bad)

    def test_a_planted_value_in_readme_and_record_fails(self):
        bad, _, _ = self.run_results(value="9.5 ms")
        self.assertTrue(any("9.5" in item for item in bad), bad)

    def test_evidence_the_file_does_not_hold_fails(self):
        bad, _, _ = self.run_results(value="9.5 ms", evidence=["median was 9.5 ms over 40 runs"])
        self.assertTrue(any("does not say" in item for item in bad), bad)

    def test_another_number_from_the_same_quote_fails(self):
        bad, _, _ = self.run_results(value="40 ms")
        self.assertTrue(any("does not say" in item for item in bad), bad)

    def test_a_value_number_tied_to_no_quote_fails(self):
        bad, _, _ = self.run_results(binds={})
        self.assertTrue(any("not tied" in item for item in bad), bad)

    def test_an_indented_extra_row_fails(self):
        bad, _, _ = self.run_results(extra=" | Demo | x | 9 ms | y | z | w |\n")
        self.assertTrue(any("does not list" in item for item in bad), bad)

    def test_a_table_without_its_record_fails(self):
        manifest = {"sections": [], "explainers": []}
        code, lines = cps.check("## Measured results\n", {"projects": []}, manifest)
        self.assertEqual(code, cps.STALE, lines)

    def test_a_refused_read_is_reported_as_refused(self):
        def api(path):
            raise cps.Refused("429")
        _, refused, checked = self.run_results(api=api)
        self.assertEqual((len(refused), checked), (1, []))


if __name__ == "__main__":
    unittest.main()
