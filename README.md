# One harvest, one year

> **How does a plant run all year on straw cut in six weeks?** Direct trips keep it running 245 days. Barns near the villages make it 320.

Farmers clear their fields within about six weeks of harvest. A plant that runs on straw needs it all year. This project simulates a district with 60 villages and compares four plans for collecting the straw and keeping it. You can also place the storage depots yourself.

**[Open the district](https://harshpaswanpro.github.io/one-harvest-one-year/)**

![A farming district at harvest from a small plane: golden fields, a steaming plant, covered barns and a line of straw trucks.](assets/harvest.jpg)

Place six barns on the land, start the harvest and fly over a whole year: straw is collected or burnt, fields turn green, the monsoon comes, and the plant runs until the barns are empty.

![The same district in the monsoon.](assets/monsoon.jpg)

## What it found

A plant that needs 150 tonnes a day, 36 trucks and 6 depots. Average of 30 simulated years:

| Plan | Days the plant runs | Cost per tonne used |
|---|---|---|
| Straight to the plant | 245 | ₹2,090 |
| Depots, open stacks | 307 | ₹2,760 |
| Depots, covered stacks | 320 | ₹2,760 |
| Covered depots and mill waste | 364 | ₹3,200 |

- **The limit is the harvest, not the amount of straw.** The district grows more than enough. Trucks cannot collect it before the fields are cleared.
- **Depots close to the villages let the same trucks collect 31% more**, because each trip is shorter.
- **Depots are not cheaper.** Every tonne needs a second trip, so it costs about a third more. They pay off only if a stopped plant costs more than that.
- **Covers pay for themselves here**: 13 more days for about the same cost per tonne.
- **With very few trucks, depots do not help.** At 18 trucks all three straw-only plans run for about 150 days.
- **A small supply of mill waste all year** closes most of the gap, but it is the dearest plan.

![Days the plant runs, by number of trucks](assets/trucks.png)

## How it works

- `src/straw/model.py` runs the district day by day. Each village has straw for 18 days after its harvest starts. Trucks go to the nearest open villages first and lose wet days.
- Depots are placed with k-means clustering, written from scratch, so that each one sits in the middle of a group of villages.
- Stacks lose a little straw every day, and more in the monsoon if they are open.
- `web/` runs the same model in the browser, over a 3D landscape made in code with three.js (`land.js`). “Barns” there are the depots here. Tests check that it matches Python and that every tonne is accounted for.

```
pip install -e ".[dev]"
python -m straw        # writes reports/, assets/trucks.png and web/data.json
pytest -q
npm install && npm run build
```

## Limits

Everything is made up (`config.yml`): the district, the villages, the harvest dates, the losses and the prices. I had no company data, so the numbers compare plans and do not describe any real plant.

The cost leaves out what a stopped plant costs, which is often the bigger number. The model also leaves out fire risk, baling machines and moisture limits, and it assumes that all uncollected straw is burnt.

A practice project by Harsh Paswan. Not connected to any company.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
