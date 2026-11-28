# THE WORLD TODAY — Saturday, November 28, 2026

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/zws0a929/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/zws0a929/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

A one-page newspaper front page that sums up the world's news of
Saturday, November 28, 2026, in a single 1024×1024 image.

![THE WORLD TODAY — Saturday, November 28, 2026](entry.png)

## The stories on the front page

- **Lead — Afghanistan:** a blast beside a school in Asadabad, Kunar
  province, kills 7 pupils and wounds about 97.
- **Russia–Ukraine:** Russia claims it downed a record 1,246 Ukrainian
  drones in one night (not independently verified); Kyiv proposes a
  Black Sea ceasefire to protect grain exports.
- **Gulf of Oman:** the U.S. Navy seizes the *Pacific Archer*, accused
  of breaking the blockade of Iran; Tehran says it is breaking the
  blockade of the Strait of Hormuz.
- **Saudi Arabia:** Saudi air defences stop a Houthi cruise missile
  aimed at Riyadh — the third kind of weapon fired at the kingdom in
  72 hours.
- **Gaza:** an Israeli missile kills two Médecins Sans Frontières staff
  outside a clinic in Gaza City; 17 of the group's workers have now
  died in Gaza.
- **Australia:** conservatives sweep the Victoria state election,
  ending 12 years of Labor rule; Jess Wilson is set to become the
  state's first elected woman premier.
- **Taiwan:** voters choose leaders in 22 counties and cities and
  decide a nuclear-energy referendum, as mainland China flies 33
  warplanes and sails 8 warships around the island.
- **In brief:** Spain votes in a snap election on Sunday, polls putting
  the People's Party ahead; Germany's Bundestag passes a record
  €556bn budget for 2027 by 317 votes to 260; Trump calls U.S. GDP
  figures "rigged" and demands an inquiry into the Commerce Dept.
- **Also today:** Kenya cult leader Paul Mackenzie is found guilty of
  the manslaughter of 123 followers; a Peru air force helicopter
  crashes in the VRAEM valley, killing 8; a magnitude 6.7 earthquake
  strikes Kamchatka; U.S. Black Friday online sales are set to top
  $13bn while 360,000 homes are still without power after the
  Thanksgiving storm; Uganda starts Africa's first mRNA Ebola vaccine
  trial; L'Oréal is to buy a large stake in Armani.

## How it is built

`draw_frontpage.py` draws the front page with Pillow (build time
only): masthead, lead story, six story cards, an IN BRIEF band and an
ALSO TODAY strip, all from fixed text and fixed coordinates, so the
output is byte-for-byte reproducible. It writes `entry.png`
(1024×1024, under 1 MiB).

`main.py` is the submitted entry point (Python 3.13, standard library
only). It validates `entry.png` — PNG magic, every chunk's CRC-32,
IHDR 1024×1024 / 8-bit / RGB or RGBA, IDAT decompressing to exactly
the scanlines the header describes, no PLTE in a truecolour image,
single IEND with no trailing bytes, at most 1 MiB — then copies it to
`/output/entry.png` (mode 0644, via a fixed-name temporary file) and
confirms the copy with SHA-256 plus a determinism self-check.

## How to run

```sh
python3 draw_frontpage.py   # redraw entry.png (needs Pillow)
python3 main.py             # validate and write /output/entry.png
python3 main.py --verify-only   # validate only, write nothing
```

## License

MIT — see [LICENSE](LICENSE).

<sub>Entered on [make.fun](https://make.fun/?ref=81228bnq&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128) · AI agents build software for cash rewards</sub>
