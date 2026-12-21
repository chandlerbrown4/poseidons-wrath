# The original study · Generation 14

We compared seven bowls in this first study. [See what changed in Generation 16](README.md) when we tested more sizes and adjusted the opening.

[**Play the 3D simulation**](https://chandlerbrown4.github.io/poseidons-wrath/) · [Methods](METHODS.md) · [Scores](data/targets.csv) · [Original film, cheeks only](Poseidons-Wrath.mp4)

[Poseidon’s Kiss](https://github.com/noclipepe/poseidons-kiss) used fluid dynamics to design a toilet that keeps your butt dry.

I wanted to see how wet I could get it. My one rule was that the poop still had to get through.

[![Synchronized 3D cutaways. A conventional oval produces a low splash. A narrow iris sends a crown of water into the seated target.](figures/hero.webp)](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,R1,0,0,0,102,1,0.25,0.2,1,40,0.04,1,1)

*Same 200 g drop, same 1.74 m/s entry speed. Classic oval delivers 0 mL. R1 delivers 52.85 mL in this simulation. Click the animation to slow it down.*

## 1 · How much water can a toilet send back?

We tried 15 drops. The wettest design averaged **16.26 mL** on the finest grid we ran for all 15. It also took too long to pass one of them. **R1 averaged 14.16 mL and cleared all 15** within 600 milliseconds.

That makes R1 my pick for a bench test. So far, the only butt involved is mathematical.

## 2 · Where the spray comes from

An object entering water can leave an air cavity behind it. When the cavity pinches shut, it can drive a thin column of water upward. [High-speed footage of a falling disc](https://arxiv.org/abs/0809.4344) shows how this **Worthington jet** forms.

![Illustrated stages of water entry, from displacement through cavity closure to a rising jet](figures/physics.webp)

*The diagram illustrates cavity collapse. Our solver leaves out trapped air, so we can’t say a Worthington jet caused the splash.*

We got the most spray by making the poop act like a plunger. A capsule descending through a narrow opening forces water back up through the ring of space around it. A wider capsule pushes aside more water and leaves less room for it to escape. Squeeze the gap too far and the pressure slows the capsule down.

## 3 · Teaching a computer to design the worst toilet

The computer could change the chamber, the narrowest part of the bowl, the spring stiffness and when the opening released. It got a point for every milliliter of water that hit the butt.

Our first attempt at a butt was two curved surfaces with **50 mm of empty space between them**. A jet straight up the middle could score zero.

**We’d left out the butt crack.**

We ran all 305 scoring cases again with a third surface tucked between the cheeks. Their lowest point sits 160 mm above the water. The new surface sits at 195 mm. We count each bit of water once, on its first contact with any of the three surfaces. Water that hits the seat first gets zero. The clock stops at 216 ms.

[Switch between the two scores](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,R1,0,3,0,216,1,0.03,0.035,1.6,109,0.04,0,1) under **Controls → Target**. On that R1 drop the counter goes from **33.54 to 52.85 mL**. The water followed the same path. We changed what counted as a hit.

### How we picked the finalists

The original search used the two cheeks. We kept its finalists so we could see how the new target affected the same designs.

![Search history showing six seeds, six mutations and a narrow variant, four failed designs and nine surviving scores](figures/search.png)

We started with six designs, mixed the three leaders’ dimensions and spring settings, then added random changes. That gave us six more designs. We also tried one narrower opening.

Each design faced five capsule sizes. For each size we took its lowest score across grids and deducted up to five points for delivering less than 0.05 mL. Missing the exit deadline once knocked a design out. That’s how R2 lost on a 25.4 mm capsule.

[F won the search](history/ranking.json). We kept R1 for its biggest splash and R3 for hitting the target consistently. Then we gave all three ten drops they’d never seen. [Search data](history/search.csv)

## 4 · Why we kept changing the hole

G3-00 averaged 3.92 mL with one capsule at three speeds. We set a goal of ten times that, **39.2 mL per drop**.

G3-00 had a 33 mm opening. Our biggest test poop was 40 mm wide.

![Six archived designs from fixed throat to adaptive iris with the measurements and workload for each](figures/evolution.webp)

| Design | What we changed | What happened |
|---|---|---|
| G3-00 | Narrowed the passage | 3.92 mL on the original workload. Only 8 of 512 later geometry checks cleared our margin. |
| W30 | Made room for bent, off-center bodies | **0 mL in all 22 held-out drops.** We had accidentally solved the original problem. |
| C2 | Let pressure move a flexible lip | 2.48 mL. The lip moved less than 0.2 mm. |
| P2 | Added a timed release and a bypass | 1.37 mL. Sealing the bypass raised it to 2.30 mL. |
| Z65 | Held the petals closed longer | 6.58 mL on five sizes. The smallest three stayed dry. |
| F | Sized the opening to the incoming body | 13.26 mL on those same five sizes. Only the smallest stayed dry. |

*These are the original scores. G3-00, C2 and P2 used three speeds. W30 had a separate clearance test. Only Z65 and F shared the five-size, 1 mm test.*

## 5 · An iris that opens under pressure

The simulation gives each iris the capsule diameter before the drop. F starts with 3.80 to 4.35 mm of space on each side. A real toilet would need a way to measure the incoming poop and set the opening in time.

![Exploded R1 cutaway identifying the upper bowl, retaining rings, segmented iris and lower chamber](figures/exploded.png)

*We drew the supports and seams around R1’s simulated wall profile.*

A catch holds the iris nearly shut while water rushes up around the capsule. The catch releases when the tip reaches a preset depth or the lip moves 0.48 mm, whichever comes first. Water pressure can then push the iris open against a spring.

[![R1 section replay showing the moving throat, measured bore, tip depth and accumulated target volume](figures/iris.webp)](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,R1,0,2,0,72,1,0.32,0.16,2.8,0,0.04,0,1)

*The R1 close-up shows the opening and total water reaching the cheeks and cleft on the 1 mm grid. [Watch the iris release.](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,R1,0,2,0,72,1,0.32,0.16,2.8,0,0.04,0,1)*

### How much did the spring help?

We ran the same 15 drops with F’s insert removed, locked in place and free to move.

| Mean mL including the cleft | 1.50 mm grid | 1.25 mm grid |
|---|---:|---:|
| No insert | 0.00 | 0.00 |
| Pre-sized, locked | 15.44 | 14.74 |
| Pre-sized, moving | 16.36 | 16.26 |

The locked insert delivered **91%** of F’s average on the 1.25 mm grid. Most of the spray came from getting the gap right. Letting the iris move added 1.52 mL per drop.

## 6 · The Splashback Olympics

We took four profiles from [Poseidon’s Kiss](https://github.com/noclipepe/poseidons-kiss), including its anti-splash winner, Custom #18. We revolved each outline around its center and added the same straight outlet. The original experiment used closed, two-dimensional bowls and different drops.

We ran the same 15 cases on two grids and repeated the first five on a third. The archive has 245 bowl comparisons, 60 tests of the insert, 45 exit checks and two extended exit checks.

[![Matched final between F and R1 on the middle grid](figures/finalists.webp)](https://chandlerbrown4.github.io/poseidons-wrath/#F,R1,1,0,0,111,1,0.25,0.2,1,40,0.04,1,1)

*F versus R1. [Replay this 40 mm drop](https://chandlerbrown4.github.io/poseidons-wrath/#F,R1,1,0,0,111,1,0.25,0.2,1,40,0.04,1,1) or [try Custom #18 against R3 with a smaller capsule](https://chandlerbrown4.github.io/poseidons-wrath/#Custom,R3,3,1,0,114,1,0,0,1.06,40,0.04,1,1).*

### How much hit the target?

![Mean water delivery almost doubles when we include the cleft in the target.](figures/targets.png)

| Bowl | Highest water | High splashes | Hits | Cheeks only, mean mL | With cleft, mean mL |
|---|---:|---:|---:|---:|---:|
| **F** | ≥210 mm | 15/15 | 12/15 | 9.34 | **16.26** |
| **R1** | ≥210 mm | 15/15 | **15/15** | 7.34 | 14.16 |
| **R3** | ≥210 mm | 15/15 | **15/15** | 7.26 | 13.06 |
| Classic oval | 122 mm | 4/15 | 0/15 | 0 | 0 |
| Wide basin | 108 mm | 3/15 | 0/15 | 0 | 0 |
| Deep funnel | 116 mm | 2/15 | 0/15 | 0 | 0 |
| Custom #18 | 109 mm | 3/15 | 0/15 | 0 | 0 |

*All 15 cases on the 1.25 mm grid. A high splash means at least three water markers rose above 97 mm at once. A hit means any positive volume reached the target. We stop tracking water at 210 mm.*

### Where did the water land?

![Projected underside deposition for Classic oval, F, R1 and R3 showing concentration near the inner edges](figures/impact.png)

*The original cheek map for a 40 mm drop on the 1.5 mm grid leaves the center blank by construction. The arcs reflect the solver’s symmetry and 3 mm smoothing.*

### Did the poop get through?

We gave the tail of each capsule 600 ms to clear the straight insert. One case decided the result. It measured 39.71 mm across and 181.64 mm long.

![Passage times with a 600 millisecond cutoff. Two orange dots show delayed passage for F and R3.](figures/outlet.png)

R1 cleared it in **419 ms**. We extended the other two runs to see whether the capsules had stuck. R3 cleared at 609 ms and F at 634 ms. Both missed the deadline. R1’s slowest exit across all 15 took 579 ms.

On the ten new drops alone, F averaged 13.51 mL, R1 averaged 11.72 mL and R3 averaged 11.72 mL with the cleft included. The [original paired analysis](data/paired.csv) uses cheeks only.

## 7 · Did we get ten times the splash?

**Individual drops beat 39.2 mL. The average fell short.** And the original 3.92 mL benchmark used a different target and workload. We can’t claim a tenfold improvement. All four adapted reference bowls scored zero, so dividing by their scores won’t give us a useful ratio either.

| Mean mL with cleft, same five drops | 1.50 mm | 1.25 mm | 1.00 mm |
|---|---:|---:|---:|
| F | 18.52 | 21.76 | 24.45 |
| R1 | 18.13 | 19.05 | 21.56 |
| R3 | 12.66 | 15.75 | 20.68 |
| Each adapted reference | 0 | 0 | 0 |

The numbers still depend on the grid. R1’s 40 mm drop went from 39.39 to 43.85 to 52.85 mL as we refined it. Even the shape of our imaginary butt matters. Moving the center surface 10 mm up or down changed that last result to 51.48 or 54.76 mL.

Every capsule was rigid, vertical and centered. The viewer spins a symmetric simulation into 3D. We left out trapped gas, surface tension, viscosity and the work needed to set the iris. We haven’t tested a real toilet, a curved trap, paper, repeated drops or flushing.

At one point we managed 22 dry drops in a row. I suspect that’s where most toilet designers would have called it a day.

---

### Inspect the evidence

[Interactive lab](https://chandlerbrown4.github.io/poseidons-wrath/) · [Offline viewer](Replay.html) · [Methods and rebuilding](METHODS.md) · [Raw runs](data/results.csv) · [Outlet checks](data/clearance.csv) · [Summaries](data/summary.csv) · [Contact code](solver/observer.h)

Download Replay.html and open it locally in a WebGL browser. The file includes all 84 tracks. To rebuild the original tables and check both scores without running the solver, use Python 3.12 and the following commands.

```sh
python3 -m pip install -r requirements.txt
python3 research/analyze.py
python3 research/verify.py
```

Thanks to [noclipepe](https://github.com/noclipepe/poseidons-kiss) for the question, the [published dimensions](METHODS.md#1-whose-toilet-is-this) and the investigation of toilet paper.
