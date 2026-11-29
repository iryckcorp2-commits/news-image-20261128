[![make.fun - news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/iryckcorp2-commits/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/iryckcorp2-commits/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

# The World Today, Saturday 28 November 2026

A newspaper front page that sums up 28 November 2026 in one image. The
lead story is the blast beside a school in Asadabad, Kunar, Afghanistan,
which killed 10 students and wounded 110. The page also covers Saudi air
defences intercepting a Houthi cruise missile aimed at Riyadh, Russia
claiming a record 1,246 Ukrainian drones shot down overnight while Kyiv
proposes a Black Sea ceasefire, Taiwan voting in local elections and a
nuclear referendum as China sends warplanes and warships around the
island, military airstrikes in Myanmar that killed dozens, and a markets
rally with US Black Friday online spend hitting a record 13.1 billion
dollars.

Everything is drawn entirely in code. There are no photos, no fonts
loaded from disk, and no network calls. The page uses a hand-built 5x7
bitmap font and a small PNG encoder written with the Python standard
library, so the output is byte-identical on every run.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This writes `out/entry.png`, a 1024x1024 PNG.
