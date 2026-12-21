# Poseidon’s Wrath, generation 15

[Compare the bowls in 3D](https://chandlerbrown4.github.io/poseidons-wrath/#R1,N2d,12,0,0,102,1,0.25,0.2,1,40,0.04,1,1) · [Summary](comparison.csv) · [Runs](runs.csv) · [Original methods](../METHODS.md)

## Would we design a different toilet if we counted the cleft?

Yes. The original winner was F. Rescoring the same designs moved T3 from third to first, just 0.06 points ahead of F. The first new finalist, **P3**, passed every original benchmark drop. After we tuned the small opening on the benchmark, **N2d** delivered the most water among the designs that cleared all 15 on time. It averaged **17.31 mL** against R1’s 14.16 mL.

On five more drops drawn after tuning, all three contenders missed one exit. **No design met the 600 ms deadline on all 25 drops.**

![Mean volumes and exits on the same 15 simulated drops](comparison.png)

P3 averaged **16.28 mL**. F averaged **16.26 mL**. The difference is tiny compared with the effect of changing the grid. The useful distinction is that P3 cleared all 15 drops within 600 ms. F missed one. R1, our previous choice for the bench, cleared all 15 and averaged 14.16 mL.

On P3, **7.67 mL** of the average would have counted under the original rule. The rest would have gone uncounted. The center target is an oval at 195 mm. With it at 185 and 205 mm, P3 averaged 17.07 and 15.65 mL respectively. Those are assumptions about where water would hit a person.

## The last five drops

| Design | Last five mean | All 25 mean | Drops with contact | Exits by 600 ms |
|---|---:|---:|---:|---:|
| N2d | 13.27 mL | 16.33 mL | 20/25 | 24/25 |
| P3 | 16.47 mL | 16.30 mL | 24/25 | 24/25 |
| T3 | 12.85 mL | 14.90 mL | 25/25 | 24/25 |

These comparisons use the 1.25 mm grid. The last five (seed 151956) are the only cases generated after the final change. The combined means include the design drops, dry drops and timeouts. P3 and N2d are effectively tied on volume. P3 splashed more often. N2d was the only one of these three to pass every capsule within one second.

We kept the failures in the table and [extended the runs](overtime.json). N2d cleared a 31.43 mm capsule at **896 ms**. P3 and T3 still held a 16.91 mm capsule at one second. We stopped there. A timeout tells us nothing about a permanent clog in real plumbing.

## What changed inside the bowl?

N2b averaged 17.51 mL on the 15-drop benchmark but missed an exit at 17.05 mm. It also missed a 19.31 mm drop in the next five. For [N2d](small-cam.json) we raised the clearance at the small end from 2.43 to 3.65 mm per side. We kept the settings at 25.4, 30 and 40 mm fixed at 3.95, 3.15 and 5.60 mm. The wider opening let both small capsules through. N2d sent 0, 3.24, 19.22, 40.56 and 49.86 mL to the target across the five design sizes at 1.25 mm. The same 40 mm entry reached **52.80 mL** on the finest grid. Changing the center surface height by ±10 mm put the 15-drop mean between 16.59 and 18.61 mL.

P3 starts with 2.80 mm of space on each side of a 15 mm capsule, 4.47 mm at 30 mm and 4.86 mm at 40 mm. A straight interpolation between the endpoints would have left 4.04 mm at 30 mm. A wide chamber underneath feeds a short throat. The catch lets go when the tip reaches 64.04 mm below the water or the lip moves 0.48 mm, whichever happens first. These dimensions act together. The search doesn’t tell us how much each change contributed.

For a 40 mm capsule P3 delivered 48.73, 47.28 and 50.31 mL on the 1.50, 1.25 and 1.00 mm grids. R1 still holds the 52.85 mL individual record. The 15 mm drop scored zero on the finest grid. The mean over the five design sizes ranged from 20.99 to 24.35 mL. The 39.2 mL goal applies to the average across sizes.

## What we tested

1. We checked all 180 archived design cases. We reused the 45 combined scores for F, R1 and R3 and reran the other 135 to 216 ms. The exit times come from the original extended runs. The cheek-only scores reproduce the [original ranking](../history/ranking.json). See [the revised ranking](reranked.json).
2. For each size we scored first contact on either cheek or the cleft by 216 ms, with the seat blocking water. We used the lowest volume over grids and deducted up to five points below 0.05 mL. We averaged those five scores. A missed passage or numerical failure disqualified the design.
3. We crossed and mutated five leading designs on the 1.5 mm grid, added a revised R0 and bred a second group from the best four. Of 19 new designs, five advanced to 1.25 mm and three to 1 mm. P4 and P1 failed the advection stability check. N1 and N2 missed the exit deadline at 25.4 mm on the finest grid. [P3 survived](ranking.json).
4. We tried six more variants of N1 and N2 using a separate clearance setting at 25.4 mm. We checked the other four design sizes for identical profiles and settings before reusing those runs. The best variant of each parent advanced. [N2b and N1b](repair-ranking.json) cleared the design cases and then missed the 17.05 mm benchmark drop. The extra tuning makes these exploratory comparisons.
5. The main benchmark uses the same 15 drops as the last study on the 1.25 mm grid. It includes the five design drops, so the ten others are listed separately. We also generated five new cases with seed 151955. All means count dry drops. The exit clock continues after scoring ends. Simulated clearance through a straight insert cannot establish whether a toilet will clog.
6. R1 failed the energy check on case 19. We left its five-case average out. A [separate test](smaller-step.json) halved the Courant setting for every then-current comparator on that case. R1 passed at 32.33 mL. P3 changed from 44.37 to 37.21 mL. The results remain sensitive to numerical settings.
7. We tested the small-end revision on all changed profiles and reused identical runs above the breakpoint. We then froze N2d and ran the last five cases on N2d, P3 and T3. No later tuning used these cases.

## Reproduce

From the repository root with the [project dependencies](../requirements.txt) and [chart dependencies](../art/requirements.txt) installed, use a clean checkout or move aside any previous g15/cache directory. The simulator and scoring code are unchanged from the combined-target benchmark. The new search extends the diameter-to-gap curve.

```sh
export PYTHONPATH=.:research
sh build.sh
python3 research/generation15.py
python3 research/refine15.py
python3 research/generation15.py sensitivity
python3 research/small_cam15.py
python3 research/g15_late.py
python3 research/g15_report.py
python3 research/g15_chart.py
python3 research/g15_replay.py
node viewer/check.cjs g15/Replay15.html
```

[Designs](designs.json) and [repairs](repaired.json) list the gap at 15 and 40 mm, throat depth, chamber radius, flare exponent, release depth, return and catch stiffness, damping, mass, flex exponent and optional gaps at 30 and 25.4 mm. Distances are mm. Spring rates use N/m, damping uses N·s/m and mass uses kg. In runs.csv, exit is seconds with −1 for a timeout. Blank values indicate missing diagnostics or failed runs. Rows marked identical reuse the named parent.
