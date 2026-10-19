# Book draft — *Nothing on the Chart*

First draft written 2026-10-18 from the research vault. Chapters are numbered files; `MANUSCRIPT.md` is the
concatenation in reading order (rebuild with the command below after editing any chapter).

```
cd docs/book && cat 00-front-matter.md 0[1-9]-*.md 1[0-9]-*.md 2[0-8]-*.md 99-appendices.md > MANUSCRIPT.md
```

Every number traces to a note in `docs/research/` (Appendix A has the map). Before any edition:
1. Re-verify each table against its source note (a second pass, not done in the first draft).
2. Decide the title (working: *Nothing on the Chart*; alternatives: *What Would a Random Price Do?*,
   *Six Hundred Thousand Candles*).
3. Figures: every table that is a time series or a grid wants a chart; the scripts in `ml-training/`
   produce the data.
4. Coin Metrics community data is non-commercial — relicense or re-source the MVRV / hash-rate table.
5. The leads in Chapter 28 must stay labelled as leads in every edition.
