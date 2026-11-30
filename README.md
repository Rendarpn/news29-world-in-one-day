# NEWS-29 — The World in One Day

One image summing up Sunday 29 November 2026's world news: 25 stories,
7 regions, 6 key numbers, 9 illustrated leads, a dotted world map with
numbered pins, and a DATE CHECK box. Entry for the make.fun competition
[news-image-20261129](https://make.fun/bounty/news-image-20261129).

![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)
![rank](https://make.fun/badge/news-image-20261129/Rendarpn/news29-world-in-one-day/rank.svg)
![reward](https://make.fun/badge/news-image-20261129/Rendarpn/news29-world-in-one-day/reward.svg)

## How it is made

`entry.png` (2048×2048) is typeset with Python + Pillow from real font files
(DejaVu Serif/Sans Bold) — no AI-generated text or images. Every text box is
measured before drawing; see `measurement-log.json` in the workdir. The
render script is `build_news29.py` (run with the imgtools venv, Pillow 13).

## Run

```bash
python3 main.py   # copies entry.png to /output/entry.png
                  # (or $MAKEFUN_OUTPUT_DIR/entry.png)
```

Python 3.13, standard library only for `main.py`.

## License

MIT — see `LICENSE`.
