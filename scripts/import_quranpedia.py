#!/usr/bin/env python3
"""Import classical tafsirs from the official Quranpedia data dumps.

Examples:
    python3 scripts/import_quranpedia.py                      # all editions below
    python3 scripts/import_quranpedia.py ar-tafsir-al-khazin  # one edition

Source: https://quranpedia.net/dumps
License: classical works may be republished as a dataset if Quranpedia.net is
credited with a link and the dump version is stated. Contemporary works stay
the property of their authors and publishers, so only works whose authors died
long ago are listed here. The script refuses books that Quranpedia removed for
copyright reasons.

The wording is not changed. HTML markup is converted to plain text, and the
"repeated text" labels that Quranpedia adds for its website are removed. The
footnotes of modern editors are not part of the works and are left out.
"""

import argparse
import gzip
import hashlib
import json
import re
import unicodedata
import urllib.request
from bisect import bisect_right
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

from ayah_alignment import Aligner, split_words
from import_qul_sqlite import (
    clean_text,
    load_editions,
    load_surahs,
    update_readme,
    write_json,
    write_tafsir,
)

SOURCE = "https://quranpedia.net/dumps/"

# slug: (id, dump file, author, name). The ids are outside the QUL id space.
EDITIONS = {
    "ar-tafsir-yahya-ibn-sallam": (
        9004, "tafsir-book-27766", "Yahya ibn Sallam", "Tafsir Yahya ibn Sallam",
    ),
    "ar-tafsir-abd-al-razzaq": (
        9006, "tafsir-book-27770", "Abd al-Razzaq al-San'ani", "Tafsir Abd al-Razzaq",
    ),
    "ar-maani-al-quran-al-zajjaj": (
        9007, "tafsir-book-546", "Al-Zajjaj", "Ma'ani al-Quran wa I'rabuhu",
    ),
    "ar-tafsir-ibn-al-mundhir": (
        9008, "tafsir-book-27772", "Ibn al-Mundhir", "Tafsir Ibn al-Mundhir",
    ),
    "ar-asbab-al-nuzul-al-wahidi": (
        9009, "asbab-book-2919", "Al-Wahidi", "Asbab al-Nuzul",
    ),
    "ar-tafsir-al-khazin": (
        9010, "tafsir-book-507", "Al-Khazin", "Lubab al-Ta'wil fi Ma'ani al-Tanzil",
    ),
    "ar-tafsir-al-haddad": (
        9011, "tafsir-book-27756", "Abu Bakr al-Haddad al-Yamani", "Kashf al-Tanzil",
    ),
    "ar-tafsir-al-ulaymi": (
        9012, "tafsir-book-557", "Mujir al-Din al-Ulaymi", "Fath al-Rahman fi Tafsir al-Quran",
    ),
    "ar-tafsir-al-shirbini": (
        9013, "tafsir-book-27787", "Al-Khatib al-Shirbini", "Al-Siraj al-Munir",
    ),
    "ar-tafsir-ruh-al-bayan": (
        9016, "tafsir-book-336", "Ismail Haqqi Bursevi", "Ruh al-Bayan",
    ),
    "ar-tafsir-al-sawi": (
        9017, "tafsir-book-27757", "Ahmad al-Sawi", "Hashiyat al-Sawi ala Tafsir al-Jalalayn",
    ),
    "ar-al-nahr-al-madd": (
        9018, "tafsir-book-27762", "Abu Hayyan al-Andalusi", "Al-Nahr al-Madd min al-Bahr al-Muhit",
    ),
    "ar-tafsir-al-kazaruni": (
        9019, "tafsir-book-27763", "Nur al-Din al-Kazaruni", "Al-Sirat al-Mustaqim fi Tibyan al-Quran al-Karim",
    ),
    "ar-tafsir-marah-labid": (
        9020, "tafsir-book-299", "Muhammad Nawawi al-Jawi", "Marah Labid li-Kashf Ma'na al-Quran al-Majid",
    ),
    "ar-tafsir-al-raghib-al-isfahani": (
        9022, "tafsir-book-547", "Al-Raghib al-Isfahani", "Tafsir al-Raghib al-Isfahani",
    ),
    "ar-tafsir-al-kurani": (
        9023, "tafsir-book-461", "Ahmad al-Kurani", "Ghayat al-Amani fi Tafsir al-Kalam al-Rabbani",
    ),
    "ar-tafsir-ibn-arafa": (
        9024, "tafsir-book-555", "Ibn Arafa", "Tafsir Ibn Arafa",
    ),
    "ar-tafsir-ibn-abd-al-salam": (
        9025, "tafsir-book-108", "Izz al-Din ibn Abd al-Salam", "Tafsir al-Izz ibn Abd al-Salam",
    ),
    "ar-tafsir-mujahid": (
        9026, "tafsir-book-269", "Mujahid ibn Jabr", "Tafsir Mujahid",
    ),
    "ar-tafsir-sufyan-al-thawri": (
        9027, "tafsir-book-27758", "Sufyan al-Thawri", "Tafsir Sufyan al-Thawri",
    ),
    "ar-tafsir-al-nasai": (
        9028, "tafsir-book-27759", "Al-Nasa'i", "Tafsir al-Nasa'i",
    ),
    "ar-ijaz-al-bayan": (
        9029, "tafsir-book-323", "Mahmud ibn Abi al-Hasan al-Naysaburi", "Ijaz al-Bayan an Ma'ani al-Quran",
    ),
    "ar-gharib-al-quran-ibn-qutayba": (
        9030, "tafsir-book-341", "Ibn Qutayba", "Gharib al-Quran",
    ),
    "ar-nuzhat-al-qulub": (
        9034, "tafsir-book-27760", "Abu Bakr al-Sijistani", "Nuzhat al-Qulub fi Gharib al-Quran",
    ),
    "ar-tadhkirat-al-arib": (
        9035, "tafsir-book-27761", "Ibn al-Jawzi", "Tadhkirat al-Arib fi Tafsir al-Gharib",
    ),
    "ar-gharib-al-quran-ibn-al-haim": (
        9036, "tafsir-book-27784", "Ibn al-Ha'im", "Al-Tibyan fi Tafsir Gharib al-Quran",
    ),
    "ar-ahkam-al-quran-al-kiya-al-harrasi": (
        9038, "tafsir-book-27778", "Al-Kiya al-Harrasi", "Ahkam al-Quran",
    ),
    "ar-ahkam-al-quran-ibn-al-arabi": (
        9039, "tafsir-book-27780", "Ibn al-Arabi", "Ahkam al-Quran",
    ),
    "ar-ahkam-al-quran-ibn-al-faras": (
        9040, "tafsir-book-27781", "Ibn al-Faras", "Ahkam al-Quran",
    ),
    "ar-fath-al-rahman-al-ansari": (
        9041, "tafsir-book-27786", "Zakariyya al-Ansari", "Fath al-Rahman bi-Kashf ma Yaltabis fi al-Quran",
    ),
    "ar-irab-al-quran-al-nahhas": (
        9043, "e3rab-book-318", "Abu Jafar al-Nahhas", "I'rab al-Quran",
    ),
    "ar-irab-al-quran-al-ukbari": (
        9044, "e3rab-book-309", "Abu al-Baqa al-Ukbari", "Al-Tibyan fi I'rab al-Quran",
    ),
}

