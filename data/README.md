# Data

Raw datasets are **fetched, not committed** (see `.gitignore`). After cloning:

```bash
python data/fetch.py
```

## Sources & provenance

| File | Source | Used for | License |
|---|---|---|---|
| `raw/international_results.csv` | [martj42/international_results](https://github.com/martj42/international_results) — every men's international 1872– (~49k matches) | fitting Elo / strength ratings on a large universe | CC BY-NC-SA 4.0 |
| `raw/worldcup_matches.csv` | [jfjelstul/worldcup](https://github.com/jfjelstul/worldcup) | evaluating the PORRA strategy on WC group stages | open (see repo) |

`worldcup_matches.csv` goal totals were cross-checked against official records
(2014: 171 goals, 2018: 169, 2022: 172) — they match exactly.

## FIFA rankings (favorite proxy)

Embedded in `porra/data.py:FIFA_RANKINGS` — the pre-tournament FIFA/Coca-Cola world ranking
snapshots: **5 Jun 2014**, **7 Jun 2018**, **6 Oct 2022** (the last editions before each World
Cup). Used only as a noisy favourite proxy; bookmaker odds (signal #2) would be cleaner.

## processed/
Derived/cached artefacts (gitignored). Regenerate from raw via the experiments.
