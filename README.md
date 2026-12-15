# What Does a Pit Stop Really Cost? 2024 F1 Lap-Time Analysis

Analysis of every lap from the 2024 Formula 1 season (26,000+ lap times, 800+ pit stops) to answer two strategy questions:

1. **How much time does a pit stop cost at each track?**
2. **Within a stint, does the car get faster (fuel burning off) or slower (tire wear)?**

Data: Jolpica F1 API (successor to Ergast). Python, pandas, NumPy, matplotlib.

## Method

**Cleaning**
- Removed neutralized laps (safety car, VSC, red flag): any lap where the field's median lap time was more than 7% above that race's typical lap.
- Removed lap 1, in-laps, out-laps, and individual laps more than 7% off the race pace (traffic, incidents).
- Excluded Canada, Britain and São Paulo: wet or mixed-weather races where a drying track and weather tire changes swamp both metrics.

**Pit stop cost** = (in-lap + out-lap) minus 2 x the driver's median clean lap from the 5 laps before to the 6 laps after the stop. Only green-flag stops, and only tracks with at least 10 valid stops.

**Stint trend** = slope of a straight-line fit of lap time vs lap number over each stint's clean laps (stints of 10+ clean laps). This is the net effect: fuel burn makes the car faster each lap, tire wear makes it slower.

## Findings

- **Pit stop cost ranges from about 18.5 s (Spa) to about 29.5 s (Singapore).** That 11-second spread is why a one-stop strategy is far more attractive at some tracks than others. Long, slow pit lanes (Singapore, Imola, Monza) push the cost up.
- **At high-wear tracks the car gets slower through a stint despite burning fuel.** China (+58 ms/lap), Austria, Japan and Bahrain (+38 to +46 ms/lap) show tire wear beating fuel burn.
- **At low-wear tracks the car gets faster through a stint.** At Qatar, Jeddah and Monaco (-53 to -98 ms/lap) fuel burn wins, so drivers can run long stints.
- **Season-wide median: +8 ms/lap**, meaning tire wear slightly outweighs fuel burn in a typical stint.

![Pit loss](pit_loss.png)
![Stint trend](stint_trend.png)
![Example](example_ver_bahrain.png)

## Limitations

- No tire compound data in this source, so fuel and tire effects can't be separated, only their net. (Next step: add compound data to fit fuel and wear separately.)
- The 7% thresholds are judgment calls; results move somewhat if they change.
- Track evolution (rubber going down) also makes cars faster through a race and is mixed into the stint trend.

## Report

Full write-up with charts: [REPORT.pdf](REPORT.pdf)

## Run it

```
pip install requests pandas numpy matplotlib
python fetch.py      # downloads 2024 laps and pit stops
python analyze.py    # outputs CSVs and charts
```
