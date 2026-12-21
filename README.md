# Poseidon’s Wrath

You’re sitting on the toilet. You hear a *plop*. A split second later, a drop of cold toilet water hits you square in the butt.

That’s **Poseidon’s kiss**.

I came across [someone who’d simulated the whole thing](https://github.com/noclipepe/poseidons-kiss) to figure out which toilet bowl would keep you driest. That got me wondering.

**How wet could you get someone using only the power of their own poop?**

[![Slow motion of the same orange capsule falling into two toilets. On the right, water shoots up into the wireframe butt.](figures/hero.webp)](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,R1,0,0,0,102,1,0.25,0.2,1,40,0.04,1,1)

*Same 200 g poop. The ordinary oval on the left kept the butt dry. The bowl on the right sent up 52.85 mL. That’s more than ten teaspoons in one particularly good simulation.*

The orange capsule is the poop. The wireframe at the top is the butt. We count the water that actually lands on it. And since this is still supposed to be a toilet, the poop has to get through.

**[Play with the toilets in 3D →](https://chandlerbrown4.github.io/poseidons-wrath/)**   ·   [Slow down this drop](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,R1,0,0,0,102,1,0.25,0.2,1,40,0.04,1,1)

## How does the water get all the way back up there?

When something falls into water, it can leave a pocket of air behind it. Water rushes in from both sides to fill the hole. When the sides meet, some of that water shoots straight up.

![Four stages of a splash. A falling object pushes water aside, leaves an air pocket, and a thin jet rises as the pocket closes.](figures/physics.webp)

You can [watch this happen to a falling disc](https://arxiv.org/abs/0809.4344). Our simulation leaves out trapped air, so we can’t tell how much of our splash came from that effect.

We found another way to send water up. **Use the poop as a plunger.**

## The trouble with a 33 mm hole

One early design squeezed water back up through the gap between the poop and the bowl. It averaged 3.92 mL on three drops. I wanted ten times that, **39.2 mL per poop**, or about eight teaspoons.

There was a small problem. The hole was 33 mm wide. The biggest poop we wanted to try was 40 mm wide.

So we made room for bigger, bent and off-center poops. We tried 22 new drops. **All 22 left the butt completely dry.**

We’d solved the other guy’s problem.

![Six cutaway designs show the transition from a fixed hole to flexible lips, timed petals and an opening sized to each poop.](figures/evolution.webp)

*The tests changed along the way. [The design history](STUDY.md#4--why-we-kept-changing-the-hole) explains what we tried each time.*

## What if the hole could open halfway through?

We drew a ring of movable petals near the bottom of the bowl. Together they form an opening called an iris, like the one in a camera.

![The bowl pulled apart to show the upper bowl, rings, green petals and lower chamber. This is a drawing of how the parts might fit together.](figures/exploded.png)

Watch the green edges below. At first they hug the orange capsule closely enough to squeeze water upward. Then a catch lets go and water pressure pushes the edges apart so the poop can get through.

[![Close-up of the opening widening as the orange capsule pushes through. Water escapes upward on both sides.](figures/iris.webp)](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,R1,0,2,0,72)

*This early replay has a curious feature. Its counter stops at 33.54 mL. The very same drop at the top of the page scored 52.85 mL.*

## Where did the other 19 mL go?

We’d built a virtual butt out of two curved cheeks. Between them we’d left five centimeters of empty space. Water could fly straight up the middle and miss the entire human being.

**We forgot the butt crack.**

[![Underside of the virtual butt. The orange line shows the original gap. Adding the green oval changes the score from 33.54 to 52.85 mL.](figures/scoring.png)](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,R1,0,3,0,216,1,0.03,0.035,1.6,109,0.04,0,1)

We added the green oval and scored all 305 cases again. Each bit of water counts once, wherever it first hits the butt. If it hits the seat first, it scores zero. The extra 19 mL had been there all along.

[Try switching the target yourself](https://chandlerbrown4.github.io/poseidons-wrath/#Classic,R1,0,3,0,216,1,0.03,0.035,1.6,109,0.04,0,1) under **Controls → Target**.

## Then we gave the computer a tiny poop

We let the computer change the shape of the bowl, the width of the gap and when the catch let go. We kept the designs that got the butt wet and let the poop through, mixed their settings and tried again.

One design got a good splash out of small poops. Another worked better on big ones. We combined them into **H16**. It had a habit of hanging on to small poops, so we made a second version, **C0**, that gave them more room sooner.

Here’s the same 33 g poop in both. Watch how far the orange capsule gets before the water reaches the butt.

[![The earlier release on the left lets the poop through faster and leaves the butt dry. The tighter opening on the right sends 3.83 mL up to the butt.](figures/small-drop.webp)](https://chandlerbrown4.github.io/poseidons-wrath/#C0,H16,12,0,0,102,1,0.25,0.2,1,40,0.04,1,1)

*C0 released after 13.5 milliseconds. H16 held on for another 27 milliseconds. [Replay them side by side.](https://chandlerbrown4.github.io/poseidons-wrath/#C0,H16,12,0,0,102,1,0.25,0.2,1,40,0.04,1,1)*

## What happened over 54 drops?

We gave both toilets the same 54 drops. We counted water for 0.216 seconds and gave the whole poop 0.6 seconds to get through. Dry drops counted as zero. Late ones stayed in the average.

![H16 averaged 16.34 mL, hit the butt 53 times and let 46 poops through on time. C0 averaged 14.28 mL, hit 40 times and let 53 through on time.](figures/results.png)

**H16 got the butt wet 53 times out of 54.** It averaged a little over three teaspoons per poop, about 42% of our eight-teaspoon goal. Eight poops missed the exit deadline.

**C0 got 53 poops through on time.** The last one took 0.6065 seconds. We missed a perfect run by six and a half milliseconds.

Would either toilet clog? We don’t know. We timed a poop passing through one opening. A real toilet still has a curved drain to negotiate, and somebody’s going to put toilet paper in there.

## Has anyone actually sat on this?

No. The only butt we’ve subjected to this is mathematical.

The 3D viewer plays recorded simulations. For the final comparison we dropped rigid capsules straight down the middle. We assumed the water behaved the same in every direction around them and told the toilet how wide each poop was in advance. We’ve yet to invent the poop detector.

Open the [3D replay](https://chandlerbrown4.github.io/poseidons-wrath/) and choose **Take a tour**. To send someone a copy that works offline, open **Results → Download the offline replay**. It includes five of the eleven bowls.

<details>
<summary><strong>Show me the numbers, the code and the failed toilets</strong></summary>

Some of the 54 drops helped us tune the designs. We saved [the final ten](g16/final-tests.json) until we’d settled on them. H16 averaged 17.02 mL on those ten and C0 averaged 15.83 mL.

The early 3.92 mL result used one size at three speeds. The later tests covered a range of sizes, so 39.2 mL is a goal we set ourselves. The simulation’s level of detail matters too. The 52.85 mL opening shot scored [39.39 mL on a coarser grid](STUDY.md#7--did-we-get-ten-times-the-splash).

- [Original study](STUDY.md) and [film](Poseidons-Wrath.mp4) · How we got from a fixed hole to a moving one.
- [Generation 15](g15/README.md) · Which designs won once we counted the crack.
- [Generation 16](g16/README.md) and [full results](g16/comparison.csv) · All 54 drops and a third design whose simulation failed.
- [Methods](METHODS.md) · How to reproduce the experiments, rebuild the viewer and check the results.

</details>

Thanks to [noclipepe](https://github.com/noclipepe/poseidons-kiss) for the original experiment and the [bowl dimensions](METHODS.md#1-whose-toilet-is-this). If you’d prefer to stay dry, start there.
