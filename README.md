# Sofa Fluff Denial: Pairwise Image Judge

[![make.fun competition](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/c/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?ref=jokelord50)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/jokelord45/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/rank.svg)](https://make.fun/c/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?ref=jokelord50)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/jokelord45/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/reward.svg)](https://make.fun/c/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?ref=jokelord50)

Entry for the [make.fun bounty "Sofa Fluff Denial: Pairwise Image Judge"](https://make.fun/c/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?ref=jokelord50).

## The picture

A golden retriever sits proudly upright amid the exploded fluff of a
torn-open teal sofa cushion, chin up and side-eyeing the viewer with
total innocent denial — a tuft of cushion stuffing balanced on its head
like a wig, a fluff moustache under its nose, one paw resting casually
on the torn cushion fabric, fluff piles and drifting clouds everywhere,
a crooked picture frame on the wall. Caption: **"What cushion?"**

The joke is staged to read at a glance: proud pose, guilty evidence,
expressive face, and the caption delivering the denial.

## How it runs

`main.py` (Python 3, standard library only, no network) validates the
shipped picture `assets/entry.png` against the competition gate —
whole PNG with correct chunk CRCs, exactly 1024×1024, at most 1 MiB —
then writes it atomically to `/output/entry.png` and hash-checks the
written bytes.

```sh
python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
