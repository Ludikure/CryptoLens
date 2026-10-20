#!/bin/sh
# Builds docs/book/build/{book.pdf,book.epub} from the chapter files. Needs pandoc + tectonic (brew install pandoc tectonic).
set -e
cd "$(dirname "$0")"
# a blank line between files: a heading directly after the previous file's last line is not a heading in Markdown
: > MANUSCRIPT.md; for f in 00-front-matter.md 0[1-9]-*.md 1[0-9]-*.md 2[0-8]-*.md 99-appendices.md; do cat "$f" >> MANUSCRIPT.md; printf '\n\n' >> MANUSCRIPT.md; done
# the metadata block supplies the title page, so drop the front matter's own title/subtitle/draft lines
awk 'NR==1 && /^# /{skip=1} skip && /^---$/{skip=0; next} !skip' MANUSCRIPT.md | sed -E 's/^# Chapter [0-9]+ — /# /' > build/manuscript.md
pandoc build/manuscript.md --metadata-file=metadata.yaml --resource-path=. --top-level-division=chapter --number-sections --toc --toc-depth=1 \
  --pdf-engine=tectonic -o build/book.pdf
pandoc build/manuscript.md --metadata-file=metadata.yaml --resource-path=. --top-level-division=chapter --toc --toc-depth=1 \
  --epub-title-page=true -o build/book.epub
echo "built build/book.pdf and build/book.epub"