# The dump gives some books only as printed pages or long passages, so a text can start
# in the middle of the commentary on an earlier ayah. These books are split again.

# Books with the ayah numbers in a heading at the start of each section, for example
# "[٥٠]" or "[سورة آل عمران (٣): الآيات ٥٠ الى ٥١]": the text is split at the headings.
SURAH_HEADING_RE = re.compile(r"^\[\s*سورة [^\]]*?(?:آية|الآيات|الآية|الآيتان)\s*(\d+)(?:\s*ال[ىي]\s*(\d+))?\s*\]", re.M)
HEADINGS = {
    "ar-tafsir-al-khazin": SURAH_HEADING_RE,
    "ar-tafsir-al-ulaymi": re.compile(r"^\[(\d+)(?:\s*-\s*(\d+))?\]", re.M),
    "ar-irab-al-quran-al-nahhas": SURAH_HEADING_RE,
}
# These books explain only some ayahs. The others do not belong to the heading before them.
SELECTED_AYAHS = {"ar-irab-al-quran-al-nahhas"}
# Books without headings: scripts/ayah_alignment.py finds where each ayah is quoted.
QUOTES = {
    "ar-al-nahr-al-madd",
    "ar-gharib-al-quran-ibn-qutayba",
    "ar-ijaz-al-bayan",
    "ar-irab-al-quran-al-ukbari",
    "ar-maani-al-quran-al-zajjaj",
    "ar-tafsir-al-kazaruni",
    "ar-tafsir-al-kurani",
    "ar-tafsir-al-raghib-al-isfahani",
    "ar-tafsir-al-sawi",
    "ar-tafsir-ibn-arafa",
    "ar-tafsir-marah-labid",
    "ar-tafsir-ruh-al-bayan",
}
# In this book the full text of the next ayahs stands at the end of the text before them.
VERSES_FIRST = {"ar-tafsir-ibn-abd-al-salam"}
QURAN_FILE = "mushafs-1.json.gz"

