# Project specific explanations

Each visible profile figure uses the structure that explains its project. The
shared Obscur palette connects tensor groups, decision comparisons, timelines, an
evidence passport and file examples without imposing one layout.
Each project section also supplies ordinary text and full size/source links.

| Project | Profile explanation | What its webpage adds |
| --- | --- | --- |
| [Runtime](https://t92t1914.github.io/heterogeneous-batch-runtime/) | Retained SYCL and CUDA call medians for nine conditions on one RTX 4090 | Ownership contracts, backend discovery, retained provider comparisons and unfavorable results |
| [Ragged](https://t92t1914.github.io/ragged-pool/) | Retained grouped vectors, weights, empty output and gradient return | Shapes and offsets, arithmetic, training/source routes and derivative limits |
| [MCTS](https://t92t1914.github.io/mcts-combat-engine/) | Retained reward bars and separate visit counts | Saved decision selection, search work, parallel/repeatability readers and evaluation limits |
| [Solver](https://t92t1914.github.io/exact-blackjack-solver/) | Retained paired compositions and negative expected returns | Rules, installed examples and separate exact/approximate split studies |
| [Atlas](https://t92t1914.github.io/tornado-atlas/) | Three steps a visitor takes: the record search, the storm accounts and the evidence dossiers | Dossiers, source contracts, documentary limits and replay, with illustration labeled separately |
| [Shipment](https://t92t1914.github.io/shipment-exception-workspace/) | Atomic commit, lost response and authorized same intent retry | The complete versioned scenario, genuine installed capture, authorization and historical receipt limits |
| [Freight](https://t92t1914.github.io/freight-forecast/) | Retained held out curves and error comparison | Synthetic/BTS evaluations, intervals, chronology and the separate simpler baseline win |
| [Adaptive](https://t92t1914.github.io/adaptive-timing-engine/) | Requests, physical work and current answer adoption | Saved trace exploration, revised input contracts and installed consumer routes |
| [Themes](https://t92t1914.github.io/clair-obscur-themes/) | The Clair and Obscur palettes as swatches, and the hosts that have packages or previews | Specimen, independent package selection, artwork, restoration guidance and host limits |

The [input model](assets/profile-explainers-input.json) identifies the source
revision, paths and figure class. Four retained families are copied byte for byte
from pinned public figures. Their exact source paths and SHA256 values are in
`reused_artifacts`. Original numerical values, scales, typography and limits stay
attached. Rendering this collection again performs no underlying project execution.

The six other compositions use [project specific drawers](scripts/profile_mechanisms.py)
and the pinned [profile palette](assets/profile-figure-tokens.json). Lifecycle
spacing shows order, not elapsed time. Theme mapping names do not regenerate retained
packages or equate browser preview with native installation.

The six drawn compositions use the monochrome Obscur palette, which is black with
white lettering and gray for secondary marks. The values come from
`tokens-monochrome.json` version 1.0.0 in `clair-obscur-themes` at revision
`4693831`. No label is smaller than 42 px, which is about 30 pt at 100 dpi. The four reused families keep
the palette and type they were made with. Ragged's copy at `aef163e` of `ragged-pool` and the Solver copy at `b429288` of `exact-blackjack-solver` draw only the same black, gray and white values, and so does the Freight copy at
`78ae26d` of `freight-forecast`. The MCTS copy is not on this palette yet.

## Maintain the figures

The [rendering record](assets/profile-explainers.json) records input/output hashes,
actual dimensions, measured text geometry, reused source identities and the font
files used for the six newly drawn compositions. Use an isolated environment and
genuine static Inter 4.1 Regular, SemiBold and Bold TTF faces:

```console
python -m pip install -r requirements-figures.txt
python scripts/render_project_explainers.py --font-dir /path/to/Inter/extras/ttf
python scripts/render_project_explainers.py --check
```

The renderer verifies font hashes, names and weights. New SVG labels are outlined
from those glyphs. Font binaries and machine paths are not distributed. Four
reused families remain committed artifacts: the renderer checks their pinned
hashes and leaves their bytes untouched. Regenerate those in their original
repositories using the linked source record, then review any changed provenance
and consumers explicitly. `--check` validates all forty committed PNG/SVG files
without plotting dependencies or executing any project.

The measured results table near the top of the profile is recorded in
`assets/profile-results.json`, where each row quotes its results file. The source
check fails when a row differs from its record or the file no longer holds a
quoted line.

`python scripts/check_profile_sources.py --check` compares the head I last reviewed
for each section and each explainer, listed in `assets/profile-sources.json`, with
the default branch of that project. It says a section is stale when its README or
a path it cites changed after that head. Exit code 1 means stale or a pin the
manifest does not list, and 2 means GitHub refused or limited a read. It only reads.
`python scripts/check_profile_sources.py --generate` writes the manifest from the
README and the explainer inputs. A figure the README does not show is not checked.
The tests run with `python -m unittest discover -s tests` and read no network.

The phone editions have their own layout or reuse the accepted narrow source.
Full size routes remain available for fine numerical labels. The detailed MCTS
study remains collapsed. Ragged's first order illustration is narrower than the
library's qualified derivative routes. MCTS reward is shaped reward, not win
probability. Solver's exact hit/stand example remains separate from its original
approximate split path. Freight's synthetic data remains separate from BTS.
Shipment's static page does not host its application. The committed files still
include the Calendar figure, which the profile README no longer shows.
