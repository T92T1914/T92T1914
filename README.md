<picture>
  <img src="assets/header-obscur.svg" alt="Illustrative motifs for forecasting, search, probability, concurrent work and historical archives. These shapes do not represent measured results." width="1200">
</picture>

# Trinidy Farris

I build things because I want to understand how they work and how far I can take them.

I am an Air Force veteran studying computer science with an AI/ML concentration.
I expect to finish classes in December 2026 and graduate in February 2027.
My projects connect my logistics background with the systems, mathematics and
creative work that keep me curious.

These are passion projects. I spend weeks at a time on them, sometimes months.
I like getting something working, finding the detail I missed and figuring out
why it matters. I am looking for early career software and systems engineering
opportunities, especially work involving C++, Python, research tools and software assurance.

## Measured results

Saved results from eight of the projects below. Every number comes from the
linked file at the revision I reviewed, and the source check fails if the two
differ. Each project section says more about its result.

| Project | Metric | Value | Hardware | Baseline | Results |
| --- | --- | --- | --- | --- | --- |
| Heterogeneous Batch Runtime | Median complete masked reduction at 1024 by 1024 on the CPU, on the benchmark's input | 872.35 microseconds, after two host checks were made faster | Ryzen 7 7800X3D on a working desktop, up to two threads, built with MSVC on Windows | 5,071.15 microseconds, before the change | [file](https://github.com/T92T1914/heterogeneous-batch-runtime/blob/72e8c23b143ca806f97242d917d39a4e97c0e6c3/docs/complete-call-results.md) |
| Ragged Pooling for PyTorch | Predictions on timing, admission share and output numbers that held, committed before the run | 66 of 73 | RTX 4090 | None, a count of predictions | [file](https://github.com/T92T1914/ragged-pool/blob/95dbbc68126f5f8c94c68aaf74b3d59109dede26/cuda/COMPLETE_CALL.md) |
| MCTS Combat Engine | Mean first action reference loss with optional sequential halving, 32 simulations, sixteen modeled states | down 53.2184 percent | Not a timing | Standard UCT, which stays the default | [file](https://github.com/T92T1914/mcts-combat-engine/blob/04f6f43fbeb98593c3cff5b0a88c9885a962594d/docs/root-allocation.md) |
| Exact Blackjack Solver | Largest floating point error over 16,734 values on five small shoes | 4.74e-16 wager units | Not a timing | Exact fractions | [file](https://github.com/T92T1914/exact-blackjack-solver/blob/b429288b9327cbb6bd9d609d67b04a20b977c87a/docs/rational-cross-check.md) |
| Shipment Exception Workspace | Requests completed correctly across 24 replicates of a small local synthetic load | 5,400 of 5,400 | Ryzen 7 7800X3D, logical CPUs 0 and 1 | Larger fixture at 4 requests a second: 99% completion and p95 under a second | [file](https://github.com/T92T1914/shipment-exception-workspace/blob/4926dbc01d19ac2c1144c102bca3d5884b964e4e/docs/capacity-study.md) |
| Freight Forecast | Mean absolute error on 24 held out synthetic months | 226 moves a month | Not a timing | 327, the same month last year | [file](https://github.com/T92T1914/freight-forecast/blob/713743b5bd8d062cbafeee3a2b25b097aaa4f7c3/README.md) |
| Adaptive Timing Engine | Calculations run for 101 requests in a gated worker experiment | 2, with one result rejected as obsolete | Not a timing | None stated | [file](https://github.com/T92T1914/adaptive-timing-engine/blob/5c56c000ced1c85503daa8f60db38cee0b483860/README.md) |
| Replay Order Book | 99th percentile time from when a message was due to when the book was updated, at 600,000 messages a second, middle of six runs | 1,148,494.2 nanoseconds | Ryzen 7 7800X3D on a desktop with other programs open | None. In the same runs, 510.0 nanoseconds when counted from when the book thread took the message | [file](https://github.com/T92T1914/replay-order-book/blob/d8f995328a4b597eca3abf694adb9b55c4879922/README.md) |

## Start with the work

| If you want to explore... | Start here |
| --- | --- |
| Native interfaces, ownership and performance | [Heterogeneous Batch Runtime](https://github.com/T92T1914/heterogeneous-batch-runtime) |
| PyTorch integration and native training operations | [Ragged Pooling for PyTorch](https://github.com/T92T1914/ragged-pool) |
| Search, evaluation and controlled execution | [MCTS Combat Engine](https://github.com/T92T1914/mcts-combat-engine) |
| Numerical models and expensive state spaces | [Exact Blackjack Solver](https://github.com/T92T1914/exact-blackjack-solver) |
| Historical data and interactive visualization | [Tornado Atlas](https://github.com/T92T1914/tornado-atlas) |
| Application state, access and retry behavior | [Shipment Exception Workspace](https://github.com/T92T1914/shipment-exception-workspace) |

### Heterogeneous Batch Runtime

My main systems project is a C++20 runtime that compares three numerical workloads across CPU and GPU execution.
In its optional image classifier, [batching](https://github.com/T92T1914/heterogeneous-batch-runtime/blob/72e8c23b143ca806f97242d917d39a4e97c0e6c3/docs/batching-results.md) reduced complete request cost for two and eight images within each provider, but the CPU stayed faster in every tested batch and the one image CPU result was inconclusive.
[Project README](https://github.com/T92T1914/heterogeneous-batch-runtime/blob/72e8c23b143ca806f97242d917d39a4e97c0e6c3/README.md)

The runtime has scalar, optimized CPU and optional
CUDA paths. That classifier connects ONNX Runtime
through C++. Each request owns its input and output, and an obsolete result
cannot replace the current one while its underlying work finishes. Optional
[model batching](https://github.com/T92T1914/heterogeneous-batch-runtime/blob/72e8c23b143ca806f97242d917d39a4e97c0e6c3/docs/model-batching.md)
processes a nonempty batch of up to eight images in one invocation while serial
remains the default.

Before masked reduction starts, the host checks its input for NaN, infinity and
sums too large to hold. Built with MSVC on Windows, those checks took most of a
call at 1024 by 1024, so [I made both faster](https://github.com/T92T1914/heterogeneous-batch-runtime/blob/72e8c23b143ca806f97242d917d39a4e97c0e6c3/docs/complete-call-results.md).

On December 26, 2026, on the benchmark's input, the median complete CUDA call went
from about 6 milliseconds to under 2. The CPU call went from about 5 to under 1 and stayed ahead of CUDA.

In the classifier comparisons, reusing the C++ session reduced repeated call cost, but the direct
Python CPU baseline was faster at every tested batch size in both retained collections.
The CUDA followup records GPU operator placement. These results do not measure
recognition accuracy or establish general GPU superiority. A
[transfer and fixed cost model](https://github.com/T92T1914/heterogeneous-batch-runtime/blob/72e8c23b143ca806f97242d917d39a4e97c0e6c3/docs/cost-model.md)
fits the retained CUDA calls on two image sizes and tests each fit on the third.
It predicts the large uploads within 14%, but it misses most of the smallest
copies by 40% or more and overshoots the large stencil download by 84%. One
fixed cost and one rate per byte cannot describe the complete calls of all three
workloads, and its worst complete call miss is 50%. The project keeps every miss.
A [forecast committed before a second CUDA run at PCIe generation 4](https://github.com/T92T1914/heterogeneous-batch-runtime/blob/72e8c23b143ca806f97242d917d39a4e97c0e6c3/docs/cuda-gen4-results.md)
predicted the uploads better with its terms per byte scaled by the ratio the
two pinned input runs measured, and 53 of its 108 predictions missed by more than 25%.
GPU sanitizer and hardware counter acceptance remain open. HIP is not implemented.
An optional [SYCL backend](https://github.com/T92T1914/heterogeneous-batch-runtime/blob/72e8c23b143ca806f97242d917d39a4e97c0e6c3/docs/sycl.md)
runs all three workloads on the RTX 4090 through the oneAPI CUDA backend, checked
against the scalar reference there, and its tests measure no time. A separate
[timing comparison](https://github.com/T92T1914/heterogeneous-batch-runtime/blob/72e8c23b143ca806f97242d917d39a4e97c0e6c3/docs/sycl-cuda-results.md),
measured on a working desktop with its load stated, found the SYCL complete call's
median below the CUDA call's in all nine conditions of two runs, by under 1
percent to about 11. In each condition SYCL was slower in 34 to 60 of the 120 back to back pairs.
A hosted workflow only builds it. Every run was on NVIDIA hardware, so no second
vendor is shown.

[Explore the project](https://t92t1914.github.io/heterogeneous-batch-runtime/) ·
[Read the CPU comparison](https://github.com/T92T1914/heterogeneous-batch-runtime/blob/72e8c23b143ca806f97242d917d39a4e97c0e6c3/docs/inference-results.md) ·
[Read the CUDA followup](https://github.com/T92T1914/heterogeneous-batch-runtime/blob/72e8c23b143ca806f97242d917d39a4e97c0e6c3/docs/inference-cuda-results.md) ·
[Inspect the backend contract](https://github.com/T92T1914/heterogeneous-batch-runtime/blob/72e8c23b143ca806f97242d917d39a4e97c0e6c3/docs/backend-discovery.md)

<picture>
  <source media="(max-width: 680px)" srcset="assets/explainers/runtime-obscur-narrow.png">
  <img src="assets/explainers/runtime-obscur-wide.png" alt="Dot chart of nine conditions on one RTX 4090: three workloads at three image sizes. In each, the median complete SYCL call was 0.7 to 11.3 percent below the CUDA call in both runs, and SYCL was slower in 34 to 60 of 120 back to back pairs." width="900">
</picture>

The figure plots the nine conditions of the SYCL and CUDA
[timing comparison](https://github.com/T92T1914/heterogeneous-batch-runtime/blob/72e8c23b143ca806f97242d917d39a4e97c0e6c3/docs/sycl-cuda-results.md)
named above, with the first run as a hollow dot and the second as a filled one.
It was made from that page's tables of medians and adds no new timing.
[Explore the project](https://t92t1914.github.io/heterogeneous-batch-runtime/) ·
[Source and limits](PROFILE_EXPLAINERS.md) ·
[Full size infographic](assets/explainers/runtime-obscur-wide.png)

### Ragged Pooling for PyTorch

This small PyTorch component combines each group of items, whatever its length, into one vector using softmax weights.
Ordinary PyTorch composition already expresses the operation, and the project claims no new algorithm and no general performance advantage.
[Project README](https://github.com/T92T1914/ragged-pool/blob/4325e7a3c262f375d2c6c25392ab63a414119525/README.md)

C++ handles the CPU
forward and backward operations, and Python connects them to training. The package
includes readable references, installed training examples and trusted model
exports for packed and padded inputs. The eager packed and padded CPU routes
also support second order gradients, including small training examples with
penalties on input gradients. Compiled training remains first order.

The [v0.2.0 release](https://github.com/T92T1914/ragged-pool/releases/tag/v0.2.0)
provides a Windows x64 CPU wheel that installs without a compiler. It requires
CPython 3.11.8 and the exact PyTorch 2.9.1+cpu build, installed separately. The
[installation guide](https://github.com/T92T1914/ragged-pool/blob/84302af085b83f6bda8e76ffa676569b26e46cb4/docs/install.md)
runs the training example from the installed package, and the
[release notes](https://github.com/T92T1914/ragged-pool/blob/84302af085b83f6bda8e76ffa676569b26e46cb4/docs/releases/v0.2.0.md)
list what the assets contain. The CPU wheel does not include the optional CUDA
companion below.

An optional CUDA companion supports eager packed training in float32 and float64.
The tested Windows RTX 4090 route passed installed gradient and model update
checks and six native diagnostic runs on the eager consumer. A separate fixed
shape `torch.compile` route uses `aot_eager` to capture forward and backward
graphs and check matched training updates. Those graphs run with eager PyTorch,
without optimized code generation or a speed claim. The compiled consumer has no
new sanitizer result.

The companion's forward kernel, admission check and backward kernel now run in
parallel by default, in place of the earlier versions, which stay
selectable. The [complete call note](https://github.com/T92T1914/ragged-pool/blob/4325e7a3c262f375d2c6c25392ab63a414119525/cuda/COMPLETE_CALL.md)
records its predictions, committed before any timing run of that work. The study held 66
of its 73 predictions, and in its forward plus backward step the eager PyTorch
composition still finished first on one of the fourteen shapes, Skewed full
batch. Compute Sanitizer ran on the build with those defaults. On December 16,
2026 it reported 0 `memcheck` errors and 0 `racecheck` hazards, and on December
20 it reported 0 `synccheck` errors. Three of the 507 tests failed under every
tool in the first run, because the PyTorch profiler they read could not start its
CUDA tracing beside a sanitizer tool. The second run left those three out and
passed the other 504. The counts cover the launches those tests make on one card.
The loop in which both parallel kernels add the weighted rows was rewritten after
both runs, and no run covers the new one. The complete call has not been timed
with the new loop.
[Sanitizer runs and their limits](https://github.com/T92T1914/ragged-pool/blob/4325e7a3c262f375d2c6c25392ab63a414119525/cuda/COMPLETE_CALL.md#compute-sanitizer)
A third forward kernel, written in Triton, is an option and not the default. In
its [study](https://github.com/T92T1914/ragged-pool/blob/4325e7a3c262f375d2c6c25392ab63a414119525/cuda/TRITON_KERNEL.md#results)
19 of 29 predictions held, it took less kernel time than the default on two of
the fourteen shapes, and no Compute Sanitizer run covers it. That study used the
default kernel from before the rewrite. In a later separate timing the rewritten
default took less time on those two shapes than the Triton kernel had taken, and
the two have not been timed together since.
The project makes no general speed claim.

Separate bounded CUDA routes now cover padded inputs, dynamic training, trusted
inference export and selected second derivatives. Later native derivative
binaries have no new sanitizer qualification. A separate opt in forward route
can be captured in a CUDA graph. In its
[study](https://github.com/T92T1914/ragged-pool/blob/4325e7a3c262f375d2c6c25392ab63a414119525/cuda/CUDA_GRAPH.md#results)
22 of 48 predictions held, and the captured call with its copies and its status
read took longer than the default call on twelve of the fourteen shapes. The
loop of its kernel that adds the weighted rows has since been rewritten, the
route has not been timed again, and no Compute Sanitizer run covers it yet. Broader device portability remains
outside the qualified scope.

The Linux CPU examples use two responsive ranks for unequal batches, accumulated
updates, continuation, clipping and shared numerical admission. These fixed
synthetic consumers do not establish GPU distributed training or general crash
recovery.

The CPU training studies use synthetic data and declared CPU environments. They do not establish
a general performance advantage or real world model accuracy. Third derivatives
remain outside the accepted routes.

[Inspect the component](https://github.com/T92T1914/ragged-pool) and
[read the supported contract](https://github.com/T92T1914/ragged-pool/blob/f2031fe8297df24c407413ac76856fc5feabe53b/docs/contract.md),
[packed second order boundary](https://github.com/T92T1914/ragged-pool/blob/f2031fe8297df24c407413ac76856fc5feabe53b/docs/second-order.md),
[padded second order boundary](https://github.com/T92T1914/ragged-pool/blob/f2031fe8297df24c407413ac76856fc5feabe53b/docs/padded-second-order.md)
and [trained padded export](https://github.com/T92T1914/ragged-pool/blob/f2031fe8297df24c407413ac76856fc5feabe53b/docs/padded-export.md).
The [CUDA contract](https://github.com/T92T1914/ragged-pool/blob/1cfc678d33bb34c036d8f0336ecfd986a6e97ea2/cuda/README.md),
[eager validation record](https://github.com/T92T1914/ragged-pool/blob/98a2748e8eca8fd03442c86e8504d9a03bd5c3bc/cuda/evidence/windows-sm89-20261021.json)
and [compiled validation record](https://github.com/T92T1914/ragged-pool/blob/fcbdb698cab1fc0549e9b27c7ec69b8e2cce69a4/cuda/evidence/compiled-windows-sm89-20261021.json)
describe these separate GPU checks.

The [Linux CPU training examples](https://github.com/T92T1914/ragged-pool/blob/1cfc678d33bb34c036d8f0336ecfd986a6e97ea2/docs/distributed-cpu.md) and [shared update admission](https://github.com/T92T1914/ragged-pool/blob/1cfc678d33bb34c036d8f0336ecfd986a6e97ea2/docs/distributed-admission.md) keep their separate contracts and controls.

<picture>
  <source media="(max-width: 680px)" srcset="assets/explainers/ragged-obscur-narrow.png">
  <img src="assets/explainers/ragged-obscur-wide.png" alt="Unequal groups feed softmax weighted vector summaries. An empty group returns zeros, and the third card says gradients reach values and scores." width="900">
</picture>

In this conceptual example, weights `[0.25, 0.75]` combine `[2, 0]` and `[0, 4]`
into `[0.5, 3]`. Empty groups return zeros. The illustration explains the first order
training mechanism, while the supported derivative boundaries remain above.
[Explore the project](https://t92t1914.github.io/ragged-pool/) ·
[Source and limits](PROFILE_EXPLAINERS.md) ·
[Full size infographic](assets/explainers/ragged-obscur-wide.png) ·
[Detailed Obscur diagram](https://raw.githubusercontent.com/T92T1914/ragged-pool/aef163e504f80107f7aa46ac21bbe32a719ead3b/docs/ragged-pool-obscur.png) ·
[Clair alternate](https://raw.githubusercontent.com/T92T1914/ragged-pool/91470d74a0559a5f6f0168deb27f27f87152d66a/docs/ragged-pool-clair.png)

### MCTS Combat Engine

This project uses Monte Carlo tree search to choose actions in a small combat simulator.
On sixteen controlled modeled states at 32 simulations and a one round horizon, an optional root allocation treatment reduced mean first action reference loss by about 53 percent, but the later encounter comparison was inconclusive about which policy wins more often and the standard search policy remains the default.
[Project README](https://github.com/T92T1914/mcts-combat-engine/blob/04f6f43fbeb98593c3cff5b0a88c9885a962594d/README.md)

I built this to explore how a search chooses an action when the outcome can
change. The search samples possible futures in a compact turn based model. The Python engine stays separate from the companion that
records decisions and encounters, replays matching records without search and
inspects saved evidence.

In that root allocation study, two cases had fewer exact best action hits, and
five state uncertainty intervals included zero. Its loss measures the gap between
the selected action and the best action under the declared reference objective,
not full encounter playing strength or search speed.

That encounter comparison was prespecified. Equal allowances per decision
produced different total work.

The companion also provides Windows managed capture and passive recovery for a
small declared workload. It owns worker lifetimes, bounds retained output and
records incomplete or contradictory evidence. Recovery reads retained files
without retrying or replacing trials. These operational controls do not establish
better play, authenticate receipt origin or provide a hostile code sandbox.
A separate [installed Linux consumer](https://github.com/T92T1914/mcts-combat-engine/blob/d075b7ea94d32de178d8e6e766ab7c66bf8b101e/docs/linux-managed-episode.md)
records and replays through an existing local Docker daemon, with resource
accounting limited to its owned container and descendants.

I also counted whether an exact solver could check the search at full depth. Of
425 saved states, 6 fit under a cap of 1,000,000 branches, so I did not build
the solver. The [counting record](https://github.com/T92T1914/mcts-combat-engine/blob/04f6f43fbeb98593c3cff5b0a88c9885a962594d/docs/endgame-values.md)
keeps every count and states what the pass did not test.

The useful part for me is being able to trace a choice back to its samples, its
assumptions and the benchmark that tested it.

[Explore the decisions](https://t92t1914.github.io/mcts-combat-engine/) ·
[Read the encounter finding](https://github.com/T92T1914/mcts-combat-engine/blob/2a8d2ac354415d765542d61b195dd01baf9c475c/docs/encounter-outcomes.md) ·
[Use the managed consumer](https://github.com/T92T1914/mcts-combat-engine/blob/2a8d2ac354415d765542d61b195dd01baf9c475c/docs/managed-encounters.md)

<picture>
  <source media="(max-width: 680px)" srcset="assets/explainers/mcts-obscur-narrow.png">
  <img src="assets/explainers/mcts-obscur-wide.png" alt="Retained action and reward bars and separate visit counts for one 10000 simulation modeled decision. Spark has mean shaped reward 0.532, not a win probability." width="900">
</picture>

The retained decision ranks Spark at a mean shaped reward of about `0.53` after `10,000`
simulations. This compact explanation reuses that one modeled decision. It adds no
search run and does not describe an encounter win rate.
[Explore the project](https://t92t1914.github.io/mcts-combat-engine/) ·
[Source and limits](PROFILE_EXPLAINERS.md) ·
[Full size infographic](assets/explainers/mcts-obscur-wide.png)

<details>
<summary>See all sixteen states in the frozen root allocation study</summary>

<p>The figure retains both cases with fewer exact best action hits and all five
state intervals that include zero. It shows the accepted horizon one study,
with ordinary UCT still the default.</p>

<a href="https://github.com/T92T1914/mcts-combat-engine/blob/0d516b9f8e779708f9139d67116198a87f9ced7f/docs/root-allocation.md">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/root-allocation-study-obscur.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/root-allocation-study-clair.png">
    <img src="assets/root-allocation-study-clair.png" alt="Frozen sixteen state horizon one study at 32 simulations and transitions per search. Mean first action reference loss changed from 0.010989648244 to 0.005141135643, an observed reduction of 53.2184 percent. Two cases had fewer exact best hits and five state intervals include zero. UCT remains the default. This is not a search time or full encounter claim." width="640">
  </picture>
</a>

<p><a href="https://github.com/T92T1914/mcts-combat-engine/blob/0d516b9f8e779708f9139d67116198a87f9ced7f/docs/root-allocation/results.json">Read the full deciding results</a>
and <a href="assets/project-figures.json">figure source record</a>.
The figure reuses saved evidence. It does not add a new experiment.</p>

</details>

<details>
<summary>Open the detailed saved decision figure and its appearance alternatives</summary>

<a href="https://github.com/T92T1914/mcts-combat-engine/blob/1f2ba0672a5438cd8c6436cb84f1d243fb149527/docs/visual-example.md">
  <picture>
    <source media="(min-width: 1024px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/T92T1914/mcts-combat-engine/1f2ba0672a5438cd8c6436cb84f1d243fb149527/docs/mcts-decision-obscur-wide.png">
    <source media="(min-width: 1024px) and (prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/T92T1914/mcts-combat-engine/1f2ba0672a5438cd8c6436cb84f1d243fb149527/docs/mcts-decision-clair-wide.png">
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/T92T1914/mcts-combat-engine/1f2ba0672a5438cd8c6436cb84f1d243fb149527/docs/mcts-decision-obscur.png">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/T92T1914/mcts-combat-engine/1f2ba0672a5438cd8c6436cb84f1d243fb149527/docs/mcts-decision-clair.png">
    <img src="https://raw.githubusercontent.com/T92T1914/mcts-combat-engine/1f2ba0672a5438cd8c6436cb84f1d243fb149527/docs/mcts-decision-clair.png" alt="One recorded decision after 10,000 simulations. Spark has mean shaped reward 0.532, Pass 0.506 and Weakness Mark 0.495. Exact visits are 5,724, 2,445 and 1,831 respectively. Reward is not a win probability." width="900">
  </picture>
</a>

</details>

### Exact Blackjack Solver

This solver computes blackjack action values from the cards left in the shoe, using binary floating point.
Recomputed with exact fractions on five named small shoes, about 17,000 values differed by less than a millionth of a billionth of the original wager, while the default split path remains an approximation.
[Project README](https://github.com/T92T1914/exact-blackjack-solver/blob/b429288b9327cbb6bd9d609d67b04a20b977c87a/README.md)

Against a dealer ten, this solver hits a 16 made of 10 and 6 and stands on one
made of 8, 5 and 3, in six deck examples. I wanted to follow that difference down to the cards left in the shoe,
then check the calculations with an independent simulation. The solver does this
through explicit finite shoe models and hidden dealer information. Separate
bounded common shoe models preserve shared depletion and combined settlement,
with their own information and wager conventions.

This project gives me a concrete way to work on dynamic programming, state
representation and independent verification. I want someone to be able to
inspect a result, reproduce it and see where the supported model stops.

One H17 ace request, where the dealer hits soft 17, returns all four original
action values at about 83,000 states under the unchanged 100,000 state cap. This is one
specific completion result, not a general speedup or a full shoe guarantee.
[Completed settlement reuse](https://github.com/T92T1914/exact-blackjack-solver/blob/689a6ee94b8be3948ab384c869f3476a0e396773/docs/bounded-resplit-calculation.md#reuse-completed-settlement-states)
also lets two declared sixteen card non ace requests finish after earlier refusal,
without establishing lower latency or universal completion.
Installed calculation and replay commands preserve reusable records. The browser
inspector reads saved results without calculation or upload. Same engine replay
and independent mathematical checks remain different kinds of evidence.

An optional compiled core in C++ covers the dealer distribution and the stand,
hit and double values, not splits, and is tested against the Python route within
`1e-12`. The timings are saved runs on one desktop. In one of them, Python took
28 to 66 times as long as the core on six cold requests. On the same requests
repeated, the core took longer on all six in that run, by less than 5 percent on
the dealer and about 7 times as long on the hands, where only the core's route
checked its arguments. In later runs with the checks removed from both sides of
the timing, Python took a bit over 3 times as long as the core's own function on the
repeated hands, while that function took about one and a half times as long as
Python's on the repeated dealer requests. The checks have since been made cheaper for shoes
given as plain int counts. In the December 17 runs after that change the core
still took longer on all six repeated requests. Python took about three quarters as
long as the core on the dealer and a bit over half as long on the hands, where
again only the core's route checked its arguments. In the December 24 runs, after
a later change to the rank lookup, the core took longer on five of the six. The
dealer ten up, which that change does not affect, was too close to call. A
native harness with no Python and no nanobind later timed single core calls. In
its one saved run the median repeated call took 40 ns on the dealer and 50 ns on
the hands, and the p99 was 90 ns or less on all six, clock reads included.
[Compiled core and its timings](https://github.com/T92T1914/exact-blackjack-solver/blob/b429288b9327cbb6bd9d609d67b04a20b977c87a/docs/compiled-core.md)

[Explore the models](https://t92t1914.github.io/exact-blackjack-solver/#model-route) ·
[Calculate and replay the H17 request](https://github.com/T92T1914/exact-blackjack-solver/blob/b429288b9327cbb6bd9d609d67b04a20b977c87a/README.md#a-complete-h17-ace-calculation) ·
[Read the completion evidence](https://github.com/T92T1914/exact-blackjack-solver/blob/259aa8aedf84510887d8dbf3e5bf928c1447458a/docs/ace-terminal-reuse.md)

<picture>
  <source media="(max-width: 680px)" srcset="assets/explainers/solver-obscur-narrow.png">
  <img src="assets/explainers/solver-obscur-wide.png" alt="Two hard 16 hands against a dealer ten have different remaining card compositions and exact hit/stand expected returns. Hit 10 plus 6 and stand on 8 plus 5 plus 3. Both returns remain negative." width="900">
</picture>

Both expected returns in the figure remain negative. Its exact hit/stand examples
are separate from the original approximate split route.
[Explore the project](https://t92t1914.github.io/exact-blackjack-solver/#model-route) ·
[Source and limits](PROFILE_EXPLAINERS.md) ·
[Full size infographic](assets/explainers/solver-obscur-wide.png)

<details>
<summary>Open the retained completion and composition figures</summary>

<a href="https://github.com/T92T1914/exact-blackjack-solver/blob/c5fa104375fca65404cfdf2ddda015d9eb6a54a2/docs/ace-terminal-reuse.md">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/ace-terminal-reuse-obscur.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/ace-terminal-reuse-clair.png">
    <img src="assets/ace-terminal-reuse-clair.png" alt="One qualified cold H17 ace request completed all four original action values in 82,780 entered states under the unchanged 100,000 state cap. Original binary64 values were preserved. This is completion of one request, with no general latency or larger shoe guarantee." width="900">
  </picture>
</a>

<a href="https://github.com/T92T1914/exact-blackjack-solver/blob/b429288b9327cbb6bd9d609d67b04a20b977c87a/docs/visual-example.md">
  <picture>
    <source media="(min-width: 1024px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/T92T1914/exact-blackjack-solver/b429288b9327cbb6bd9d609d67b04a20b977c87a/docs/blackjack-composition-obscur-wide.png">
    <source media="(min-width: 1024px) and (prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/T92T1914/exact-blackjack-solver/b429288b9327cbb6bd9d609d67b04a20b977c87a/docs/blackjack-composition-clair-wide.png">
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/T92T1914/exact-blackjack-solver/b429288b9327cbb6bd9d609d67b04a20b977c87a/docs/blackjack-composition-obscur.png">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/T92T1914/exact-blackjack-solver/b429288b9327cbb6bd9d609d67b04a20b977c87a/docs/blackjack-composition-clair.png">
    <img src="https://raw.githubusercontent.com/T92T1914/exact-blackjack-solver/b429288b9327cbb6bd9d609d67b04a20b977c87a/docs/blackjack-composition-clair.png" alt="Two recorded hard 16 hands against a dealer ten. Ten and six prefers hit, while eight, five and three prefers stand. Both expected returns are negative. The exact hit and stand examples are separate from the original approximate split path." width="900">
  </picture>
</a>

</details>

### Tornado Atlas

Tornado Atlas is an interactive museum of historical tornadoes built around source records, documented paths, footage and the questions those records leave open.
It holds about 80,000 NOAA source records for US years 1950 through 2025 with a first detailed exhibit on El Reno, while historically registered 3D storm reconstructions are still ahead.
[Project README](https://github.com/T92T1914/tornado-atlas/blob/6f083a18bb92d0b7111ba054020532b3f6f47cac/README.md)

I have always been interested in tornadoes. I wanted a place where I could look
up a storm, follow where it went, see the evidence behind its history, and
eventually explore a reconstruction of what it looked like. This project is how I
am starting to build that. I am starting with the most infamous storms and
working outward.

Atlas combines a searchable NOAA record collection with seven historical accounts:
El Reno, Joplin, Blackwell, Tuscaloosa and Birmingham, Newcastle and Moore,
Udall, and Greensburg. Maps, photographs and evidence dossiers connect
observations to their sources. Separate browsers hold about 2,900 cases of the Japan
Meteorological Agency from 1961 to 2026, about 1,600 of them classified as
tornadoes, and about 740 mainland China cases from 2003 to 2019. These are counts of source
records as of December 2026, not of unique storms.

In the two short periods where a visible funnel width is reported, the El Reno
replay draws an estimated funnel surface in place of its illustration. It comes
from a vortex that Bluestein and colleagues (2018) fitted to radar data, and it
is labeled an estimate, not a picture of what the funnel looked like. The
[design note](https://github.com/T92T1914/tornado-atlas/blob/648b6bf/docs/el-reno-funnel-estimate.md)
gives each assumption.

A [second replay](https://t92t1914.github.io/tornado-atlas/reconstruction.html?event=bridge-creek-moore-1999)
covers Bridge Creek and Moore on May 3, 1999. It places the 15 times that
Speheger, Doswell and Stumpf (2002) print along the path, 13 pinned to a midline
computed from the published damage outline and 2 carried as stretches of it.
Every position is labeled an estimate, and it draws no funnel, width or wind.
It also draws 11 radar points of the parent circulation, each placed by a
[stated rule](https://github.com/T92T1914/tornado-atlas/blob/6f083a18bb92d0b7111ba054020532b3f6f47cac/docs/bridge-creek-moore-radar-track.md) from one sweep of the NWS radar KTLX.
A radar point is not a position of the tornado.

Reported times, camera observations and illustrative models remain separate.
The local research desk exports reviewed publication candidates without private
notes. The museum is usable now. Registered changing appearance and calibrated
historical damage remain unfinished research goals.

[Visit the museum](https://t92t1914.github.io/tornado-atlas/) ·
[Explore the record collection](https://t92t1914.github.io/tornado-atlas/atlas.html) ·
[Inspect the evidence dossiers](https://t92t1914.github.io/tornado-atlas/dossier.html)

<picture>
  <source media="(max-width: 680px)" srcset="assets/explainers/atlas-obscur-narrow.png">
  <img src="assets/explainers/atlas-obscur-wide.png" alt="Three steps in the Tornado Atlas museum. Search 80,318 NOAA source records from 1950 through 2025. Follow one of seven storm accounts, with a path replay for El Reno. Check the evidence dossiers, where each photograph or video links to its source, and an unknown camera position stays marked as unknown." width="900">
</picture>

Two storms have a replay so far, El Reno and Bridge Creek and Moore. Illustrations in the Atlas are labeled as illustrations.
[Explore the project](https://t92t1914.github.io/tornado-atlas/) ·
[Source and limits](PROFILE_EXPLAINERS.md) ·
[Full size infographic](assets/explainers/atlas-obscur-wide.png)

## Supporting projects

### Shipment Exception Workspace

[Shipment Exception Workspace](https://github.com/T92T1914/shipment-exception-workspace) is a small React and Python application for creating, finding, inspecting, assigning and resolving synthetic shipment exceptions.
On November 1, 2026, on one declared synthetic local Windows and PostgreSQL workload, all 5,400 measured requests completed correctly across 24 fresh state replicates.
[Project README](https://github.com/T92T1914/shipment-exception-workspace/blob/4926dbc01d19ac2c1144c102bca3d5884b964e4e/README.md)

The application is built with React and TypeScript, FastAPI and
PostgreSQL. Operators in the seeded organizations can create exceptions, search
and filter the queue, then assign or resolve a selected record. Reviewers can
inspect records and their history without changing them. Each change and its
history are recorded in the same transaction. Stale edits are refused, and a
retry that is still authorized can recover a committed result after a response
is lost.

Participating tabs recheck the shared session, clear old account state after
observed changes and discard delayed results from the previous context. In
[v0.9.1](https://github.com/T92T1914/shipment-exception-workspace/blob/e631e638a4e73f7a8104fababc753f5761fd930c/docs/dependency-outages.md), narrowly
classified database outages receive an unavailable response. Operators can
check their current session and explicitly retry an eligible uncertain change
with its original request key and body. A failed authoritative session check
clears private workspace state and retires the local retry, but an earlier write
may already be saved. Recovery does not automatically repeat uncertain writes.

The [v0.10.0 release](https://github.com/T92T1914/shipment-exception-workspace/releases/tag/v0.10.0)
is the current download. It
provides the installable application with its built frontend, and the
[installation guide](https://github.com/T92T1914/shipment-exception-workspace/blob/4926dbc01d19ac2c1144c102bca3d5884b964e4e/docs/install.md)
describes the supported local PostgreSQL route for that package. Version 0.10.0
keeps schema 4, so an existing schema 4 local workspace needs no migration. The
[operator walkthrough](https://github.com/T92T1914/shipment-exception-workspace/blob/618aa4f18394064004318ea3619ae2412d609c8c/docs/operator-walkthrough.md)
was recorded on an installed v0.9.0 candidate. It shows creation, a competing
edit, stale version refusal and recovery after a deliberately interrupted
committed response.

The [accessibility record](https://github.com/T92T1914/shipment-exception-workspace/blob/1d35f135b04ec3353671ddd2cdc45150ec044177/docs/ACCESSIBILITY.md)
shows which tests of the federal ICT Testing Baseline have a partial automated
check. No manual test has run, and it is not a conformance claim.

A separate public reviewer mode refuses business writes and receipt replay on
the server. The [hosted synthetic demo](https://shipment-employer-demo.onrender.com/)
passed HTTPS, reviewer access and provider restart checks on October 27, 2026,
while it ran v0.9.0. On December 25, 2026 it was upgraded to v0.10.0, and four
headless browser journeys passed against it. The project does not count that as a
new acceptance. The
[hosted record](https://github.com/T92T1914/shipment-exception-workspace/blob/4926dbc01d19ac2c1144c102bca3d5884b964e4e/docs/hosted-demo.md)
says what the December check covered and what it left out, and keeps the October
results apart from the installed operator walkthrough.

The [local capacity and recovery study](https://github.com/T92T1914/shipment-exception-workspace/blob/8cb3de10985287187aa743271bb7e43a28d13eff/docs/capacity-study.md)
measured growing synthetic queues on Windows and PostgreSQL. The declared
workload targets were met without an application optimization. A separate
controlled database interruption checked records, audit events and saved
responses through recovery. The study retains the outage error and its other
limits. These local measurements are separate from the hosted demo.

A [local restore guide](https://github.com/T92T1914/shipment-exception-workspace/blob/b2ff568e49ef037a7a585f0ee39be79a11d81f6f/docs/backup-and-restore.md) records a trusted synthetic
workspace restored through direct loopback into a separate empty database on
the same cluster. Data and database structure matched before application
startup, without initializing, migrating or seeding the target. That Windows x64
result uses PostgreSQL 18.1, CPython 3.13.3 and the v0.8.0 wheel and tools. It does
not establish production backups or disaster recovery.

Two parts of the design are checked by removing a guard and watching a test
fail. The [write route isolation audit](https://github.com/T92T1914/shipment-exception-workspace/blob/f74410728d700f93e689256a1b96a1bf5885fea4/docs/DESIGN.md#write-route-isolation)
holds a real database lock until PostgreSQL reports the competing work waiting,
then reruns the race without that lock or conflict clause. Logout holds no lock,
so its check pins the stated limit. The [concurrent history check](https://github.com/T92T1914/shipment-exception-workspace/blob/f74410728d700f93e689256a1b96a1bf5885fea4/docs/DESIGN.md#checking-concurrent-histories-against-a-model)
records sixteen seeded histories of several clients with dropped answers,
retries and stale versions, and compares each with a sequential model. Removing
the version check, the receipt clause or the row lock is each caught. It is a
sampled run, so a pass is not a proof.

The [accepted workflow and limits](https://github.com/T92T1914/shipment-exception-workspace/blob/e631e638a4e73f7a8104fababc753f5761fd930c/README.md)
use synthetic records. There is no carrier integration or production deployment.

<picture>
  <source media="(max-width: 680px)" srcset="assets/explainers/shipment-obscur-narrow.png">
  <img src="assets/explainers/shipment-obscur-wide.png" alt="Operator and server sequence. The operator assigns an exception to Casey if the record is still at version 2. The server saves the new record, one history event and a copy of the reply in one commit. The reply is lost. The operator retries the identical request, and the server, finding the sender still authorized, returns the saved reply without a second history event." width="900">
</picture>

Casey assignment commits version 3, its history event and saved response together.
When that reply is lost, a still authorized retry with the original key and body
recovers the saved response without another event. Later resolution reaches
version 4. This conceptual figure follows the installed walkthrough.
[Explore the project](https://t92t1914.github.io/shipment-exception-workspace/) ·
[Source and limits](PROFILE_EXPLAINERS.md) ·
[Full size infographic](assets/explainers/shipment-obscur-wide.png)

### Freight Forecast

My logistics background is the starting point for [Freight Forecast](https://github.com/T92T1914/freight-forecast), which forecasts monthly shipment volume on seeded synthetic data and serves the forecasts as a containerized API.
On 24 held out synthetic months the model's mean absolute error is 226 moves per month against 327 for the same month last year, while a separate study on real index data favors the last observation over the fitted model.
[Project README](https://github.com/T92T1914/freight-forecast/blob/713743b5bd8d062cbafeee3a2b25b097aaa4f7c3/README.md)

The project connects
chronological evaluation to a FastAPI service, containers and monitoring.
Synthetic shipments and the separate Bureau of Transportation Statistics freight
activity index stay distinct.
On that index, carrying forward the last observation beat the learned model.
It still did in a replay where each forecast saw only the values in the archive
version it started from, with a mean absolute error on first releases of about 1.6 points
against about 1.9 for the model. On seven component series the model beat it on one.
The dates on those archive versions trail the real release, so the replay is
slightly kinder to the model than real time would be. All 72 starting versions are dated after the
month being forecast had ended, so this is not a month of notice. In 8 of them
the target month was already there, and the replay dropped it before
forecasting. A later
[comparison](https://github.com/T92T1914/freight-forecast/blob/713743b5bd8d062cbafeee3a2b25b097aaa4f7c3/docs/forecast-comparison.md),
planned after I knew the average errors, could not clearly tell that first
release gap apart from noise. Only one of its two paired tests flagged it on
absolute error and neither did on squared error, although a second method in the
same report kept only the last observation under both, and only narrowly.
Against the latest values both paired tests flagged the gap under both measures.
The forecast ledger separates issuance, source revisions and corrections. The
saved example on its public view contains no real issued forecast, and the view
lists the real records separately as awaiting release. I issued the first real
record on November 16, 2026, for December 2026, and a second, targeting January
2027, on December 16. Neither has an outcome yet. The December record can first
be scored with the BTS release scheduled for February 10, 2027, and the January
record with the one scheduled for March 10.
A [three step report](https://github.com/T92T1914/freight-forecast/blob/713743b5bd8d062cbafeee3a2b25b097aaa4f7c3/docs/horizon-evaluation.md)
tests the outlook at the horizon the ledger publishes. Over 72 months from 2020
through 2025, scored on first releases, the last observation's mean absolute
error is about 2.3 index points at three steps against about 1.6 at one. Neither the
ledger records nor the service gives an uncertainty range.

<picture>
  <source media="(max-width: 680px)" srcset="assets/explainers/freight-obscur-narrow.png">
  <img src="assets/explainers/freight-obscur-wide.png" alt="Retained 24 month held out synthetic time series compares observations, a Ridge model and the same month last year, with a mean absolute error of 226 against 327 moves a month. The BTS result is separate." width="900">
</picture>

Earlier observations supply the features and later months test the predictions.
This conceptual route keeps the synthetic series separate from the BTS index,
where the simpler last observation baseline won.
[Explore the project](https://t92t1914.github.io/freight-forecast/) ·
[Read the real time replay](https://github.com/T92T1914/freight-forecast/blob/713743b5bd8d062cbafeee3a2b25b097aaa4f7c3/docs/real-time-evaluation.md) ·
[Source and limits](PROFILE_EXPLAINERS.md) ·
[Full size infographic](assets/explainers/freight-obscur-wide.png)

<details>
<summary>Open the retained synthetic forecast figure and appearance alternatives</summary>

<a href="https://github.com/T92T1914/freight-forecast/blob/713743b5bd8d062cbafeee3a2b25b097aaa4f7c3/docs/visual-example.md">
  <picture>
    <source media="(min-width: 1024px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/T92T1914/freight-forecast/713743b5bd8d062cbafeee3a2b25b097aaa4f7c3/docs/freight-forecast-obscur-wide.png">
    <source media="(min-width: 1024px) and (prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/T92T1914/freight-forecast/713743b5bd8d062cbafeee3a2b25b097aaa4f7c3/docs/freight-forecast-clair-wide.png">
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/T92T1914/freight-forecast/713743b5bd8d062cbafeee3a2b25b097aaa4f7c3/docs/freight-forecast-obscur.png">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/T92T1914/freight-forecast/713743b5bd8d062cbafeee3a2b25b097aaa4f7c3/docs/freight-forecast-clair.png">
    <img src="https://raw.githubusercontent.com/T92T1914/freight-forecast/713743b5bd8d062cbafeee3a2b25b097aaa4f7c3/docs/freight-forecast-clair.png" alt="Recorded synthetic shipments over 24 test months. Model mean absolute error is 226 moves per month versus 327 for the same month last year. Each prediction uses prior observations." width="900">
  </picture>
</a>

</details>

### Adaptive Timing Engine

[Adaptive Timing Engine](https://github.com/T92T1914/adaptive-timing-engine) records the completion of an older calculation whose input has changed, without letting it replace the current answer.
In a gated worker experiment, 101 requests led to two calculations, with 99 waiting requests replaced and one obsolete result rejected.
[Project README](https://github.com/T92T1914/adaptive-timing-engine/blob/5c56c000ced1c85503daa8f60db38cee0b483860/README.md)

I use it to study what happens when new work arrives before the old calculation
finishes. In the worker example, requests 1 to 100 arrive while request 0 is
still being calculated, and only the newest of them waits. The late answer to 0
is rejected, then 100 is calculated and adopted at revision 101.

An
[installed consumer](https://github.com/T92T1914/adaptive-timing-engine/blob/9cadd27c8c72f07c371c54525671c0254a160f20/docs/revision-file.md)
runs finite local revisions through CPU analysis, keeping physical completion
separate from adoption of the current answer. Saved receipts can be checked
without executing the work. The trace explorer retains its generated workloads.
A [queue model](https://github.com/T92T1914/adaptive-timing-engine/blob/84ef33951baace37653fb6cd8f88ea7d27fe0f03/docs/queue-model.md)
predicts how many requests the worker computes and keeps, then sets that beside
the real worker on a virtual clock. All 30 Poisson comparisons agree, evenly
spaced and bursty arrivals miss, and the project names each miss.
A [GPU queue study](https://github.com/T92T1914/adaptive-timing-engine/blob/942518f/docs/gpu-queue-study.md)
puts a real calculation on an RTX 4090 under the worker and sets predictions
written beforehand beside what it did. Most of them miss.
Letting the calculation
[stop itself between chunks](https://github.com/T92T1914/adaptive-timing-engine/blob/4a94bf6c2522608d434af41869162188a3be2d72/docs/gpu-queue-study.md#the-cooperative-stop),
which is not forced cancellation, lowered the stale share of busy GPU time in
all 16 cells measured on one shared desktop card. The kept results were not
fresher in general.
A
[queue depth study](https://github.com/T92T1914/adaptive-timing-engine/blob/6a66138ab4ef3e0cf27b53df8e120937b2b44fd4/docs/gpu-queue-depth.md)
varies how many chunks of that calculation stay queued on one CUDA stream, on one
card. Its runs show fewer synchronizes per pass at greater depth. The median time
from a newer request to the end of a stopped pass was longer with every chunk
queued than with at most one. Against predictions committed beforehand, about
600 of 960 predicted cells miss by more than 25 percent. No queued chunk is removed, and
nothing there is a latency bound.
These studies do not establish real time guarantees or a validated model of
human behavior.

<picture>
  <source media="(max-width: 680px)" srcset="assets/explainers/adaptive-obscur-narrow.png">
  <img src="assets/explainers/adaptive-obscur-wide.png" alt="Worked example in three rows: new requests, the calculation and the answer in use. Request 0 finishes too late and is rejected. The newest request, 100, is calculated and becomes the current answer at revision 101. Two calculations ran and 99 waiting requests were replaced." width="900">
</picture>

A newer request can replace waiting work without claiming that an older running
calculation has stopped.
[Explore the project](https://t92t1914.github.io/adaptive-timing-engine/) ·
[Source and limits](PROFILE_EXPLAINERS.md) ·
[Full size infographic](assets/explainers/adaptive-obscur-wide.png)

<details>
<summary>Open the retained worker figure and appearance alternatives</summary>

<a href="https://github.com/T92T1914/adaptive-timing-engine/blob/f7aa539372120217e5739dfb0d2dcbd5120888d5/docs/visual-example.md">
  <picture>
    <source media="(min-width: 1024px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/T92T1914/adaptive-timing-engine/f7aa539372120217e5739dfb0d2dcbd5120888d5/docs/adaptive-timing-obscur-wide.png">
    <source media="(min-width: 1024px) and (prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/T92T1914/adaptive-timing-engine/f7aa539372120217e5739dfb0d2dcbd5120888d5/docs/adaptive-timing-clair-wide.png">
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/T92T1914/adaptive-timing-engine/f7aa539372120217e5739dfb0d2dcbd5120888d5/docs/adaptive-timing-obscur.png">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/T92T1914/adaptive-timing-engine/f7aa539372120217e5739dfb0d2dcbd5120888d5/docs/adaptive-timing-clair.png">
    <img src="https://raw.githubusercontent.com/T92T1914/adaptive-timing-engine/f7aa539372120217e5739dfb0d2dcbd5120888d5/docs/adaptive-timing-clair.png" alt="Recorded worker example: 101 requests, two calculations, 99 replacements and one stale completion. The final result is payload 100 at revision 101." width="900">
  </picture>
</a>

</details>

### Clair and Obscur

[Clair and Obscur](https://t92t1914.github.io/clair-obscur-themes/) are two appearances built around black and white, covering application themes, phone icons and a Garmin watch face candidate.
All downloads are labeled as previews while native acceptance remains open.
The browser and Discord downloads still use the earlier colored palette, not the black and white one.
[Project README](https://github.com/T92T1914/clair-obscur-themes/blob/67663ce3347f44e63437f743770b62c48c0fda3f/README.md)

The shared visual theme family has downloadable packages and previews, installation guidance
and recovery instructions. Package and browser preview checks remain separate from complete
native compatibility, restart persistence, signing and store approval. The shared
palette also supplies a [Garmin watch face candidate](https://github.com/T92T1914/clair-obscur-themes/blob/67663ce3347f44e63437f743770b62c48c0fda3f/docs/garmin-watchface.md)
and [phone icons](https://github.com/T92T1914/clair-obscur-themes/blob/67663ce3347f44e63437f743770b62c48c0fda3f/docs/samsung-icons.md).
The current watch source is 0.15.0, a simulator checked candidate that offers
Clair and Obscur as two styles in the face editor on the watch.
The 0.12.0 watch face, the version recorded on the watch, has simulator results
for its active views and a bounded simulator check of its corrected always on
cycle. It was transferred once to the target watch on November 4, 2026, with an
exact readback. Activation and normal running on the watch are user reported, not
independently recorded. Always on dim and wake behavior on the watch, live field values,
physical reload, power, extended runtime and wrist readability remain unchecked.
A scoped earlier phone theme was
applied, while full icon assignment, launcher behavior and restoration remain
separate checks. A separate [Clone Hero skin candidate](https://github.com/T92T1914/clair-obscur-themes/blob/d96a4a084d0441faa4cf4647aaa37a187dc6f33d/docs/clone-hero.md)
has four color profiles, two video highways and two still highways, built from
the same tokens. It has its own version, and native play in the game is not
checked yet.

<picture>
  <source media="(max-width: 680px)" srcset="assets/explainers/themes-obscur-narrow.png">
  <img src="assets/explainers/themes-obscur-wide.png" alt="Two palettes drawn as swatches with their hex values. Clair is light, with a white canvas and black text. Obscur is dark, with a black canvas and white text. Below, the hosts the family has packages and previews for: Chrome, Edge, Brave, Firefox, Vivaldi, Opera GX, Equibop, Vencord, BetterDiscord, phone icons and a Garmin watch face candidate. The browser and Discord downloads still use the earlier colored palette." width="900">
</picture>

The swatches show five of the shared color values in `tokens-monochrome.json`, version 1.0.0. A working preview does not
establish native installation, restart persistence or complete host compatibility.
[Explore the project](https://t92t1914.github.io/clair-obscur-themes/) ·
[Source and limits](PROFILE_EXPLAINERS.md) ·
[Full size infographic](assets/explainers/themes-obscur-wide.png)

## Newer projects

- [Small Language Model Study](https://github.com/T92T1914/small-lm-study) plans five measured experiments on a GPT-2 124M shaped model to be trained from scratch on one RTX 4090. The first two of six scaling sweep runs are done at about 30 million parameters, each from one seed with no interval. Validation loss ended at about 4.9 nats per token, and at about 4.0 with four times the training tokens. No test set has been scored. [Project README](https://github.com/T92T1914/small-lm-study/blob/9c01d719f41f9eeb96f84a7116c28f5e72e66e3b/README.md)
- [Quantized decode kernels](https://github.com/T92T1914/quantized-decode-kernels) holds weight only 4 bit and 8 bit matrix kernels for the decode step of a small transformer model on one RTX 4090, each written in CUDA and in Triton and timed against predictions. [Project README](https://github.com/T92T1914/quantized-decode-kernels/blob/ea42aba28fa89e03901754a7ce9131cd849a3422/README.md)
- [Replay order book](https://github.com/T92T1914/replay-order-book) builds a limit order book in C++20 from a replayed public market data feed. On December 26 and 27, 2026 I timed 36 runs on messages from one recorded AAPL day on my desktop, and one result is in the table above. Nearly all of that time is waiting before the book thread takes a message, so it says more about my PC with its other programs open than about the book. The messages came from memory, so no network is in the time. [Project README](https://github.com/T92T1914/replay-order-book/blob/d8f995328a4b597eca3abf694adb9b55c4879922/README.md)

## How I approach the work

I keep examples, tests, measurements and design notes close to the code because
I want to understand the decisions and be able to explain them.

Sometimes the
useful result is an improvement. Sometimes the simpler approach wins or the
evidence does not settle the question. In my freight replay on first releases,
carrying the last BTS value forward missed by about 1.6 points on average and
my model by about 1.9.

These projects matter to me outside a job search. They are not claims of
deployment in a live logistics or emergency operation.

[My LinkedIn profile](https://www.linkedin.com/in/t92t1914/) has my experience and education.

[Read in another language](TRANSLATION.md): browser translation help, with code and evidence kept exact.
