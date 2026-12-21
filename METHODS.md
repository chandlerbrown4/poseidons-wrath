# Methods and reproducibility

## Watch the replay locally

The [public viewer](https://chandlerbrown4.github.io/poseidons-wrath/) works without installing anything. To serve your own copy, run these commands in the repository root with Python 3.12. Open `http://localhost:8000` in a browser that supports WebGL.

```sh
python3 pages.py
python3 -m http.server 8000 --directory site
```

The build combines the original 84 recordings in [Replay.html](Replay.html) with 45 more in [viewer/recordings](viewer/recordings). It also writes a standalone file, `site/Poseidons-Wrath.html`, with 51 recordings for five designs. You can open that file offline.

## The H16 record drop

Case 39 in [the run ledger](g16/runs.csv) is the largest H16 hit in the 54-drop comparison. It uses a 39.82337 mm wide, 180.39121 mm long, 222.22804 g capsule at 1.66764 m/s. The 1.25 mm run delivered 53.9603 mL by 216 ms. The tail passed the outlet at 345.52 ms. The new replays use index 14, preserving existing links. These are repeat runs of the same input, so they add no independent trials.

[First contacts](g16/landing.csv.gz) are headerless rows of time in seconds, x and y in mm, volume in mL and a center flag (1 for the central oval, 0 for either cheek). The coordinates cover one quadrant. Mirror across both axes and give each copy one quarter of the volume. The animation bins projected positions at 1 mm, smooths with a 3 mm Gaussian and shows cumulative mL per projected square centimeter. Its numbers sum the unsmoothed weights. The map measures first contact, not how water spreads on skin.

The housing and exploded assembly use H16’s starting profile for this capsule. The ring supports and seams illustrate one construction. The close-up uses the recorded motion. The two bowls in the opening clip use the nearest recorded time steps at roughly 3 ms intervals. The size chart uses cases 0–43 in the ledger and 44–53 in [the final tests](g16/final-tests.json).

To regenerate from the repository root, use the dependencies in section 8. The Blender step is optional if you keep the supplied hardware renders.

```sh
export PYTHONPATH=.:research
sh build.sh
python3 research/peak.py
python3 art/profiles.py
blender -b --factory-startup -P art/studio.py -- H16 H16-explode
python3 art/record.py
python3 art/impacts.py
python3 pages.py
node viewer/check.cjs site/index.html
node viewer/check.cjs site/Poseidons-Wrath.html
```

## How to read the studies

The **iris** is the opening that widens to let the poop pass. The **gap** is the space on either side of the poop. The **grid** divides the water into small cells for the calculation. Fine grids use smaller cells. Replaying the same drop on a different grid helps us see how much the answer depends on cell size.

The sections below describe the [original seven bowls](STUDY.md). [Generation 15](g15/README.md) counted the cleft during the search. [Generation 16](g16/README.md) tried to keep the splash while letting more sizes through. Each study includes its own results and instructions.

[Return to the paper](README.md) · [Both target scores](data/targets.csv) · [Original measurements](data/results.csv) · [Paired statistics](data/paired.csv) · [Outlet checks](data/clearance.csv)

## 1. Whose toilet is this?

We used the numerical half-widths in noclipepe’s [published profiles](https://github.com/noclipepe/poseidons-kiss/blob/9c4248d94d42259cb5ef2a7fac4f95da7d5c60f5/part-1-bowls/data/profiles.csv), with names from [shapes.py](https://github.com/noclipepe/poseidons-kiss/blob/9c4248d94d42259cb5ef2a7fac4f95da7d5c60f5/part-1-bowls/shapes.py). The values below are millimeters. Row numbering starts at zero after the header. Custom #18 is the eighteenth generated shape following six references. Its 88 mm base expands to 304 mm at 40 mm above the floor. The left and right walls agree for all four selected profiles.

| Profile | Row | −100 | −60 | Waterline | +50 | +110 | +160 | +200 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Classic oval | 0 | 62 |105|136|161|193|204|206|
| Wide basin |4|128|161|186|194|199|204|206|
| Deep funnel |2|36|55|85|111|150|180|206|
| Custom #18 |23|44|152|158|189|194|205|206|

We connected the points with straight lines and revolved the profile about its centerline. The walls rise vertically above the rim at +140 mm. We replaced the floor with a slope from −100 mm to a 45 mm radius outlet at −120 mm. A straight water-filled tube extends to −420 mm.

We held the waterline constant. On the 1.25 mm grid the four static bowls hold 3.21–10.71 L including the tube. F holds 2.73–2.75 L. Adding the outlet changes the amount of water, the pressure and the capsule’s path.

The [original experiment](https://github.com/noclipepe/poseidons-kiss/blob/9c4248d94d42259cb5ef2a7fac4f95da7d5c60f5/docs/METHODS.md) moved a circle along prescribed paths in a plane. It used offsets, a different clock and a 6 mm grid. We borrowed the wall dimensions and the high-splash test. All comparisons here use our solver and modified profiles.

## 2. Matched cases

Every design receives the same centered, vertical, rigid capsule, initially tangent to still water at time zero. The slots in each row of [run.py](research/run.py) are diameter and tip-to-tip length in mm, mass in grams and initial downward speed in m/s.

| Case | Diameter | Length | Mass | Speed |
|---|---:|---:|---:|---:|
| 0 |15|100|17|1.42|
| 1 |25.4|100|49.627|1.59|
| 2 |30|150|105|1.59|
| 3 |35|185|175|1.65|
| 4 |40|168|200|1.74|

We reused these five design cases. We froze the three finalists before generating cases 5–14 with NumPy default_rng seed 71426. We draw one diameter D per 2.5 mm stratum from 15 to 40 mm. Linear interpolation from the smallest to the largest diameter gives a nominal length L of 95 to 175 mm and speed of 1.42 to 1.74 m/s. Add uniform jitter of ±14 mm and ±0.08 m/s, respectively. Multiply capsule volume πD²(L − D/3)/4 by a density drawn uniformly from 0.96 to 1.07 g/mL, accounting for units. The code draws length, density and speed in that order. It rounds inputs to five decimals. We report equal-weight averages, including misses. Correlation between size and speed is built in.

## 3. The iris

Generation 14 screened six starting designs, six offspring and a narrower variant. We rejected designs that missed an exit deadline. For each size, we used the lowest cheek volume across grids and deducted up to 5 mL for a dry or nearly dry drop. We kept F, R1 and R3 fixed for the benchmark. All benchmark tables report volume before penalties.

An ideal gauge gives the iris the capsule diameter D before entry. The starting radius is D/2 plus a gap interpolated linearly between the two values below. The 36 mm insert narrows to a short cylindrical throat, then flares. One radial displacement describes the entire lip. Pressure moves it against a spring and damper. The catch releases at the specified tip depth or 0.48 mm of radial travel, whichever comes first. The solver accounts for energy lost on release. It omits the gauge linkage, reset, work and displaced water during sizing.

| Model | Gap at 15 / 40 mm | Release depth | Return spring N/m | Detent N/m | Moving mass g |
|---|---:|---:|---:|---:|---:|
| F |3.80 / 4.35|90.00|120.0|112000|20.00|
| R1 |2.25 / 5.45|72.07|110.8|76200|21.62|
| R3 |2.65 / 4.04|70.81|142.9|103288|20.12|

The complete shape functions are in [run.py](research/run.py) and [genes.json](solver/genes.json). The Open control replaces the insert by a 49.8 mm radius bore. Locked preserves F’s case-specific gap and suppresses motion using zero spring and effectively infinite inertia. Both controls retain the surrounding chamber. They test opening geometry and motion separately. Neither tests how to build the gauge.

## 4. Solver and scoring

The [C++ solver](solver/solver.cpp) transfers velocity between liquid markers and a cylindrical staggered grid, applies gravity at 9.81 m/s² and projects with 32 sweeps per step. Water density is 998 kg/m³. The FLIP blend is 0.99. Steps are capped at 1 ms and reduced with a Courant setting of 0.42. Water pressure changes body velocity. The free-surface rule treats sparsely filled cells above +5 mm as pressure-free below a 25% occupancy threshold. Their markers retain volume. Gas pressure, viscosity, wetting and surface tension are omitted. We use the symmetric one-sector solver. A 3D rendering does not restore missing asymmetric modes.

Each marker starts with volume 2πr h²/4. The [contact code](solver/observer.h) samples each ring at 24 angles across one quadrant and uses reflection symmetry for the rest. At each angle it checks the segment traveled during the step. The seat at 140–155 mm blocks a hit if the water strikes it first. Scoring ends at 216 ms. These surfaces exert no force, so spray can travel through them in the replay.

### What counts as a hit?

The original surfaces are the lower halves of two ellipsoids centered at (±82.5, 0, 205) mm with radii (57.5, 100, 45) mm. Their inner edges sit 50 mm apart. The original search, film, impact map, iris close-up, [summary](data/summary.csv) and [paired tests](data/paired.csv) use this definition.

For the revised score we added an oval at 195 mm, centered over the water, with lateral and fore-aft radii of 40 and 80 mm. Only upward crossings inside the oval count. For each angle we count the first unobstructed hit on either cheek or the oval. A separate flag for each trial height keeps later hits from adding volume twice. We also tried 185 and 205 mm. These are assumptions about the cleft. We have no anatomical measurements to calibrate them.

We reran all 305 scoring cases and checked each original cheek volume against the archive to within 0.0000001 mL. [targets.csv](data/targets.csv) lists total and center-first volumes at each height. A parcel can hit the oval first and later reach a cheek, so adding center-first volume to the original cheek score would overcount. For example, R1’s 40 mm drop on the 1 mm grid scored 33.54 mL on cheeks alone. At 195 mm, 20.41 mL hit the center first, and the combined score rose by 19.32 mL to 52.85 mL.

We stop following water at 210 mm, so a height at that limit is a lower bound. A high splash requires three simultaneous water markers above 97 mm in the radial section. The marker count depends on grid spacing and differs from a planar model.

We check for energy gain below 1%, marker-volume drift below 10⁻⁶ mL, grid-support discrepancy below 5%, CFL below 1 and a normalized residual below 0.01. Passing these checks leaves uncertainty about real-world accuracy.

For the exit test we ran each finalist until the tail passed −120 mm and the scoring window closed, with a 600 ms deadline. Two late runs continued for up to one second to measure the delay. The model has no paper, curved trap or repeat loads.

## 5. Statistical interpretation

Each mean gives equal weight to each drop, including misses. We report the 15 cases on each grid separately. The finer 1 mm grid repeats only the original five. Running a case on another grid adds no independent observations.

For the original cheek scores we subtracted each comparator from F case by case. We resampled the paired differences with replacement 20,000 times (seed 215) and took the 2.5th and 97.5th percentiles of the means. The two-sided exact sign test omits ties and assumes independent, equally likely signs. We made no adjustment for multiple comparisons.

On the ten new cases at 1.25 mm, F beat Classic eight times and tied twice (p = 0.0078). The paired interval was +2.91 to +13.76 mL. For F minus R1 it was −0.30 to +3.38 mL. These intervals describe how the choice of cases affects the original result. They tell us little about errors in the physics. We report descriptive means for the revised target.

## 6. Reproduce

Use Python 3.12, a C++17 compiler, FFmpeg with libx264 and either macOS system fonts or DejaVu. The archived run used Apple Clang 21. The display uses locally bundled [Three.js](viewer/THREE-LICENSE).

To check the archive and rebuild the hosted viewer from the portable file, run these commands from the repository root.

```sh
python3 -m pip install -r requirements.txt
python3 research/analyze.py
python3 research/verify.py
node viewer/check.cjs
python3 pages.py
```

To repeat the target comparison and rebuild the 84 replays, start in a clean checkout. The runner caches completed cases in scores/ and extra frames in extended/. Move both aside before changing any solver or input. A different compiler or machine can change the trajectory. The runner stops if the original cheek volume differs from the archive.

```sh
sh build.sh
c++ -std=c++17 solver/test_contact.cpp -o /tmp/wrath-contact
/tmp/wrath-contact
python3 research/rescore.py
python3 research/replay.py
python3 research/verify.py
```

To regenerate the original simulation archive as well, run the following in a separate clean checkout before the target comparison. Keep the supplied wall profiles. Each runner skips completed files.

```sh
mv data data-original
mv clearance clearance-original
mv late late-original
mv raw raw-original
mkdir data
cp data-original/walls.json data/
sh build.sh
python3 research/run.py
python3 research/late.py
python3 research/analyze.py
```

## 7. Data dictionary

- **targets.csv** identifies each run by model, case and grid spacing. The three total columns include the cleft at the height in mm given in the header. Each center column gives the portion that hit the oval first. All volumes are mL.
- **results.csv** has one scoring window per model, case and spacing h (mm). D and L are mm, g is grams, v is m/s. ml and captured216 are first-contact mL. peak is mm. max97 is a count. initialMl includes the submerged extension.
- **clearance.csv** contains longer diagnostics. passTime is seconds, negative if uncleared. tip and travel are mm. ml can include late hits. Use captured216 for comparisons. first uses 1 as the no-hit sentinel. fired uses −1 for no release.
- **summary.csv** lists per-grid means, medians, maxima, positive hits, hits ≥0.05 mL, high events, maximum recorded height and means by subset. **paired.csv** reports F minus each comparator. n = 10 selects the new cases.
- **raw** contains sampled frames and contacts for the 30 and 40 mm examples. Contact columns are time (s), x, y, z (m) and volume (mL). Reflect each quadrant sample four ways with one quarter weight. The display thins the liquid markers. Counts and volumes always come from the full solver. [frames.h](solver/frames.h) and [replay.py](research/replay.py) define the binary layout.

For an optional headless geometry check with a current Node.js installation, run `node viewer/check.cjs`. To verify the movie stream, run `ffmpeg -v error -i Poseidons-Wrath.mp4 -f null -`. Neither check requires a network connection.

## 8. Figures and hosted replay

The [Blender studio](art/studio.py) revolves the archived wall profiles into sectioned metal shells. Outer thickness, segmentation, seals, lighting and surface finish are illustrative. The paired hero and finalist clips use a fixed housing pass and an orthographic projection of the sampled rings. We distribute points around the azimuth for visibility. The metal pass shows the initial iris geometry throughout. The [moving section](figures/iris.webp) and interactive viewer apply the recorded displacement to the lip. The conceptual water-entry diagram has no simulated measurements.

The supplementary [design search](history/search.csv) is a separate Generation 14 archive. Select rows with series equal to search to obtain the 180 screening runs displayed in the diagram. For each surviving candidate, take its minimum delivered mL over the grids for each size, subtract 5 × max(0, 1 − minimum / 0.05), then average over sizes. The [ranking](history/ranking.json) contains the minima, parameters and adjusted scores. Selection and benchmark results refer to different workloads.

For the publication artwork use the supplied renders, or rebuild them with Blender 4.1 after regenerating the profiles. For matching typography the published render uses macOS Arial, Arial Black and Menlo. Other platforms can use DejaVu with small layout differences. Run from the repository root. The art scripts import drawing functions from film.py and render.py.

```sh
python3 -m pip install -r art/requirements.txt
export PYTHONPATH=.:research
# Optional regeneration of the supplied static Blender passes
python3 art/profiles.py
blender -b --factory-startup -P art/studio.py
# Rebuild publication artwork and the film
python3 art/plates.py
python3 art/targets.py
python3 art/story.py
python3 art/movie.py
```

GitHub Actions runs the headless viewer check and [pages.py](pages.py) before deploying only the generated site directory. The hosted page loads only the tracks you choose. Single-bowl mode can follow each finalist through the outlet at 1 and 1.25 mm. The score stays fixed after 216 ms. Older shared links preserve the original cheek score. It requires WebGL and browser gzip decompression support. The archived [Replay.html](Replay.html) embeds the 84 original tracks. The [1200 × 630 sharing image](figures/social.jpg) is the site's Open Graph preview.
