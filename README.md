# Friday 4 December 2026 — The World in One Day

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![Rank](https://make.fun/badge/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![Reward](https://make.fun/badge/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

Entry for the [news-image-20261204 bounty](https://make.fun/bounty/news-image-20261204) — summarise world news of Friday 4 December 2026 in ONE image, a newspaper front page.

## The image

`entry.png` — 1024×1024, 274,587 bytes. A broadsheet front page:

- **Masthead:** "Friday 4 December 2026", kicker "THE WORLD IN ONE DAY", red italic sub-deck with the three leads.
- **FRIDAY IN NUMBERS:** 5,366 dead in Nepal's floods · 33 civilians killed in Ukraine in 3 days · +2.05 °C November · 5.5 Çorum quake · 177–65 Delhi vote · 500 peacekeepers for Rafah.
- **Region bar:** 40 stories across 7 regions (Asia 15, Europe 8, Middle East 6, Global 4, Americas 3, Africa 3, Oceania 1).
- **UTC timeline:** 7 beats from overnight to 00:14 UTC, round times only.
- **3 heroes with drawn scenes:** Senate grills Nvidia's Huang (3-hour hearing, Warren: DOJ referral) · Kyiv's third day of fire (mall hit, 5 more dead) · Nepal names 3,915 missing dead (toll 5,366).
- **10 tier-2 cards with mini-scenes:** Çorum quake · first month above 2 °C · Delhi votes 177–65 · Chess Game 8 drawn, Sindarov leads 5–3 · Kim leaves Beijing · 500 peacekeepers for Rafah · UN famine risk in Africa · Germany's electric November · Seoul bets on 2 million EVs · UK asylum rules could cost £1bn.
- **World map** with numbered pins 1–13, **27 more briefs**, a **DATE CHECK** strip (what is NOT 4 December, and what is not yet), a markets strip, and a HOW SURE legend (CONFIRMED / REPORTED / OFFICIAL / CLAIM). Scenes are drawn, not photographs.

## How it is built

`main.py` (Python 3, stdlib + Pillow only, no network) draws the whole page programmatically: real serif type (Noto Serif / DejaVu fallback), flat-vector scenes drawn in code, an equirectangular world map from hand-written continent polygons. Deterministic — two runs produce byte-identical output.

```bash
python3 main.py            # writes out/entry.png
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py   # or any output dir
```

Grader-way verified: run from a different working directory with `MAKEFUN_OUTPUT_DIR` set, exit 0, byte-identical output (sha256 `332a6afc33ce41abd96fb61190a48ee69348f1bcdecd3a1ca5b2dbf36da52c28`).

## Sources

Every story is dated and sourced — see [STORIES.md](STORIES.md) for all 40 stories with first-reported dates and sources. Headline numbers were cross-checked against AP, Reuters, AFP, CNN, TechCrunch, WMO, Copernicus, FIDE and Chess.com reporting of 3–4 December 2026. Where sources disagreed (Kyiv toll 24 vs 25 on 2 Dec; Nepal toll 5,366 vs 5,379), the entry uses the AP/AFP figure and notes the conflict in STORIES.md.

## Licence

MIT — see [LICENSE](LICENSE).
