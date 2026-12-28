# Contributing

Thank you for helping. Corrections, new chapters and translations are all welcome, in English or Bahasa
Indonesia. Bahasa Indonesia: [CONTRIBUTING.id.md](CONTRIBUTING.id.md).

For a small fix (a typo, a broken link), edit the file on GitHub and open a pull request. For anything
larger, open an issue first so the work is not done twice.

## Set up

```bash
git clone https://github.com/osgeoid/cloud-native-geospatial.git
cd cloud-native-geospatial
conda env create -f environment.yml
conda activate cloud-native-geospatial
python tools/site.py preview
```

You also need [Quarto](https://quarto.org/docs/get-started/) 1.11 or later on your PATH. `preview` opens
the site in your browser and reloads it as you save.

## Write or change a chapter

- Start a new chapter with `python tools/new_chapter.py NN name "Title"` (`--lang id` for Indonesian,
  `--qmd` for a page without code). It is added to `tutorial.yml`; edit its `summary` there.
- Follow the shape and house style of an existing chapter, such as Chapter 6: front matter with `glance`,
  learning objectives, numbered sections, "Look before moving on" after outputs, a checkpoint at the
  end, troubleshooting, what comes next.
- **Use plain titles.** The titles of the tutorial, chapters, sections, maps and charts name the subject or the
  method: "Landform classification", not "Shapes of the land". No poetic titles, metaphors or wordplay. File names
  follow the title.
- **Measure it or cite it.** Every number and fact comes from a cell output in the same chapter or
  from a row of `ledger.md`, cited in the text as "ledger L1". Add the row first, then the sentence.
- Give every figure alternative text: a `#| fig-alt: "..."` line at the top of the cell that draws it.
- Illustrations are drawn by `python figures/illustrations.py`, in English and Indonesian. Each is one function in `figures/drawings/`; a chapter shows
  it with `![caption](../assets/illustrations/<name>.en.svg){fig-alt="..."}`.
- Before you commit a notebook, restart the kernel and run all cells, so the saved outputs are complete
  and in order. Keep data out of the repository, apart from small files in `sample-data/`.

## Translate a chapter

The Indonesian chapters are built from plain text files in `i18n/id/`, next to their English in `i18n/en/`.
[`i18n/README.md`](i18n/README.md) explains the files, and [`i18n/glossary.md`](i18n/glossary.md) lists the agreed terms.

1. `python tools/translations.py` lists every chapter and the state of its translation: current, stale, unstamped or missing.
2. Change the Indonesian text in `i18n/id/chNN.yml`, or write that file for a chapter that has none. Do not edit the
   notebooks in `id/`.
3. `python tools/i18n.py build NN` writes the notebook `id/NN-name.ipynb` and records which version of the English it
   translates. It stops and names the text blocks whose English has changed since.

## Before opening a pull request

```bash
python tools/site.py render
```

This prepares the generated pages, checks notebook sizes, renders the site and checks it. It should end
with `check_site: ok`. The same checks run on GitHub for every pull request.

## Files you should not edit

`tools/prepare.py` writes these before every render, and they are not committed: `_nav.yml`,
`_translation-status.json`, `en/_chapters.md`, `id/_chapters.md`, `en/untranslated/`,
`id/untranslated/`, `en/sources.qmd`, `id/sources.qmd`. Edit `tutorial.yml` and `ledger.md` instead.