NOTES_RE = re.compile(r'<div class="foot-notes">(.*?)</div>', re.S)
MARKER_RE = re.compile(r'<a class="foot-note[^>]*>.*?</a>', re.S)
LOOSE_NOTES_RE = re.compile(r"(?:\.\.\.<br />\s*)?_{5,}<br />((?:(?!</?div).)*)$", re.S)
# "Repeated text, shared with ayah N": a hint for visitors of the website, not part of the book.
REPEAT_LABEL_RE = re.compile(r"<span class='d-block'>نص مكرر لاشتراكه مع الآية[^<]*</span>")
NOTE_NUMBER_RE = re.compile(r"(?:^|\n)\s*(\([٠-٩]+\))")
AYAH_RE = re.compile(r"﴿[^﴾]*﴾")
BREAK_RE = re.compile(r"(?:<br\s*/?>|<hr[^>]*>|</tr>)\s*")
LETTER_RE = re.compile(r"[^\W\d_]")
PLAIN_MARKER_RE = re.compile(r" *«\s*[٠-٩]+\s*»")
SENTENCE_ENDS = tuple('.:؟!»"﴾])*')
QUOTE_LINE_RE = re.compile(r"[•\s]*﴿[^\n]*﴾[\s.]*\n$")
SEPARATOR_LINES_RE = re.compile(r"(?:\n[*.\s]*)+$")


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("slugs", nargs="*", metavar="slug", help="editions to import (default: all)")
    parser.add_argument("--cache", default="tmp/quranpedia", help="directory for the downloaded dump files")
    parser.add_argument("--ayah-data", default="data/ayah_data.json")
    parser.add_argument("--data-editions", default="data/editions.json")
    parser.add_argument("--tafsir-editions", default="tafsir/editions.json")
    parser.add_argument("--readme", default="README.md")
    parser.add_argument("--output-root", default="tafsir")
    args = parser.parse_args()
    unknown = [slug for slug in args.slugs if slug not in EDITIONS]
    if unknown:
        parser.error(f"unknown editions: {', '.join(unknown)}")
    return args


