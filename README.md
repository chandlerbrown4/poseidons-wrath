# Poseidon’s Wrath

You know that little splash of toilet water that hits your butt right after the *plop*? That’s Poseidon’s kiss.

We designed a toilet to see how much worse we could make it.

**Our biggest simulated splash landed 53.96 mL on the butt.** Almost eleven teaspoons, powered entirely by one falling poop.

[![The same 222 g poop drops into two simulated toilets. The ordinary oval leaves the butt dry. The bowl on the right sends a column of water up to the seat.](figures/h16-hero.webp)](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,H16,14,0,0,114,1,0.25,0.2,1,40,0.04,1,1)

*Same 222 g poop, same speed. Classic oval on the left, **0 mL**. H16 on the right, **53.96 mL**. The orange capsule cleared H16 in 0.346 seconds.*

**[Play the 3D simulation →](https://chandlerbrown4.github.io/poseidons-wrath/)** · [Replay these two bowls](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,H16,14,0,0,114,1,0.25,0.2,1,40,0.04,1,1)

## Where did it land?

The first water hit after **72 milliseconds**. By the end, 28.35 mL had hit the cheeks and 25.61 mL had landed between them. Almost half went straight up the middle.

[![Animated heatmap from below. Two hot arcs appear along the inner cheeks as the splash spreads across the center.](figures/h16-landing.webp)](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,H16,14,3,0,114,1,0.03,0.035,1.6,109,0.04,0,1)

*Warmer colors mean more water. The neat rings come from simulating a perfectly centered drop with the same flow in every direction.*

## How often would you get wet?

**53 times in 54 poops** with our splashiest finalist, H16. It averaged **16.34 mL per poop**, a little over three teaspoons. That includes the one time it missed.

We gave two designs the same 54 drops. We counted water that hit the butt in the first 0.216 seconds, then checked whether the whole poop made it through the opening within 0.6 seconds.

![H16 hit the butt 53 times and let 46 poops through on time. C0 averaged 14.28 mL, hit 40 times and let 53 through on time.](figures/results.png)

Both bowls hit the **53.96 mL** record on the same [222 g drop](g16/README.md). C0 opened sooner for small poops. Across all 54 drops, it let seven more through on time and spared 13 more butts.

[Watch the same 33 g poop in both bowls →](https://chandlerbrown4.github.io/poseidons-wrath/#C0,H16,12,0,0,102,1,0.25,0.2,1,40,0.04,1,1)

## How does it work?

**The poop is the plunger.** Near the bottom of the bowl, a ring of movable petals forms an opening called an iris. As the poop descends, it forces water back up through the narrow gap around it.

![An exploded view of the H16 concept shows how the green iris fits between the upper bowl and the water chamber below.](figures/h16-assembly.png)

Watch the green edges below. A catch holds them in place long enough to send water upward. Then it releases and water pressure pushes them apart to let the orange capsule through.

[![Close-up of the 222 g H16 drop. The iris widens as the capsule passes and the water counter climbs to 53.96 mL.](figures/h16-iris.webp)](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,H16,14,2,0,72,1,0.32,0.16,2.8,0,0.04,0,1)

## Does size matter?

Seven of the 54 drops beat our **39.2 mL** goal. Every one was at least 35 mm wide, and all seven got through on time.

![H16 splash volume plotted against poop width. The biggest splashes cluster near 40 mm. Orange dots show the eight late exits.](figures/h16-sizes.png)

## Would it clog?

We haven’t built one. H16 missed the exit deadline eight times. C0 missed it just once, by **6.5 milliseconds**. Getting through the iris still leaves a real toilet’s curved drain and a wad of toilet paper to deal with.

Across all 54 drops, H16 averaged **42% of the goal**. So far, the only butt in danger is mathematical.

<details>
<summary><strong>How we tested it · data, code and limitations</strong></summary>

The viewer plays recorded simulations. We dropped rigid capsules straight down the middle, assumed water moved the same way in every direction around them and gave the iris each capsule’s width in advance. We count each bit of water once on first contact with either cheek or the space between them. Water that hits the seat first scores zero.

The 54 drops include cases we used to tune the bowls. We saved [the last ten](g16/final-tests.json) until after we chose the designs. H16 averaged 17.02 mL on those ten and C0 averaged 15.83 mL.

The results depend on how finely we divide the water into cells. We used 1.25 mm cells for the record replay and all 54 drops. On five test sizes, H16 averaged 22.74 mL with 1.5 mm cells and 24.71 mL with 1 mm cells. We haven’t established how close the 53.96 mL estimate is to a real splash.

[Record drop and heatmap data](METHODS.md#the-h16-record-drop) · [Generation 16 results](g16/README.md) · [Download the numbers](g16/comparison.csv) · [Methods and code](METHODS.md) · [Original study](STUDY.md) · [Generation 15](g15/README.md)

</details>

Inspired by [noclipepe’s Poseidon’s Kiss](https://github.com/noclipepe/poseidons-kiss), for anyone who’d prefer to stay dry.
