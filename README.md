# Poseidon’s Wrath

[**▶ Play the 3D experiment**](https://chandlerbrown4.github.io/poseidons-wrath/) · [Watch the film](Poseidons-Wrath.mp4) · [Methods](METHODS.md) · [Raw results](data/results.csv)

[Poseidon’s Kiss](https://github.com/noclipepe/poseidons-kiss) used computational fluid dynamics to design a toilet that keeps you dry.

Naturally, I wanted to know how bad we could make it.

[![Synchronized 3D cutaways. A conventional oval produces a low splash. A narrow iris sends a crown of water into the seated target.](figures/hero.webp)](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,R1,0,0,0,102)

*The same 200 g capsule enters both bowls at 1.74 m/s. Each counter measures water reaching the underside of the wireframe target. The right bowl delivers 33.54 mL. Click the animation to take control.*

## 1 · The question

How much water can a toilet send back to its user, using only the energy of the incoming poop?

There was one condition. The poop still had to get through.

This condition would go on to cause most of the problems.

## 2 · The physics of getting your ass wet

Drop something into water and it pushes liquid out of the way. Sometimes the descending object leaves an air cavity behind it. As the surrounding water rushes back, the cavity can pinch shut and concentrate the flow into a thin, fast **Worthington jet**. [Researchers have filmed this happening after a disc hits water.](https://arxiv.org/abs/0809.4344)

![Illustrated stages of water entry, from displacement through cavity closure to a rising jet](figures/physics.webp)

*An illustration of a possible water-entry mechanism. Our solver does not resolve trapped air. We cannot attribute the record splash to cavity collapse.*

Our most effective designs found another route. Imagine pushing a plunger down a cylinder with a little space around its edge. Water can escape back up through that ring. Engineers call the resulting flow **annular**. The rest of us call it a reason to stand up.

For a given opening, a wider body displaces more water per millimeter of travel and leaves a smaller escape area. Make the opening too tight and the water slows the body down. Eventually the body files a permanent change of address.

## 3 · Teaching a computer to design the worst toilet

The computer got a virtual toilet, a collection of capsules and a score. It could change the chamber, the throat, the spring and the point at which the opening released.

We needed a better score than height. A spectacular jet can go straight through the gap between two cheeks. We put two curved targets above the seat, tracked each parcel of water and counted its volume once, on first unblocked contact. The lowest point of the target was 160 mm above the water. The clock stopped at 216 milliseconds.

Then we let the designs compete.

![Search history showing six seeds, six mutations and a narrow variant, four failed designs and nine surviving scores](figures/search.png)

In the final search we took the three leading starting designs on the coarse grid, mixed their parameters and added random changes. Six offspring joined the original six and one narrower variant. We tested each on five sizes. A missed exit meant disqualification. A dry drop cost up to five additional points. We used the worst result for each size across grids so a lucky splash on one grid could only get a design so far.

**R2 looked brilliant.** Then the 25.4 mm capsule failed to leave on time on the finest grid. R2 was escorted from the competition.

F won the [search](history/ranking.json). We kept R1 for its enormous individual splash and R3 for its consistency. These three would face ten new cases. [Inspect all 180 search runs and additional probes.](history/search.csv)

## 4 · Fourteen generations of questionable engineering

The early experiments established a target. A fixed throat called G3-00 averaged 3.92 mL with one capsule at three speeds. We multiplied that by ten and wrote **39.2 mL** on the imaginary whiteboard.

There was a small problem with G3-00. The opening was 33 mm across. One of our test poops was 40 mm across.

![Six archived designs from fixed throat to adaptive iris with the measurements and workload for each](figures/evolution.webp)

| Design | What we changed | What happened |
|---|---|---|
| G3-00 | Narrowed the passage | 3.92 mL on the original workload. Only 8 of 512 later geometry checks cleared our margin. |
| W30 | Made room for bent, off-center bodies | **0 mL in all 22 held-out drops.** We had accidentally solved the original problem. |
| C2 | Let pressure move a flexible lip | 2.48 mL. The lip moved less than 0.2 mm. |
| P2 | Added a timed release and a bypass | 1.37 mL. Sealing the bypass raised it to 2.30 mL. So much for the bypass. |
| Z65 | Held the petals closed longer | 6.58 mL on five sizes. The smallest three stayed dry. |
| F | Sized the opening to the incoming body | 13.26 mL on those same five sizes. Only the smallest stayed dry. |

*Design history, in order. G3-00, C2 and P2 used the original three speeds. W30 had its own clearance study. Z65 and F share the five-size, 1 mm test. The numbers across different workloads are not a progress curve.*

## 5 · The breakthrough was a hole that knew its audience

Instead of asking one opening to fit every capsule, we gave the iris a head start. It begins each run sized to the incoming diameter. In F, the gap on each side starts between 3.80 and 4.35 mm.

![Exploded R1 cutaway identifying the upper bowl, retaining rings, segmented iris and lower chamber](figures/exploded.png)

*R1 assembly concept. The wall profile comes from the model. We drew the supports and seams to explain the idea. The model assumes perfect pre-sizing. It does not build, power or reset a gauge.*

A stiff catch initially holds the opening nearly still. Water rushes up around the capsule. When the tip reaches a set depth or the lip has moved 0.48 mm, the catch releases. The remaining spring lets the passage widen under pressure.

[![R1 section replay showing the moving throat, measured bore, tip depth and accumulated target volume](figures/iris.webp)](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,R1,0,2,0,72)

*R1, 1 mm grid. The front section follows recorded lip travel. Blue points are sampled water markers. [Zoom into the iris at 72 ms.](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,R1,0,2,0,72)*

### Was the moving part worth it?

We took F apart in the simulator. The engineering department would like you to skip this table.

| Same 15 drops | 1.50 mm grid | 1.25 mm grid |
|---|---:|---:|
| Remove the insert | 0.00 mL | 0.00 mL |
| Size the gap for each drop, then lock it | 7.63 mL | 7.92 mL |
| Size the gap and let it move | 8.41 mL | 9.34 mL |

The locked version retained **85% of F’s average delivery** at 1.25 mm. Most of the effect appears to come from the narrow, correctly sized gap. Motion added 1.42 mL on that grid. The coarser grid’s paired interval for the extra benefit included zero. Both versions knew the capsule diameter in advance.

## 6 · The Splashback Olympics

We brought back four wall profiles from [noclipepe’s original study](https://github.com/noclipepe/poseidons-kiss), including its anti-splash winner, Custom #18. We revolved their outlines and connected each former floor to a common outlet. The original experiment used closed, two-dimensional bowls and different drops. We’re testing the adapted shapes under our rules.

Every entrant got the same five design cases and ten new cases. We ran all 15 on two grids and the first five on a third. **352 runs** include 245 head-to-head tests, 60 mechanism controls, 45 passage checks and two overtime decisions. There are only 15 distinct drops.

[![Matched final between F and R1 on the middle grid](figures/finalists.webp)](https://chandlerbrown4.github.io/poseidons-wrath/#F,R1,1,0,0,111)

*F versus R1. [Replay this 40 mm drop](https://chandlerbrown4.github.io/poseidons-wrath/#F,R1,1,0,0,111) or [try Custom #18 against R3 with a smaller capsule](https://chandlerbrown4.github.io/poseidons-wrath/#Custom,R3,3,1,0,114).*

![Leaderboard showing F leading in mean volume, with R1 and R3 hitting every case](figures/board.png)

### Height gets you nominated. Contact gets you points.

| Entrant | Highest water | High splash | Target hit | Median mL | Mean mL |
|---|---:|---:|---:|---:|---:|
| **F** | ≥210 mm | 15/15 | 12/15 | 5.74 | **9.34** |
| **R1** | ≥210 mm | 15/15 | **15/15** | 4.35 | 7.34 |
| **R3** | ≥210 mm | 15/15 | **15/15** | **6.53** | 7.26 |
| Classic oval | 122 mm | 4/15 | 0/15 | 0 | 0 |
| Wide basin | 108 mm | 3/15 | 0/15 | 0 | 0 |
| Deep funnel | 116 mm | 2/15 | 0/15 | 0 | 0 |
| Custom #18 | 109 mm | 3/15 | 0/15 | 0 | 0 |

*1.25 mm, the finest grid with all 15 cases. A high splash requires three simultaneous markers above 97 mm. A target hit requires positive water volume. Water leaves the calculation at 210 mm. The true apex above that height is unknown.*

### A map of the damage

![Projected underside deposition for Classic oval, F, R1 and R3 showing concentration near the inner edges](figures/impact.png)

*One 40 mm entry on the 1.5 mm grid. The colors show volume per projected area. The smooth arcs reflect the symmetric solver and 3 mm smoothing. Real droplets have considerably more freedom.*

### The finish line was below the water

We kept the passage clock running after the splash counter stopped. A capsule had 600 ms to get its entire tail through the straight insert. One capsule, 39.71 mm wide and 181.64 mm long, decided the competition.

![Passage times with a 600 millisecond cutoff. Two orange dots show delayed passage for F and R3.](figures/outlet.png)

R1 cleared that capsule in **419 ms**. F and R3 were still occupied when the whistle blew. We ran both again with extra time. R3 passed at 609 ms. F passed at 634 ms. Both keep their original disqualifications under the deadline.

**F won on average water delivery. R1 is the one we would build for a bench test.** It alone hit the target and cleared the insert on time in all 15 cases at 1.25 mm. Its slowest exit took 579 ms. We have not tested a curved trap, toilet paper, repeated visits or flushing.

<details>
<summary><strong>Did the result survive the ten new drops?</strong></summary>

F averaged 8.01 mL, R1 averaged 6.45 mL and R3 averaged 6.63 mL. F beat Classic oval eight times and tied twice. A two-sided exact sign test gives p = 0.0078. Resampling the ten paired differences gives a descriptive 95% interval of +2.91 to +13.76 mL. F’s advantage over R1 has an interval of −0.30 to +3.38 mL.

The sample is small, engineered and stratified. These intervals describe sensitivity to the cases chosen. They cannot quantify how far the simulation is from a real bathroom. [Paired results](data/paired.csv)

</details>

## 7 · Did we get ten times the splash?

[**Watch R1 deliver 33.54 mL.**](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,R1,0,0,0,216) That was one 40 mm drop on the 1 mm grid, 85.6% of our goal. The same entry delivered 20.73 mL at 1.25 mm. A mesh that changes an answer by nearly 13 mL deserves a seat on the review committee.

| Same five design cases | 1.50 mm | 1.25 mm | 1.00 mm |
|---|---:|---:|---:|
| F | 9.97 | 12.00 | 13.26 |
| R1 | 9.84 | 9.13 | 13.20 |
| R3 | 5.97 | 8.51 | 11.18 |
| Each adapted reference | 0 | 0 | 0 |

*Mean mL by grid spacing. The results have not converged.*

**No average reached 39.2 mL.** Across all 15 cases, the best average reached 23.8% of that goal on the middle grid. Small capsules produced much less spray, tight openings delayed passage and a high jet could still miss. These observations don’t establish a physical limit. All four adapted references delivered zero, so a gain ratio is undefined.

Every capsule entered vertically and on center. The 3D display revolves water rings from an axisymmetric calculation. Pressure moves the capsule and the iris. The solver omits trapped gas dynamics, surface tension, viscosity, deformation and the cost of pre-sizing. No physical toilet has been tested.

We set out to build the world’s worst toilet. Along the way we designed one that kept everyone dry, declared it a failure and spent another four generations fixing it.

---

### Inspect the evidence

[Interactive lab](https://chandlerbrown4.github.io/poseidons-wrath/) · [Offline viewer](Replay.html) · [Methods and rebuilding](METHODS.md) · [Raw runs](data/results.csv) · [Outlet checks](data/clearance.csv) · [Summaries](data/summary.csv) · [Contact code](solver/observer.h)

Download Replay.html and open it locally in a WebGL browser. The file includes all 35 tracks. To recalculate the tables from the archive without running the solver, use Python 3.12 and the following commands.

```sh
python3 -m pip install -r requirements.txt
python3 analyze.py
python3 verify.py
```

Thanks to [noclipepe](https://github.com/noclipepe/poseidons-kiss) for the question, the [published dimensions](METHODS.md#1-whose-toilet-is-this) and the unusually thorough investigation of toilet paper. This independent study takes full responsibility for reversing the objective.
