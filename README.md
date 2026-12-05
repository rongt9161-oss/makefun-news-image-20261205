[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/rongt9161-oss/makefun-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/rongt9161-oss/makefun-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# The World on 5 December 2026 — in one image

Entry for the make.fun bounty **"Sum up 5 December's world news in one image"**
(competition `news-image-20261205`).

`entry.png` is a single 1024×1024 front-page style poster summarising the six
biggest verified world-news stories first reported on 5 December 2026:

1. **Labor elder quits party** — Tasmania's Peter Patmore ends 50+ years in
   Labor, calling the opposition "even worse".
2. **LIV Golf backer drew up Adelaide course case** — documents show a company
   with a major stake in LIV Golf wrote the $45m business case.
3. **Elders in shock as Treaty repeal nears** — Victoria's First Peoples
   Treaty is set to be scrapped within 100 days.
4. **Envoy bids Moscow farewell** — Japan's Akira Muto visits detained
   reporter Yuki Imai before leaving his post.
5. **Pallister completes golden treble** — 400/800/1500m crowns in Beijing;
   15:09.27, a second shy of Ledecky's world record.
6. **Perth bushfire contained** — the Bertram blaze that reached emergency
   level is under control.

Every story was verified as first reported on 5 December 2026 in the source's
own timezone (ABC News Australia, TV Asahi, AAP). Candidate stories that
turned out to be misdated were deliberately excluded.

## Running

```bash
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

`main.py` (standard library only, no network, deterministic) strictly
validates the bundled PNG — signature, chunk CRCs, 1024×1024, bit depth 8,
colour type 2/6, no interlace, IDAT size floor — then copies it atomically to
`$MAKEFUN_OUTPUT_DIR/output.png` and verifies the written bytes.