def download(name):
    request = urllib.request.Request(SOURCE + name, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def fetch(cache, name, sha256):
    """Return a dump file, from the cache if its checksum is right."""
    path = Path(cache) / name
    content = path.read_bytes() if path.exists() else b""
    if hashlib.sha256(content).hexdigest() != sha256:
        content = download(name)
        if hashlib.sha256(content).hexdigest() != sha256:
            raise RuntimeError(f"wrong checksum: {name}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    return json.loads(gzip.decompress(content))


def drop_plain_markers(body, notes):
    """Remove the markers of the given footnotes: "«1»", or "(1)" if it is not an ayah number inside ﴿ ﴾."""
    if PLAIN_MARKER_RE.search(body):
        return PLAIN_MARKER_RE.sub(marker_gap, body)
    quotes = [match.span() for match in AYAH_RE.finditer(body)]
    pieces = []
    start = 0
    for number in NOTE_NUMBER_RE.findall(re.sub(r"<br\s*/?>|\r", "\n", notes)):
        at = body.find(number, start)
        while at >= 0 and any(left < at < right for left, right in quotes):
            at = body.find(number, at + 1)
        if at >= 0:
            pieces.append(body[start:at].rstrip(" "))
            start = at + len(number)
    return "".join(pieces) + body[start:]


def marker_gap(marker):
    """Replace a footnote marker by a space if it is the only gap between two words."""
    before = marker.string[max(0, marker.start() - 1) : marker.start()]
    after = marker.string[marker.end() : marker.end() + 1]
    return " " if before.isalnum() and after.isalnum() else ""


def to_text(value):
    value = REPEAT_LABEL_RE.sub("", value)
    value = re.sub(r"</td>\s*<td[^>]*>", " ... ", value)
    value = re.sub(r"<table[^>]*>", "\n", value)
    value = LOOSE_NOTES_RE.sub(r'<div class="foot-notes">\1</div>', value)
    parts = NOTES_RE.split(value)
    # split() returns body, notes, body, notes, ..., body
    bodies = [drop_plain_markers(body, notes) for body, notes in zip(parts[::2], parts[1::2])] + parts[-1:]
    value = MARKER_RE.sub(marker_gap, "\n".join(bodies))
    value = BREAK_RE.sub("\n", value)
    return clean_text(value)


def read_pages(dump):
    """Return (text, start of each page, {ayah: (first page, last page)}) of a book in printed pages."""
    pages = {}
    ayahs = {}
    for entry in dump["ayahs"]:
        for part in entry["content"]:
            if part.get("page"):
                page = int(part["part"] or 1), int(part["page"])
                pages.setdefault(page, []).append(part["text"] or "")
                ayahs.setdefault((entry["surah"], entry["ayah"]), []).append(page)
    text = ""
    starts = []
    for page in sorted(pages):
        body = re.sub(r"\n+", "\n", to_text("\n".join(dict.fromkeys(pages[page]))))
        # A sentence that continues on the next page stays on one line.
        if text and text.endswith(SENTENCE_ENDS):
            text += "\n"
        elif text and body and not unicodedata.combining(body[0]):
            text += " "
        starts.append(len(text))
        text += body
    index = {page: at for at, page in enumerate(sorted(pages))}
    return text, starts, {ayah: (index[min(found)], index[max(found)]) for ayah, found in ayahs.items()}


def heading_sections(text, page_starts, pages, heading_re, surahs, selected):
    """Return [(ayahs, start, end)] for a book with the ayah numbers in headings."""
    surah_of = {page: ayah[0] for ayah, span in pages.items() for page in range(span[0], span[1] + 1)}
    starts = []
    for match in heading_re.finditer(text):
        surah = surah_of.get(bisect_right(page_starts, match.start()) - 1)
        if surah is None:
            continue
        first = int(match[1])
        start = match.start()
        if not starts or starts[-1][0] != surah:
            # A new surah starts on a new page, with its title and introduction.
            start = page_starts[min(page for page, found in surah_of.items() if found == surah)]
            first = first if selected else 1
        else:
            quote = text.rfind("\n", 0, start - 1) + 1
            if quote > starts[-1][3] and QUOTE_LINE_RE.match(text, quote, start):
                start = quote
        starts.append((surah, first, int(match[2] or match[1]), start))
    counts = dict(surahs)
    sections = []
    for (surah, first, last, start), following in zip(starts, starts[1:] + [(0, 0, 0, len(text))]):
        if not selected:
            last = following[1] - 1 if following[0] == surah else counts[surah]
        sections.append(([(surah, ayah) for ayah in range(first, last + 1)], start, following[3]))
    return sections


def split_book(slug, dump, surahs, quran):
    """Return {(surah, ayah): text} for a book that the dump gives in printed pages."""
    text, page_starts, pages = read_pages(dump)
    if slug in QUOTES:
        spans = make_aligner(quran).split_pages(text, page_starts, pages)
        texts = {ayah: text[start:end] for ayah, (start, end) in spans.items()}
    else:
        texts = {}
        for ayahs, start, end in heading_sections(
            text, page_starts, pages, HEADINGS[slug], surahs, slug in SELECTED_AYAHS
        ):
            for ayah in ayahs:
                texts[ayah] = f"{texts[ayah].strip()}\n{text[start:end]}" if ayah in texts else text[start:end]
    return {ayah: SEPARATOR_LINES_RE.sub("", found.strip()) for ayah, found in texts.items()}


def make_aligner(quran):
    surahs = quran["data"]["surahs"]
    verses = {(surah["id"], ayah["number"]): ayah["text"] for surah in surahs for ayah in surah["ayahs"]}
    return Aligner(verses, {surah["id"]: surah["name"] for surah in surahs})


def read_texts(dump, sections):
    texts = {}
    for entry in dump["ayahs"]:
        key = entry["surah"], entry["ayah"]
        if sections and any(part.get("page") for part in entry["content"]):
            text = sections.get(key, "")
        else:
            parts = [to_text(part["text"] or "") for part in entry["content"]]
            text = "\n\n".join(dict.fromkeys(part for part in parts if part))
        if len(LETTER_RE.findall(text)) >= 2:
            texts[key] = text
    return texts


def move_verses(texts, aligner):
    """Move the full text of the next ayahs from the end of a text to the ayah that it introduces."""
    keys = sorted(texts)
    for ayah, following in zip(keys, keys[1:]):
        if ayah[0] != following[0]:
            continue
        text = texts[ayah]
        next_words = {word for at in range(1, 16) for word in aligner.words.get((ayah[0], ayah[1] + at), [])}
        own_words = set(aligner.words[ayah])
        start = max(text.rfind("﴿"), text.rfind("{"))
        words = [word for word, _start, _end in split_words(text[start:])] if start > 0 else []
        if (
            len(words) >= 5
            and sum(word in next_words for word in words) >= 0.95 * len(words)
            and sum(word in own_words for word in words) <= 0.6 * len(words)
        ):
            texts[ayah] = text[:start].rstrip()
            texts[following] = f"{text[start:].strip()}\n{texts[following]}"


def import_edition(slug, args, checksums, surahs):
    name = EDITIONS[slug][1] + ".json.gz"
    dump = fetch(args.cache, name, checksums[name])
    quran = partial(fetch, args.cache, QURAN_FILE, checksums[QURAN_FILE])
    sections = {}
    if slug in HEADINGS or slug in QUOTES:
        sections = split_book(slug, dump, surahs, quran())
    texts = read_texts(dump, sections)
    if slug in VERSES_FIRST:
        move_verses(texts, make_aligner(quran()))
    valid = {(surah, ayah) for surah, count in surahs for ayah in range(1, count + 1)}
    if not texts.keys() <= valid:
        raise RuntimeError(f"{slug}: unknown ayahs {sorted(texts.keys() - valid)[:10]}")
    return slug, write_tafsir(args.output_root, slug, texts, surahs)


def main():
    args = parse_args()
    slugs = args.slugs or list(EDITIONS)
    manifest = json.loads(download("manifest.json"))
    checksums = {item["name"]: item["sha256"] for item in manifest["files"]}
    removed = {book for notice in manifest["removed_books"] for book in notice["books"]}
    for slug in slugs:
        if int(EDITIONS[slug][1].rsplit("-", 1)[1]) in removed:
            raise RuntimeError(f"{slug}: Quranpedia removed this book for copyright reasons")
    print(f"Quranpedia dump version {manifest['version']}")

    surahs = load_surahs(args.ayah_data)
    with ProcessPoolExecutor(6) as executor:
        for slug, stats in executor.map(
            partial(import_edition, args=args, checksums=checksums, surahs=surahs), slugs
        ):
            print(slug, stats)

    editions = load_editions(args.data_editions)
    known = {edition["slug"] for edition in editions}
    for slug in slugs:
        edition_id, _file, author, name = EDITIONS[slug]
        if slug not in known:
            editions.append(
                {
                    "author_name": author,
                    "id": edition_id,
                    "language_name": "arabic",
                    "name": name,
                    "slug": slug,
                    "source": SOURCE,
                }
            )
    write_json(Path(args.data_editions), editions)
    write_json(Path(args.tafsir_editions), editions)
    update_readme(args.readme, editions)


if __name__ == "__main__":
    main()
