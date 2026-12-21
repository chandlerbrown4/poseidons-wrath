# Poseidon’s Wrath

[Poseidon’s Kiss](https://github.com/noclipepe/poseidons-kiss) used fluid dynamics to design a toilet that keeps your butt dry. I wanted to see how wet I could get it.

I had one rule. **The poop still had to get through.**

[**Play the 3D simulation**](https://chandlerbrown4.github.io/poseidons-wrath/) · [See the results](#what-happened-over-54-drops) · [Read the experiment log](g16/README.md)

[![The same drop in two cutaway bowls. The oval barely splashes. A narrow opening sends water up to the butt.](figures/hero.webp)](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,R1,0,0,0,102,1,0.25,0.2,1,40,0.04,1,1)

*One 200 g poop, two simulated toilets. The classic oval sent zero water to the butt. An earlier design called R1 sent 52.85 mL, about ten teaspoons. Click the animation to replay that drop.*

## Where does the water go?

Watch the orange capsule. That’s the poop. As it drops, it pushes water out of the way. Leave a narrow gap around it and the water shoots back up through the gap. Leave it narrow for too long and you’ve invented a plug.

So we gave the bowl an opening that widens like the iris of an eye. We let a computer try different bowl shapes, gap widths and opening times. The simulated toilet gets to know the width of each poop in advance. We haven’t built a toilet that can do that.

Then we caught a mistake in the scoring. We’d drawn two cheeks and let water fly straight through the space between them. **That’s also part of your butt.** We added a curved patch between the cheeks and counted each bit of water once, wherever it landed first.

## What happened over 54 drops?

**H16 hit the butt 53 times.** It averaged 16.34 mL per poop, a little over three teaspoons, counting the miss as zero. Eight poops hadn’t made it out by our deadline.

We tried opening the gap earlier for small poops. That version, **C0**, let seven more through on time. It also left the butt completely dry 14 times.

![H16 averaged 16.34 mL, hit 53 times and let 46 through on time. C0 averaged 14.28 mL, hit 40 times and let 53 through on time. Each bowl got the same 54 drops.](figures/results.png)

We counted water for 0.216 seconds and gave the entire poop 0.6 seconds to pass through the opening. C0’s last poop took 0.6065 seconds. It missed by **6.5 milliseconds**. A late exit alone doesn’t tell us whether a real toilet would clog.

Our goal was **39.2 mL per poop**. Both designs beat that on individual drops. Neither came close on average or got every poop through on time.

## Try a smaller poop

[Open the replay](https://chandlerbrown4.github.io/poseidons-wrath/) and choose **Take a tour**. Or [watch the same small poop land in C0 and H16](https://chandlerbrown4.github.io/poseidons-wrath/#C0,H16,12,0,0,102,1,0.25,0.2,1,40,0.04,1,1). At just 19.31 mm wide, it sends 3.83 mL up to the butt in H16 and none in C0. **Results** shows what changes when you count the space between the cheeks.

The viewer plays recorded simulations. We dropped rigid capsules straight down the middle and assumed the water behaved the same in every direction around them. Real poop bends, lands sideways and rarely cooperates. Nobody has sat on this thing.

## Check the work

Some of the 54 drops helped us choose the designs. We saved [the last ten](g16/final-tests.json) until after we’d settled on them. H16 averaged 17.02 mL on those ten and C0 averaged 15.83 mL.

- [The original study](STUDY.md) shows how a series of fixed holes led to a moving opening.
- [Generation 15](g15/README.md) explains why counting the cleft changed which bowl won.
- [Generation 16](g16/README.md) compares the finalists and reports a third design whose simulation failed. [Download the numbers](g16/comparison.csv).
- [Methods and instructions](METHODS.md) cover the physics, scoring and how to run the project locally.

For an offline copy, open **Results** in the [viewer](https://chandlerbrown4.github.io/poseidons-wrath/) and choose **Download the offline replay**. It includes five designs in one HTML file. The full site has eleven.
