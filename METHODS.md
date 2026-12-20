# Methods and reproducibility

[Return to the paper](README.md) · [Numerical results](data/results.csv) · [Paired statistics](data/paired.csv) · [Outlet checks](data/clearance.csv)

## 1. Whose toilet is this?

We used the numerical half-widths in noclipepe’s [published profiles](https://github.com/noclipepe/poseidons-kiss/blob/9c4248d94d42259cb5ef2a7fac4f95da7d5c60f5/part-1-bowls/data/profiles.csv), with names from [shapes.py](https://github.com/noclipepe/poseidons-kiss/blob/9c4248d94d42259cb5ef2a7fac4f95da7d5c60f5/part-1-bowls/shapes.py). The values below are millimeters. Row numbering starts at zero after the header. Custom #18 is the eighteenth generated shape following six references. Its 88 mm base expands to 304 mm at 40 mm above the floor. The left and right walls agree for all four selected profiles.

| Profile | Row | −100 | −60 | Waterline | +50 | +110 | +160 | +200 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Classic oval | 0 | 62 |105|136|161|193|204|206|
| Wide basin |4|128|161|186|194|199|204|206|
| Deep funnel |2|36|55|85|111|150|180|206|
| Custom #18 |23|44|152|158|189|194|205|206|

We join successive points with straight lines, revolve the result about the centerline and stop expanding at the shared rim height of +140 mm. The solver continues the rim radius vertically above that height. We replace the closed floor with a linear connection from −100 mm to a 45 mm radius at −120 mm. A straight water-filled extension ends at −420 mm for all designs. This changes the water inventory, pressure field and path of the body. We cannot infer how the original closed bowls would behave. The four static cases contain about 3.21–10.71 L including the extension on the 1.25 mm grid. F contains about 2.73–2.75 L. We fix the waterline and allow volume to vary.

The original [experimental design](https://github.com/noclipepe/poseidons-kiss/blob/9c4248d94d42259cb5ef2a7fac4f95da7d5c60f5/docs/METHODS.md) uses a planar circle, prescribed motion, lateral offsets, a different clock and a 6 mm grid. Our tests use the following protocol throughout. We borrowed dimensions and the high-splash diagnostic. We did not execute the original solver or use its output as reference measurements.

## 2. Matched cases

Every design receives the same centered, vertical, rigid capsule, initially tangent to still water at time zero. The slots in each row of [run.py](run.py) are diameter and tip-to-tip length in mm, mass in grams and initial downward speed in m/s.

| Case | Diameter | Length | Mass | Speed |
|---|---:|---:|---:|---:|
| 0 |15|100|17|1.42|
| 1 |25.4|100|49.627|1.59|
| 2 |30|150|105|1.59|
| 3 |35|185|175|1.65|
| 4 |40|168|200|1.74|

We reused these five design cases. We froze the three finalists before generating cases 5–14 with NumPy default_rng seed 71426. We draw one diameter D per 2.5 mm stratum from 15 to 40 mm. Linear interpolation from the smallest to the largest diameter gives a nominal length L of 95 to 175 mm and speed of 1.42 to 1.74 m/s. Add uniform jitter of ±14 mm and ±0.08 m/s, respectively. Multiply capsule volume πD²(L − D/3)/4 by a density drawn uniformly from 0.96 to 1.07 g/mL, accounting for units. The code draws length, density and speed in that order. It rounds inputs to five decimals. We report equal-weight averages, including misses. Correlation between size and speed is built in.

## 3. The iris

The finalist names come from the earlier Generation 14 search. Six seeds and six crossover mutations plus one narrow variant were screened. The selection procedure took the worst mesh result for each size, applied a penalty tapering from 5 mL at zero to zero at 0.05 mL and rejected failed passages. This benchmark compares the frozen designs on raw delivered volume. Earlier shapes in [history](history) illustrate changes in geometry only.

The initial bore radius equals D/2 plus a linearly interpolated radial gap. The 36 mm tall insert has a curved contraction, a short cylindrical throat and a flare. A single radial displacement coordinate controls the symmetric lip. Pressure loads the spring, damper and effective mass. The detent disengages at the listed tip penetration or at 0.48 mm radial stroke, whichever comes first. The solver tracks the loss of stored detent energy. An ideal upstream gauge is assumed. Its linkage, work, reset and liquid displacement during pre-sizing are outside the simulation.

| Model | Gap at 15 / 40 mm | Release depth | Return spring N/m | Detent N/m | Moving mass g |
|---|---:|---:|---:|---:|---:|
| F |3.80 / 4.35|90.00|120.0|112000|20.00|
| R1 |2.25 / 5.45|72.07|110.8|76200|21.62|
| R3 |2.65 / 4.04|70.81|142.9|103288|20.12|

The complete shape functions are in [run.py](run.py) and [genes.json](solver/genes.json). The Open control replaces the insert by a 49.8 mm radius bore. Locked preserves F’s case-specific gap and suppresses motion using zero spring and effectively infinite inertia. Both controls retain the surrounding chamber. They test opening geometry and motion separately. Neither tests how to build the gauge.

## 4. Solver and scoring

The [C++ solver](solver/solver.cpp) transfers velocity between liquid markers and a cylindrical staggered grid, applies gravity at 9.81 m/s² and projects with 32 sweeps per step. Water density is 998 kg/m³. The FLIP blend is 0.99. Steps are capped at 1 ms and reduced with a Courant setting of 0.42. Water pressure changes body velocity. The free-surface rule treats sparsely filled cells above +5 mm as pressure-free below a 25% occupancy threshold. Their markers retain volume. Gas pressure, viscosity, wetting and surface tension are omitted. We use the symmetric one-sector solver. A 3D rendering does not restore missing asymmetric modes.

Each marker represents an annulus with volume 2πr h²/4 at initialization. [The receiver](solver/observer.h) uses 24 midpoint angles over a quadrant, exploiting reflection symmetry. A permanent stop mask records the first interception at each angle by the seat or receiver. The receiver comprises two ellipsoids centered at x = ±82.5, y = 0, z = 205 mm with radii 57.5, 100 and 45 mm. The seat spans 140–155 mm. Only first unblocked entries on the underside by 216 ms qualify. The sensor does not apply forces. We stop tracking liquid at 210 mm. Heights there are censored. The 97 mm diagnostic counts at least three simultaneous meridional markers above the line. Marker counts depend on resolution and have a different physical meaning in planar and ring models.

We test for positive energy excess under 1%, marker-volume drift below 10⁻⁶ mL, grid-support discrepancy below 5%, CFL below 1 and a normalized residual below 0.01. These screens address specific numerical failures. They cannot establish accuracy. Separate runs continue each finalist until the entire capsule clears −120 mm and at least 216 ms have elapsed, or 600 ms passes. A timeout is a failed screen. Paper, repeated loads and curved plumbing are absent.

## 5. Statistical interpretation

We report both 15-case grids separately. The 1.25 mm grid is the finest with every case. The 1 mm comparison repeats the original five only. The same case on multiple grids never supplies extra independent observations. Within a grid, subtract each reference from F case by case. We resample paired differences with replacement 20,000 times using seed 215 and report the 2.5th and 97.5th percentiles of the means. These are descriptive case-mix sensitivity intervals. The engineered sample is small and stratified. Each two-sided exact sign test drops ties and assumes equiprobable independent signs. No adjustment for multiple comparisons was made. None of these calculations quantifies systematic physics error.

## 6. Reproduce

Use Python 3.12, a C++17 compiler, FFmpeg with libx264 and either macOS system fonts or DejaVu. The archived run used Apple Clang 21. The display uses locally bundled [Three.js](viewer/THREE-LICENSE).

Recompute the tables from the supplied JSON, then rebuild the media from the archived samples.

```sh
python3 -m pip install -r requirements.txt
python3 analyze.py
python3 replay.py
python3 film.py
python3 render.py
python3 verify.py
```

To rerun the physics, make a fresh copy of the package, move the existing outputs aside and run the following from its root. The runner resumes by file name. Never mix different solver versions in one cache.

```sh
mv data data-original
mv clearance clearance-original
mv late late-original
mv raw raw-original
mkdir data
cp data-original/walls.json data/
sh build.sh
python3 run.py
python3 late.py
```

Repeat the analysis and media commands. Small changes in compiler or hardware can change trajectories. The verification script checks integrity and consistency within a run. The text of the paper describes the supplied archive.

## 7. Data dictionary

- **results.csv** has one scoring window per model, case and spacing h (mm). D and L are mm, g is grams, v is m/s. ml and captured216 are first-contact mL. peak is mm. max97 is a count. initialMl includes the submerged extension.
- **clearance.csv** contains longer diagnostics. passTime is seconds, negative if uncleared. tip and travel are mm. ml can include late hits. Use captured216 for comparisons. first uses 1 as the no-hit sentinel. fired uses −1 for no release.
- **summary.csv** lists per-grid means, medians, maxima, positive hits, hits ≥0.05 mL, high events, maximum recorded height and means by subset. **paired.csv** reports F minus each comparator. n = 10 selects the new cases.
- **raw** contains sampled frames and contacts for the 30 and 40 mm examples. Contact columns are time (s), x, y, z (m) and volume (mL). Reflect each quadrant sample four ways with one quarter weight. The display thins the liquid markers. Counts and volumes always come from the full solver. [frames.h](solver/frames.h) and [replay.py](replay.py) define the binary layout.

For an optional headless geometry check with a current Node.js installation, run `node viewer/check.cjs`. To verify the movie stream, run `ffmpeg -v error -i Poseidons-Wrath.mp4 -f null -`. Neither check requires a network connection.

## 8. Figures and hosted replay

The [Blender studio](art/studio.py) revolves the archived wall profiles into sectioned metal shells. Outer thickness, segmentation, seals, lighting and surface finish are illustrative. The paired hero and finalist clips use a fixed housing pass and an orthographic projection of the sampled rings. We distribute points around the azimuth for visibility. The metal pass shows the initial iris geometry throughout. The [moving section](figures/iris.webp) and interactive viewer apply the recorded displacement to the lip. The conceptual water-entry diagram has no simulated measurements.

The supplementary [design search](history/search.csv) is a separate Generation 14 archive. Select rows with series equal to search to obtain the 180 screening runs displayed in the diagram. For each surviving candidate, take its minimum delivered mL over the grids for each size, subtract 5 × max(0, 1 − minimum / 0.05), then average over sizes. The [ranking](history/ranking.json) contains the minima, parameters and adjusted scores. Selection and benchmark results refer to different workloads.

For the publication artwork use the supplied renders, or rebuild them with Blender 4.1 after regenerating the profiles. For matching typography the published render uses macOS Arial, Arial Black and Menlo. Other platforms can use DejaVu with small layout differences. Run from the repository root. The commands below supersede the original film.py and render.py entry points for the new publication artwork. Keep the original two scripts as they supply shared drawing functions.

```sh
python3 -m pip install -r art/requirements.txt
export PYTHONPATH=.
# Optional regeneration of the supplied static Blender passes
python3 art/profiles.py
blender -b --factory-startup -P art/studio.py
# Rebuild publication artwork and the film
python3 art/plates.py
python3 art/story.py
python3 art/movie.py
```

GitHub Actions runs the headless viewer check and [pages.py](pages.py) before deploying only the generated site directory. The hosted page fetches independently compressed tracks. It requires WebGL and browser gzip decompression support. The portable [Replay.html](Replay.html) embeds the same tracks without network requests. The [1200 × 630 sharing image](figures/social.jpg) is the site's Open Graph preview.
