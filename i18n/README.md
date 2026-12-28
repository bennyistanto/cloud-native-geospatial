# Translation files

The Bahasa Indonesia edition as plain text, for review. One file per translated chapter:

- `id/chNN.yml`: the translation. **Edit this one.**
- `en/chNN.yml`: the English it translates, generated, never edited. Entry `n` here is entry `n` there, so the two
  files can be read side by side.

A block is a text cell of the notebook (`n` is its place in the notebook; `n` = 0 is the front matter). Under `code`
stand the English comments, docstrings and `#| fig-alt:` lines, each followed by the Indonesian line that replaces it.

## Reviewing

1. Open `en/chNN.yml` and `id/chNN.yml` next to each other, and change the Indonesian under `id:`. Keep the
   indentation of the block.
2. Keep `ledger Lnn`, links, code in backticks, and file, function and variable names as they are.
3. Keep the bold openings **Tujuan pembelajaran.**, **Sebelum menjalankan** and **Lihat dulu sebelum lanjut.**: the site
   turns them into boxes.
4. In the `code` lines, change only the Indonesian line after the colon, and only its comment, docstring or alternative text.
5. Rebuild the chapter, then look at the site:

```
python tools/i18n.py build NN
python tools/site.py render
```

Build copies the outputs of the English notebook, after checking that both notebooks contain the same program. The
notebooks in `id/` are therefore never edited or run by hand. Labels on figures and printed text stay in English.

Terms and conventions: [glossary.md](glossary.md).

## Translating a new chapter

Write `id/chNN.yml` in the form of the existing ones, with one entry for each text block, then build it. Links to
chapters that are not translated yet need no special care: the site sends them to a page that offers the English.

## When the English changes

Each entry stores `en`, a short hash of the English block it translates. `python tools/i18n.py build NN` stops and names
the entries whose English has changed: compare them in `en/chNN.yml` (refreshed by `python tools/i18n.py en NN`),
translate again, and copy the new hash into `id/chNN.yml`. When only outputs changed, because the English notebook was
run again, build is enough; read the paragraphs that quote a number. `python tools/i18n.py check` reports whether the
files in `id/` match.
