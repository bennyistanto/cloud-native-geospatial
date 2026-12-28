"""Translation files for review: the Bahasa Indonesia text of every chapter as plain YAML, next to its English.

Usage (repo root):
  python tools/i18n.py build [N ...]    write id/ chapters from i18n/id/chNN.yml and the English chapter
  python tools/i18n.py check [N ...]    build in memory and report any difference from the id/ files on disk
  python tools/i18n.py en [N ...]       only refresh i18n/en/chNN.yml
No N means every chapter that has a file in i18n/id/.

Files
  i18n/id/chNN.yml   the translation, edited by reviewers: one entry per text block, plus the translated code lines.
                     Each entry stores `en`, the first 12 hex digits of the sha1 of the English block it
                     translates; when that English changes, build stops and names the entry to retranslate.
  i18n/en/chNN.yml   generated, never edited: the English of every entry in the same order and numbering, so the
                     two files can be read side by side or diffed.

A block is a markdown or raw cell of a notebook (n = the cell's index in the notebook), or, for a .qmd chapter,
the front matter (n = 0) and each section that starts with a heading. The front matter is stored without its
`translated-from:` line: build stamps the fingerprint of the English chapter it was built from.

Code is never translated as a whole. Build copies the English code and replaces the lines listed under `code`
(English line -> Indonesian line, matched as whole lines): comments, docstrings and `#| fig-alt:` lines. The labels
on the figures and the printed text stay in English.

Because only comments and docstrings change, both notebooks are the same program. Build checks that for every cell,
stops when it is not so, and then copies the outputs of the English notebook. The numbers in both languages therefore
come from the same run, and the Indonesian notebook does not have to be run again.
"""
import argparse
import ast
import copy
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, fingerprint, write_notebook  # noqa: E402

import yaml  # noqa: E402

I18N = ROOT / "i18n"


def sha(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:12]


def chapter_files() -> dict[int, tuple[Path, Path]]:
    """Chapter number -> (English file, Indonesian file), from the order of tutorial.yml."""
    tut = yaml.safe_load((ROOT / "tutorial.yml").read_text(encoding="utf-8"))
    out = {}
    for n, ch in enumerate(tut["chapters"], start=1):
        n = int(ch["slug"][:2]) if ch["slug"][:2].isdigit() else n
        en = next((p for p in (ROOT / "en" / f"{ch['slug']}{e}" for e in (".ipynb", ".qmd")) if p.exists()), None)
        if en is None:
            sys.exit(f"tutorial.yml: no English file for {ch['slug']}")
        out[n] = (en, ROOT / "id" / en.name)
    return out


# ---- blocks ---------------------------------------------------------------------------------------------------

def src(cell: dict) -> str:
    s = cell["source"]
    return "".join(s) if isinstance(s, list) else s


def drop_stamp(text: str) -> str:
    return re.sub(r"^translated-from:.*\n", "", text, count=1, flags=re.M)


def qmd_blocks(text: str) -> list[str]:
    """Front matter, then one block per section (a heading line outside code fences starts a block)."""
    m = re.match(r"^---\n.*?\n---\n\n*", text, re.S)
    blocks, rest = [m.group(0)], text[m.end():]
    cur, fence = [], False
    for line in rest.split("\n"):
        if line.lstrip().startswith("```"):
            fence = not fence
        if not fence and re.match(r"^#{1,6} ", line) and any(l.strip() for l in cur):
            blocks.append("\n".join(cur) + "\n")
            cur = []
        cur.append(line)
    blocks.append("\n".join(cur))
    return blocks


def blocks_of(path: Path) -> list[tuple[int, str]]:
    """(n, text) of every translatable block."""
    if path.suffix == ".qmd":
        return list(enumerate(qmd_blocks(path.read_text(encoding="utf-8"))))
    cells = json.loads(path.read_text(encoding="utf-8"))["cells"]
    return [(k, src(c)) for k, c in enumerate(cells) if c["cell_type"] in ("markdown", "raw")]


# ---- YAML writing (literal blocks, so reviewers see the text as it is) ------------------------------------------

def literal(text: str, indent: str = "      ") -> list[str]:
    """A YAML literal block. `|` keeps one final newline, `|-` none, `|+` several; leading blank lines need an
    explicit indentation indicator."""
    body = text.rstrip("\n")
    trailing = len(text) - len(body)
    assert body and not body[0].isspace(), f"a block starts with whitespace: {body[:40]!r}"
    chomp = "-" if trailing == 0 else ("" if trailing == 1 else "+")
    lines = ["|" + chomp] + [(indent + l) if l else "" for l in body.split("\n")]
    return lines + [""] * max(0, trailing - 1)


def entry(n: int, h: str, key: str, text: str) -> list[str]:
    head = literal(text)
    return [f"  - n: {n}", f'    en: "{h}"', f"    {key}: {head[0]}"] + head[1:]


