#!/usr/bin/env python3
"""Move tafsir text that the source files under the wrong ayah.

``data/text_moves.json`` lists the moves. Text is only moved, copied or
de-duplicated, never written or reworded. ``import_qul_sqlite.py`` applies the
same moves, so a new import does not bring the errors back.

Fields of one move:

* ``slug``: the edition
* ``from`` / ``to``: the ayah that holds the text, and the ayahs it belongs to
* ``start``: the text from here to the end is selected (default: the beginning)
* ``end``: the selection stops before this text (default: the end)
* ``mode``: ``replace``, ``prepend`` or ``append`` the selection to ``to``;
  ``trim`` keeps only the selection in ``from``
* ``keep``: also leave the selection in ``from``, because it explains both

Ayahs of one surah with the same text are one group: removing text from
``from`` removes it from the whole group.

``data/text_copies.json`` lists ayahs that take their text from another edition
of the same book in this repository, because the edition itself has no correct
text for them. Copies are applied after the moves of all editions, so a copy
gets the corrected text.

``data/known_source_errors.json`` lists ayahs that stay empty. They are emptied
after the moves, because a move can take the text of such an ayah to the ayah
that it belongs to.
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

DEFAULT_MOVES = "data/text_moves.json"
DEFAULT_COPIES = "data/text_copies.json"
DEFAULT_KNOWN_ERRORS = "data/known_source_errors.json"


def parse_key(key):
    surah, ayah = key.split(":", 1)
    return int(surah), int(ayah)


def load_moves(path=DEFAULT_MOVES):
    moves = defaultdict(list)
    for move in json.loads(Path(path).read_text()):
        moves[move["slug"]].append(move)
    return moves


def load_known_errors(path=DEFAULT_KNOWN_ERRORS):
    """Map slug -> ayah keys that must stay empty."""
    skipped = defaultdict(set)
    for entry in json.loads(Path(path).read_text()):
        for slug in entry["slugs"]:
            skipped[slug] |= {parse_key(key) for key in entry["ayahs"]}
    return skipped


def select(text, move):
    """Return the selected range, or None when the markers do not match once."""
    first, last = 0, len(text)
    for name in ("start", "end"):
        marker = move.get(name)
        if marker is None:
            continue
        if text.count(marker) != 1:
            return None
        if name == "start":
            first = text.index(marker)
        else:
            last = text.index(marker)
    return (first, last) if first < last else None


def join(*parts):
    return "\n\n".join(part.strip() for part in parts if part.strip())


def apply_moves(texts, moves):
    """Change ``texts`` ({(surah, ayah): text}) and return the skipped moves.

    A move is skipped when its markers are missing, which means that it was
    applied before or that the source changed.
    """
    skipped = []
    for move in moves:
        source = parse_key(move["from"])
        text = texts.get(source, "")
        targets = [parse_key(key) for key in move.get("to", [])]
        # An applied whole-text copy selects the same text again; that is safe.
        found = select(text, move) if text else None
        if found is None:
            skipped.append(move)
            continue

        first, last = found
        selection = text[first:last].strip()
        rest = join(text[:first], text[last:])
        group = [key for key, value in texts.items() if key[0] == source[0] and value == text]

        if move["mode"] == "trim":
            for key in group:
                texts[key] = selection
            continue

        if not move.get("keep"):
            for key in group:
                if key in targets:
                    continue
                if not rest:
                    raise ValueError(f"{move['slug']} {move['from']}: the move leaves no text")
                texts[key] = rest
        for key in targets:
            if move["mode"] == "replace":
                texts[key] = selection
            elif selection in texts.get(key, ""):
                continue
            elif move["mode"] == "prepend":
                texts[key] = join(selection, texts.get(key, ""))
            elif move["mode"] == "append":
                texts[key] = join(texts.get(key, ""), selection)
            else:
                raise ValueError(f"unknown mode {move['mode']}")
    return skipped


def read_edition(edition_dir):
    texts = {}
    for surah_dir in edition_dir.iterdir():
        if not surah_dir.is_dir():
            continue
        for path in surah_dir.glob("*.json"):
            if path.stem.isdigit():
                texts[int(surah_dir.name), int(path.stem)] = json.loads(path.read_text())["text"]
    return texts


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def write_empty_ayahs(path, surah, removed, after):
    entries = json.loads(path.read_text()) if path.exists() else []
    ayahs = {entry["ayah"] for entry in entries} | removed
    ayahs = sorted(ayah for ayah in ayahs if (surah, ayah) not in after)
    if ayahs:
        write_json(path, [{"surah": surah, "ayah": ayah} for ayah in ayahs])
    elif path.exists():
        path.unlink()


def write_changes(edition_dir, before, after):
    changed = sorted(key for key in before.keys() | after.keys() if after.get(key) != before.get(key))
    for surah, ayah in changed:
        path = edition_dir / str(surah) / f"{ayah}.json"
        if (surah, ayah) in after:
            write_json(path, {"text": after[surah, ayah], "ayah": ayah, "surah": surah})
        else:
            path.unlink()
    for surah in sorted({surah for surah, _ in changed}):
        path = edition_dir / f"{surah}.json"
        index = json.loads(path.read_text())
        items = [
            {"text": after[key], "ayah": key[1], "surah": surah} for key in sorted(after) if key[0] == surah
        ]
        write_json(path, {**index, "ayahs": items} if isinstance(index, dict) else items)
        removed = {ayah for number, ayah in changed if number == surah and (surah, ayah) not in after}
        write_empty_ayahs(edition_dir / str(surah) / "empty_ayahs.json", surah, removed, after)
    return changed


def apply_copies(root, copies, dry_run=False):
    """Copy text between the generated editions and return {slug: changed ayahs}."""
    changed = {}
    for slug, entries in copies.items():
        before = read_edition(root / slug)
        after = dict(before)
        for entry in entries:
            other = read_edition(root / entry["from_slug"])
            for key in map(parse_key, entry["ayahs"]):
                after[key] = other[key]
        if dry_run:
            changed[slug] = [key for key in after if after[key] != before.get(key)]
        else:
            changed[slug] = write_changes(root / slug, before, after)
    return changed


def main():
    parser = argparse.ArgumentParser(description="Move misplaced tafsir text to the correct ayahs.")
    parser.add_argument("--tafsir-root", default="tafsir")
    parser.add_argument("--moves", default=DEFAULT_MOVES)
    parser.add_argument("--copies", default=DEFAULT_COPIES)
    parser.add_argument("--known-errors", default=DEFAULT_KNOWN_ERRORS)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    root = Path(args.tafsir_root)
    known_errors = load_known_errors(args.known_errors)
    for slug, moves in load_moves(args.moves).items():
        before = read_edition(root / slug)
        after = dict(before)
        skipped = apply_moves(after, moves)
        for key in known_errors.get(slug, ()):
            after.pop(key, None)
        if args.dry_run:
            changed = [key for key in before.keys() | after.keys() if after.get(key) != before.get(key)]
        else:
            changed = write_changes(root / slug, before, after)
        print(f"{slug}: {len(skipped)} of {len(moves)} moves skipped, {len(changed)} ayahs changed")

    for slug, changed in apply_copies(root, load_moves(args.copies), args.dry_run).items():
        print(f"{slug}: {len(changed)} ayahs changed by copies")


if __name__ == "__main__":
    main()
