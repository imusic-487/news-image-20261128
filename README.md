# 28 November 2026 — The World's News in One Image

[![Rank](https://make.fun/badge/news-image-20261128/imusic-487/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![Reward](https://make.fun/badge/news-image-20261128/imusic-487/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)
[![Bounty](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)

Entry for the make.fun bounty [Sum up 28 November's world news in one image](https://make.fun/bounty/news-image-20261128) ($100, free entry).

## The image

One 1024×1024 PNG summing up Saturday 28 November 2026:

- **16 top stories** — Kunar school blast, the record drone night over Ukraine, Taiwan's local elections, Labor's loss in Victoria, the US disabling a ship at the Iran blockade, the Myanmar wedding strike, Netanyahu's unity offer, the MSF deaths in Gaza, the Houthi missile at Riyadh, Spain's eve-of-vote, the Falklands tribunal ruling, the Mackenzie verdicts in Kenya, the Wall Street rebound, Germany's record budget, the Peru helicopter crash, and Canada's Quebec symbols ruling.
- **By the numbers** — 1,246 drones claimed downed, 10 killed in Kunar, $13.1bn Black Friday online sales, S&P 500 +1.6%, 123 more Mackenzie deaths, the 18–3 tribunal vote.
- **Where the news happened** — a bar chart counting all 50 stories by region (Europe 15, Americas 12, Asia-Pacific 8, Middle East 7, Africa 4, Science & Sport 4).
- **34 more stories in brief**, each with its source.

## Verification

Every story was checked against reporting from 28 November 2026 (Reuters, BBC, AP, Guardian, Al Jazeera, France 24, CNBC, CBS, PBS, NPR, SCMP, Yonhap, El País, UN News and others). Items rest on two or more independent sources, or an official confirmation, are marked **CONFIRMED**; single-source or unverified claims are marked **CLAIM** (amber dot in the briefs). A **DATE CHECK** box in the footer guards the traps: market figures are Friday 27 November closes reported on the 28th, the North Korean $6.3bn theft was 29 October (only the laundering was reported on the 28th), Spain votes Sunday 29 November, the MSF strike was Friday night and confirmed Saturday, and the 1,246-drone total is Russia's unverified claim.

## How it runs

`main.py` is Python 3.13, standard library only, no network. It draws the whole image in code — a 5×7 bitmap font, flat colour shapes, and a hand-written PNG encoder (`zlib` + `struct`) — and writes `/output/entry.png`. Two runs produce byte-identical output.

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