def write_en(n: int, en: Path, code: list[str]) -> Path:
    lines = [f"# Chapter {n}, English source text, generated by tools/i18n.py from {en.relative_to(ROOT).as_posix()}.",
             f"# Do not edit. Entry n matches entry n of i18n/id/ch{n:02d}.yml; code lines are listed in its order.",
             f"chapter: {n}"]
    lines += (["code:"] + [f"  - {json.dumps(c, ensure_ascii=False)}" for c in code]) if code else ["code: []"]
    lines.append("cells:")
    for k, text in blocks_of(en):
        text = drop_stamp(text)
        lines += entry(k, sha(text), "text", text)
    out = I18N / "en" / f"ch{n:02d}.yml"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


# ---- build: YAML + English chapter -> id/ chapter -----------------------------------------------------------------

def load_id(n: int) -> dict:
    p = I18N / "id" / f"ch{n:02d}.yml"
    if not p.exists():
        sys.exit(f"{p.relative_to(ROOT).as_posix()} does not exist: write it first")
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def stamp(front: str, fp: str) -> str:
    m = re.match(r"^(\s*---\n)(.*?)(\n---\s*)$", front, re.S)
    assert m, "the first block must be the front matter"
    return m.group(1) + m.group(2).rstrip("\n") + f"\ntranslated-from: {fp}" + m.group(3)


def translate_code(s: str, code: dict[str, str], used: set) -> str:
    if s in code:                                                  # a whole cell
        used.add(s)
        return code[s]
    out = []
    for line in s.split("\n"):
        if line in code:
            used.add(line)
            line = code[line]
        out.append(line)
    return "\n".join(out)


def program(code: str) -> str:
    """The code without its comments and docstrings: equal for two cells that do the same."""
    tree = ast.parse(code)
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Module)) and body and isinstance(body[0], ast.Expr) \
                and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
            body[0].value.value = ""
    return ast.dump(tree)


def render(n: int, en: Path) -> str | dict:
    """The Indonesian chapter as text (.qmd) or a notebook dict, built from the YAML and the English file."""
    data = load_id(n)
    entries = {c["n"]: c for c in data["cells"]}
    eb = blocks_of(en)
    stale = [k for k, t in eb if k not in entries or entries[k]["en"] != sha(drop_stamp(t))]
    missing = [k for k in entries if k not in dict(eb)]
    if stale or missing:
        sys.exit(f"i18n/id/ch{n:02d}.yml: English changed in entries {stale}; entries without English block {missing}. "
                 f"Compare with i18n/en/ch{n:02d}.yml (python tools/i18n.py en {n}), retranslate, update `en`.")
    fp = fingerprint(en)
    text_of = {k: (stamp(entries[k]["id"], fp) if k == 0 else entries[k]["id"]) for k, _ in eb}
    if en.suffix == ".qmd":
        return "".join(text_of[k] for k, _ in eb)
    out = json.loads(en.read_text(encoding="utf-8"))
    code, used = data.get("code") or {}, set()
    for k, cell in enumerate(out["cells"]):
        if cell["cell_type"] in ("markdown", "raw"):
            cell["source"] = text_of[k]
        elif cell["cell_type"] == "code":
            before = src(cell)
            cell["source"] = translate_code(before, code, used)
            if program(before) != program(cell["source"]):
                sys.exit(f"i18n/id/ch{n:02d}.yml: a translated line changes what cell {k} does; "
                         "translate only comments, docstrings and fig-alt")
    unused = [a for a in code if a not in used]
    if unused:
        sys.exit(f"i18n/id/ch{n:02d}.yml: code no longer in the English notebook: {unused}")
    return out


def as_text(obj) -> str:
    if isinstance(obj, str):
        return obj
    nb = copy.deepcopy(obj)
    for cell in nb["cells"]:
        if isinstance(cell["source"], str):
            cell["source"] = cell["source"].splitlines(keepends=True)
    return json.dumps(nb, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def build(n: int, en: Path, tr: Path) -> None:
    write_en(n, en, list(load_id(n).get("code") or {}))
    obj = render(n, en)
    if isinstance(obj, str):
        tr.write_text(obj, encoding="utf-8")
    else:
        write_notebook(tr, obj)
    print(f"built {tr.relative_to(ROOT).as_posix()} from i18n/id/ch{n:02d}.yml")


def check(n: int, en: Path, tr: Path) -> bool:
    have = tr.read_text(encoding="utf-8") if tr.exists() else ""
    if en.suffix == ".ipynb" and have:
        have = as_text(json.loads(have))
    ok = as_text(render(n, en)) == have
    print(f"ch{n:02d}: {'same as' if ok else 'DIFFERENT from'} {tr.relative_to(ROOT).as_posix()}")
    return ok


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=("build", "check", "en"))
    ap.add_argument("chapters", nargs="*", type=int)
    args = ap.parse_args()
    files = chapter_files()
    ok = True
    for n in args.chapters or [n for n in sorted(files) if (I18N / "id" / f"ch{n:02d}.yml").exists()]:
        en, tr = files[n]
        if args.action == "build":
            build(n, en, tr)
        elif args.action == "en":
            print("wrote", write_en(n, en, list(load_id(n).get("code") or {})).relative_to(ROOT).as_posix())
        else:
            ok &= check(n, en, tr)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
