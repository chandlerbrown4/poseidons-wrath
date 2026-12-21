# Poseidon’s Wrath · Generation 16

[Compare the bowls in 3D](https://chandlerbrown4.github.io/poseidons-wrath/#C0,H16,12,0,0,102,1,0.25,0.2,1,40,0.04,1,1) · [Matched results](means.csv) · [Run ledger](runs.csv) · [Geometry](designs.json)

**Can one iris splash small drops like R1 and keep the large splashes of N2d?** Yes, in the model. The harder part is getting every capsule through the outlet in time.

**C0 came closest to meeting the exit requirement.** Across 54 drops it averaged 14.28 mL and cleared 53 by 600 ms. The last capsule cleared at 606.49 ms. H16 averaged 16.34 mL and missed eight deadlines. No design earned a clean pass.

## The hybrid

H16 keeps N2d’s chamber, lip shape, spring, damping and mass. A simulated diameter gauge sets two things before the drop, the space around the capsule and the depth at which the catch releases. The catch can also release at 0.48 mm of radial travel. The same settings apply to every capsule of a given diameter, regardless of speed, length or mass.

| Diameter (mm) | Gap per side (mm) | Release depth (mm) |
|---:|---:|---:|
| 15 | 2.25 | 36 |
| 18 | 2.60 | 36 |
| 22 | 3.15 | 55 |
| 25.4 | 3.95 | 85.46 |
| 30 | 3.15 | 85.46 |
| 31.6 | 3.85 | 58 |
| 35 | 4.375 | 85.46 |
| 40 | 5.60 | 85.46 |

The cam interpolates between these settings. At 15 mm it starts as tight as R1 but can release 36 mm earlier. At 31.6 mm it gives the capsule about 0.31 mm more room on each side than N2d and releases about 27 mm earlier. At 35 mm and above, N2d and H16 have identical geometry and release settings.

The simple transplant of R1’s gap and release depth at the first three settings missed the 16.91 mm exit. With the earlier release H16 cleared that drop in 444 ms. The 31.43 mm capsule that took 896 ms in N2d passed in 515 ms and delivered 22.21 mL instead of 11.96.

## Did it work on new drops?

The original 15 cases were part of design selection. H16 delivered 17.9904 mL per drop there. A separate set of 15 new drops gave 17.9884 mL. Both round to 17.99 mL. The exit results tell the two tests apart.

| 1.25 mm grid | Mean mL | Hits | Tail cleared by 600 ms |
|---|---:|---:|---:|
| Original 15, H16 | 17.99 | 15/15 | 15/15 |
| All 25 design drops, H16 | 17.52 | 25/25 | 25/25 |
| New 15, R1 | 15.64 | 15/15 | 11/15 |
| New 15, N2d | 17.19 | 14/15 | 12/15 |
| New 15, H16 | 17.99 | 15/15 | 11/15 |
| Four additional 15–19 mm stress cases, H16 | 1.10 | 4/4 | 3/4 |

![Delivery and missed exits across the 15 new drops](comparison.png)

The nine small design drops averaged 1.94 mL for H16, 2.07 for R1 and 0.74 for N2d. The six drops at or above 35 mm averaged 43.08 for both H16 and N2d. H16’s largest new splash, **53.96 mL**, came from the 39.82 mm capsule. N2d matched it. The gain came from smaller sizes.

We continued the five late H16 runs to one second. Two cleared at 667 and 975 ms. The 16.5, 21.8 and 23.9 mm capsules still hadn’t cleared. All five retain the original failures. R1 tripped the energy check on design case 19. We omit its affected averages and keep smaller-timestep repeats in [diagnostics](diagnostics.json).

## How the search worked

We screened nine small and nine mid-size cam curves. Both sections meet at the same 25.4 mm setting. The score separates by section because the simulator starts each drop from rest. This lets us search 81 possible pairings without running the same physics 81 times. We rejected missed exits, invalid runs and numerical audit failures. Each dry drop cost five points, tapering to zero at 0.05 mL.

We took the three leaders in each section to 1.50 and 1.00 mm grids at 15 and 30 mm respectively. We used the lowest result across grids for those two sizes. S1 and M1 won. Before reusing a run we checked the entire wall profile at solver input precision and every material and release parameter. The other three design sizes use unchanged N2d settings. [Section results](selection.json)

The five standard sizes averaged 22.74, 22.59 and 24.71 mL for H16 as the spacing decreased from 1.50 to 1.25 to 1.00 mm. The 15 mm capsule scored zero on the outer two grids and 0.07 mL on the middle grid. Hits count any positive volume. A trace hit may disappear under refinement.

The [original solver and target](../METHODS.md) count unblocked first contact by 216 ms, including the assumed cleft surface. Changing that surface from 195 to 185 or 205 mm shifts the new-set average from 17.99 to 18.89 or 17.28 mL. The 39.2 mL goal is an average. The model assumes vertical, centered rigid capsules, axial symmetry, ideal pre-sizing and a straight passage. The test cannot establish real-world clog resistance.

## What happens if the opening widens sooner?

Once we’d seen the failures, we tried four curves with more room or earlier release for small capsules. We tested each on all 44 cases. The 15 new cases above had now become part of the tuning set. All four revisions cleared those 44, but the wider settings left more drops dry.

C0 scored highest after the dry-drop penalty with **13.92 mL** and 32 hits. C1 led on raw delivery with **14.29 mL** and 26 hits. Both reached 53.96 mL once. They share H16’s profile from 31.6 mm upward. C0 starts with a 3 mm gap per side and releases at 18 mm of penetration for diameters up to 21 mm. C1 uses 4.5 and 32 mm respectively. [Cam settings](clearance-designs.json) · [Four-way results](clearance-ranking.json)

### Ten more drops after freezing C0 and C1

| Model | Mean mL | Hits | On-time exits |
|---|---:|---:|---:|
| H16 | 17.02 | 9/10 | 7/10 |
| C0 | 15.83 | 8/10 | 9/10 |
| C1 | Incomplete | 7/9 valid | 8/9 valid |

We excluded C1’s average because its pressure residual reached 0.0131 on the 24.72 mm drop, above the 0.01 threshold. We reran all three on that case with half the Courant setting and kept the diagnostic separate. C1 passed at the smaller step, but C0’s volume shifted from 0.17 to 6.92 mL. This individual drop is sensitive to timestep choice.

[Full comparison](comparison.csv) · [H16 and C0 runs](final-tests.json) · [C1 runs](volume-tests.json) · [Smaller-step diagnostic](final-step.json)

The 36.58 mm drop took 606.49 ms in all three designs. We kept the 600 ms cutoff. Two more H16 cases remained unresolved at one second. [Extended exits](final-late.json) · [C1 extended exit](volume-late.json)

Across all 54, C0’s 14.28 mL is 36.4% of the goal and H16’s 16.34 mL is 41.7%. The combined averages include cases used to tune both designs. The last ten are the clean comparison after the revisions. C0’s 15.83 mL there is 40.4% of the goal.

## Reproduce locally

Use the dependencies in the [methods](../METHODS.md) and run the [Generation 15 steps](../g15/README.md#reproduce) first to build its replay. Run all commands from the repository root. Start with an empty g16/cache when changing any inputs, solver or curves. The script resumes by filename. Generation 16 reuses original G15 scores when the solver inputs match. The primary grid is 1.25 mm. Cases 0–24 are the previous workloads. Cases 25–39 use five size strata per block and seeds 163921–163923. Cases 40–43 stress the small end with seed 16605. Cases 44–53 use seeds 163924 and 163925. Every listed mean includes zeroes and late exits. A numerical failure leaves the mean undefined.

```sh
export PYTHONPATH=.:research
sh build.sh
python3 research/generation16.py screen select holdout
python3 research/g16_results.py
python3 research/g16_chart.py
python3 research/g16_clearance.py
python3 research/g16_final.py
python3 research/g16_volume.py
python3 research/g16_step.py
python3 research/g16_replay.py
node viewer/check.cjs g16/Replay16.html
python3 research/recordings.py
python3 research/public_results.py
python3 pages.py
node viewer/check.cjs site/index.html
```
