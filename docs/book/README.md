# Book draft — *The Chart Says Nothing*

First draft written 2026-10-18 from the research vault. Chapters are numbered files; `MANUSCRIPT.md` is the
concatenation in reading order (rebuild with the command below after editing any chapter).

```
cd docs/book && ./build.sh      # rebuilds MANUSCRIPT.md, then build/book.pdf (6x9, tectonic) and build/book.epub
python3 make_cover.py           # build/cover_paperback.pdf (full wrap, spine from the page count) and build/cover_kindle.jpg
```

Needs `brew install pandoc tectonic poppler` and matplotlib. `metadata.yaml` holds the title page and the LaTeX layout.

Every number traces to a note in `docs/research/` (Appendix A has the map). Before any edition:
1. ~~Re-verify each table against its source note~~ — first verification pass done 2026-10-20 (six parallel checks, ~900 claims, 21 corrections applied; see the CLAUDE.md entry). A second pass before any edition.
2. ~~Decide the title~~ — *The Chart Says Nothing*, subtitle *Six hundred thousand candles, fifty myths, zero that survived a control* (chosen 2026-10-20; the user's first choice, a play on Wiley's "For Dummies" series, was dropped as a trademark risk).
3. ~~Figures~~ — 18 black-and-white figures placed 2026-10-20 (`figures/*.png`, made by `ml-training/book_figures.py` from the batteries' saved outputs and the own on-chain series; rerun it after any battery changes).
4. ~~Coin Metrics licence~~ — done 2026-10-20: chapter 23's hash rate and MVRV are our own series from public chain data (`ml-training/onchain_own_series.py`; MVRV agrees with Coin Metrics at 0.9999); chapter 22 cites Coin Metrics flows as summary statistics with attribution only.
5. The leads in Chapter 28 must stay labelled as leads in every edition.
6. ~~Fold `docs/research/weekly-direction.md` into chapters 16–17 and 28~~ — done 2026-10-20 (also Chapter 3, Mode 4).
