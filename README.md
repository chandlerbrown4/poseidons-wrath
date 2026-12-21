# Poseidon’s Wrath

You know that little splash of toilet water that hits your butt right after the *plop*? That’s Poseidon’s kiss.

We designed a toilet to see how much worse we could make it.

**Our biggest simulated splash landed 53.96 mL on the butt.** Almost eleven teaspoons, powered entirely by one falling poop.

[![The same 200 g poop drops into two simulated toilets. The ordinary oval leaves the butt dry. The bowl on the right sends a column of water up to the seat.](figures/hero.webp)](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,R1,0,0,0,102,1,0.25,0.2,1,40,0.04,1,1)

*Same 200 g poop, same speed. In this replay the classic oval delivered **0 mL**. Our R1 bowl delivered **52.85 mL**.*

**[Play the 3D simulation →](https://chandlerbrown4.github.io/poseidons-wrath/)** · [Replay these two bowls](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,R1,0,0,0,102,1,0.25,0.2,1,40,0.04,1,1)

## How often would you get wet?

**53 times in 54 poops** with our splashiest finalist, H16. It averaged **16.34 mL per poop**, a little over three teaspoons. That includes the one time it missed.

We gave two designs the same 54 drops. We counted water that hit the butt in the first 0.216 seconds, then checked whether the whole poop made it through the opening within 0.6 seconds.

![H16 hit the butt 53 times and let 46 poops through on time. C0 averaged 14.28 mL, hit 40 times and let 53 through on time.](figures/results.png)

Both bowls hit the **53.96 mL** record on the same [222 g drop](g16/README.md). C0 opened sooner for small poops. Across all 54 drops, it let seven more through on time and spared 13 more butts.

[Watch the same 33 g poop in both bowls →](https://chandlerbrown4.github.io/poseidons-wrath/#C0,H16,12,0,0,102,1,0.25,0.2,1,40,0.04,1,1)

## How does it work?

**The poop is the plunger.** Near the bottom of the bowl, a ring of movable petals forms an opening called an iris. As the poop descends, it forces water back up through the narrow gap around it.

![An exploded view of the R1 concept shows how the green iris fits between the upper bowl and the water chamber below.](figures/exploded.png)

Watch the green edges below. A catch holds them in place long enough to send water upward. Then it releases and water pressure pushes them apart to let the orange capsule through.

[![Close-up of the 200 g R1 drop. The iris widens as the capsule passes and the water counter climbs to 52.85 mL.](figures/iris.webp)](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,R1,0,2,0,72,1,0.32,0.16,2.8,0,0.04,0,1)

## Would it clog?

We haven’t built one. H16 missed the exit deadline eight times. C0 missed it just once, by **6.5 milliseconds**. Getting through the iris still leaves a real toilet’s curved drain and a wad of toilet paper to deal with.

Our goal was **39.2 mL per poop on average**, with every poop through on time. H16 reached 42% of that volume. So far, the only butt in danger is mathematical.

<details>
<summary><strong>How we tested it · data, code and limitations</strong></summary>

The viewer plays recorded simulations. We dropped rigid capsules straight down the middle, assumed water moved the same way in every direction around them and gave the iris each capsule’s width in advance. We count each bit of water once on first contact with either cheek or the space between them. Water that hits the seat first scores zero.

The 54 drops include cases we used to tune the bowls. We saved [the last ten](g16/final-tests.json) until after we chose the designs. H16 averaged 17.02 mL on those ten and C0 averaged 15.83 mL.

The results depend on how finely we divide the water into cells. The opening replay scored 39.39 mL with 1.5 mm cells and 52.85 mL with 1 mm cells. We used 1.25 mm cells for the 54-drop comparison.

[Generation 16 results](g16/README.md) · [Download the numbers](g16/comparison.csv) · [Methods and code](METHODS.md) · [Original study](STUDY.md) · [Generation 15](g15/README.md)

</details>

Inspired by [noclipepe’s Poseidon’s Kiss](https://github.com/noclipepe/poseidons-kiss), for anyone who’d prefer to stay dry.
