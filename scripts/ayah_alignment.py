"""Find the commentary on each ayah in the running text of a book.

Some sources give a tafsir only as printed pages. A page starts and ends in the
middle of a sentence, so it is not the commentary on one ayah. A tafsir quotes
the words of each ayah before it explains them, and it follows the order of the
Quran. This module looks for these quotes and takes the assignment of the text
to ayahs, in the order of the Quran, that agrees with most of them. The text is
only cut, never changed.

An ayah that the book does not quote gets no text. Two ayahs share a text if the
book quotes them together before it explains them.
"""

import re
from bisect import bisect_right
from collections import defaultdict

MARKS = "\u0610-\u061a\u064b-\u065f\u0670\u0640\u06d6-\u06ed\u200b-\u200f"
MARKS_RE = re.compile(f"[{MARKS}]")
VOWEL_RE = re.compile(r"[\u064b-\u0652\u0670]")
WORD_RE = re.compile(f"[\u0621-\u063a\u0641-\u064a\u0671{MARKS}]+")
WEAK_RE = re.compile("[أإآٱاءئؤىيو]")
# A loose " can open or close a quote, so every pair of neighbours is tried.
QUOTE_RE = re.compile(r'﴿[^﴾]{1,300}﴾|\([^()]{2,300}\)|\{[^{}]{2,300}\}|«[^»]{2,300}»|"[^"\n]{2,200}(?=")')
# "(50)" after the quoted ayah, or "50-", "[50]" and "50 " at the start of a line.
NUMBER_RE = re.compile(r"\(\s*(\d{1,3})\s*\)|(?m:^)\s*\[?(\d{1,3})(?:\s*[-\]]|\s)")
TITLE_RE = re.compile(r"[*\s\[(]*(?:\d+\s*)?(?:و?من |تفسير |شرح |إعراب )*سورة ")
LETTERS = {"الم", "المص", "الر", "المر", "كهيعص", "طه", "طسم", "طس", "يس", "حم", "عسق"}
LEAD_INS = {"قوله", "وقوله", "فقوله", "قال", "وقال", "ثم"}
PAGE_SLACK = 2
BASMALA = ["بسم", "الله", "الرحمن", "الرحيم"]
NONE = (-9.0, -1)


def plain(word):
    return MARKS_RE.sub("", word)


def key(word):
    """Reduce a word to the letters that all spellings of the Quran text share."""
    return WEAK_RE.sub("", plain(word)).replace("ة", "ه")


FILLERS = {key(word) for word in ("قوله", "وقوله", "قال", "الله", "تعالى", "عز", "وجل")}


def split_words(text):
    """Return (key, start, end) for each word."""
    found = ((key(match[0]), match.start(), match.end()) for match in WORD_RE.finditer(text))
    return [word for word in found if word[0]]


def short_quotes(text, words):
    """Yield (first word, number of words) of the quotes in the text."""
    starts = [start for _key, start, _end in words]
    for match in QUOTE_RE.finditer(text):
        first = bisect_right(starts, match.start())
        yield first, bisect_right(starts, match.end() - 1) - first

    # Some books have no quotation marks and write vowel signs only in the quotes.
    vowelled = [len(VOWEL_RE.findall(text[start:end])) > 1 for _key, start, end in words]
    if sum(vowelled) >= len(vowelled) / 2:
        return
    first = None
    for at, is_quote in enumerate(vowelled + [False]):
        if first is not None and (not is_quote or text[words[at - 1][2] : words[at][1]].strip()):
            if at - first > 1:
                yield first, at - first
            first = None
        if is_quote and first is None:
            first = at


def surah_pages(pages):
    """Return {surah: (first page, last page)}."""
    found = {}
    for (surah, _ayah), (first, last) in pages.items():
        before = found.get(surah, (first, last))
        found[surah] = (min(first, before[0]), max(last, before[1]))
    return found


def ayahs_by_page(pages):
    """Return {page: ayahs that can be on it}. The source can be wrong by a few pages, but not by a surah."""
    limits = surah_pages(pages)
    by_page = defaultdict(list)
    for ayah, (first, last) in pages.items():
        lowest, highest = limits[ayah[0]]
        for page in range(max(first - PAGE_SLACK, lowest), min(last + PAGE_SLACK, highest) + 1):
            by_page[page].append(ayah)
    return by_page


class Aligner:
    def __init__(self, verses, surah_names):
        """verses: {(surah, ayah): text}; surah_names: {surah: name}"""
        self.surah_names = {surah: key(name.split()[-1]) for surah, name in surah_names.items()}
        self.order = sorted(verses)
        self.index = {ayah: at for at, ayah in enumerate(self.order)}
        self.words = {ayah: [word for word, _start, _end in split_words(verses[ayah])] for ayah in self.order}
        self.letters = {ayah: plain(verses[ayah]).strip() for ayah in self.order}
        self.triples = defaultdict(list)
        for ayah, words in self.words.items():
            for at in range(len(words) - 2):
                self.triples[tuple(words[at : at + 3])].append((ayah, at))

    def find_quotes(self, text, words, page_starts, pages):
        """Return {word: {ayah: weight}}. pages gives the first and last page of each ayah."""
        by_page = {page: (ayahs, set(ayahs)) for page, ayahs in ayahs_by_page(pages).items()}
        nothing = ([], set())
        keys = [word for word, _start, _end in words]
        starts = [start for _key, start, _end in words]
        quotes = defaultdict(dict)

        def add(at, ayah, weight):
            quotes[at][ayah] = max(quotes[at].get(ayah, 0), weight)

        def near(position):
            return by_page.get(bisect_right(page_starts, position) - 1, nothing)

        running = set()
        for at in range(len(keys) - 2):
            now = set()
            hits = self.triples.get(tuple(keys[at : at + 3]))
            if hits:
                allowed = near(starts[at])[1]
                for ayah, offset in hits:
                    if ayah in allowed:
                        now.add((ayah, offset))
                        if (ayah, offset - 1) not in running:
                            add(at, ayah, 1.0)
            running = now

        for first, count in short_quotes(text, words):
            if not 1 <= count <= 3:
                continue
            quote = keys[first : first + count]
            for ayah in near(starts[first])[0]:
                verse = self.words[ayah]
                if any(verse[at : at + count] == quote for at in range(len(verse) - count + 1)):
                    if count == 3 or (count == len(verse) and len("".join(quote)) > 2):
                        weight = 1.0
                    elif count == 2:
                        weight = 0.7
                    else:
                        weight = 0.35 if len(quote[0]) > 2 else 0.15
                    add(first, ayah, weight)

        for at, (_key, start, end) in enumerate(words):
            if plain(text[start:end]) in LETTERS:
                for ayah in near(start)[0]:
                    if self.letters[ayah] == plain(text[start:end]):
                        add(at, ayah, 1.0)
        return quotes

    def find_numbers(self, text, words, page_starts, pages):
        """Return {word: ayah} for the printed ayah numbers that agree with the words beside them."""
        by_page = defaultdict(list)
        for page, ayahs in ayahs_by_page(pages).items():
            for ayah in ayahs:
                by_page[page, ayah[1]].append(ayah)
        starts = [start for _key, start, _end in words]
        numbers = {}
        for match in NUMBER_RE.finditer(text):
            after_quote = match[1] is not None
            at = bisect_right(starts, match.start()) - 1 if after_quote else bisect_right(starts, match.end() - 1)
            if not 0 <= at < len(words):
                continue
            for ayah in by_page[bisect_right(page_starts, match.start()) - 1, int(match[1] or match[2])]:
                verse = self.words[ayah]
                if verse and (words[at][0] == verse[-1] if after_quote else words[at][0] in verse):
                    numbers[at] = ayah
        return numbers

    def best_path(self, quotes):
        """Return [(ayah index, word)] with the highest weight in which the ayahs never go back."""
        size = len(self.order)
        tree = [NONE] * (size + 1)  # Fenwick tree: the best path that ends at an ayah up to n
        best = [NONE] * size
        steps = []
        for at in sorted(quotes):
            found = []
            for ayah, weight in quotes[at].items():
                number = self.index[ayah]
                weight /= len(quotes[at]) ** 0.5
                jump, node = (0.0, -1), number
                while node > 0:
                    jump = max(jump, tree[node])
                    node &= node - 1
                stay = best[number]
                following = best[number - 1] if number else NONE
                found.append(
                    (
                        number,
                        max(
                            (stay[0] + weight, stay[1]),
                            (following[0] + weight + 0.05, following[1]),
                            (jump[0] + weight - 0.3, jump[1]),
                        ),
                    )
                )
            for number, (score, previous) in found:
                steps.append((number, at, previous))
                if score > best[number][0]:
                    best[number] = (score, len(steps) - 1)
                    node = number + 1
                    while node <= size:
                        tree[node] = max(tree[node], best[number])
                        node += node & -node
        path = []
        at = max(best)[1]
        while at >= 0:
            number, word, at = steps[at]
            path.append((number, word))
        return path[::-1]

    def find_starts(self, text, words, page_starts, pages, use_numbers=True):
        """Return [(ayah, position)] of the first quote of each ayah."""
        quotes = self.find_quotes(text, words, page_starts, pages)
        if use_numbers:
            for at, ayah in self.find_numbers(text, words, page_starts, pages).items():
                quotes[at][ayah] = quotes[at].get(ayah, 0) + 1.5
        starts = []
        for number, word in self.best_path(quotes):
            if not starts or starts[-1][0] != self.order[number]:
                starts.append((self.order[number], words[word][1]))
        return starts

    def surah_start(self, text, begin, quote, surah, page_start):
        """Return the position where a surah starts between two quotes, or None."""
        if page_start is not None and begin < page_start < quote:
            return page_start
        titles = []
        at = begin
        for line in text[begin:quote].split("\n"):
            if len(plain(line)) < 70 and TITLE_RE.match(plain(line)):
                titles.append((at, self.surah_names[surah] in {word for word, _s, _e in split_words(line)}))
            at += len(line) + 1
        named = [at for at, is_named in titles if is_named]
        if named or titles:
            return named[0] if named else titles[-1][0]
        words = [(plain(match[0]).replace("ٱ", "ا"), begin + match.start()) for match in WORD_RE.finditer(text[begin:quote])]
        for at in range(len(words) - 4, -1, -1):
            if [word for word, _start in words[at : at + 4]] == BASMALA:
                start = words[at][1]
                while start > begin and text[start - 1] in "﴿({[* ":
                    start -= 1
                return start
        return None

    def section_starts(self, text, quotes, page_starts, pages):
        """Move each start from the quoted word to the start of its section."""
        limits = surah_pages(pages)
        spans = sorted(limits.values())
        separate = all(before[1] < after[0] for before, after in zip(spans, spans[1:]))
        starts = []
        previous = 0
        surah = None
        for ayah, quote in quotes:
            line = max(text.rfind("\n", previous, quote) + 1, previous)
            start = section_start(text, line, quote)
            if ayah[0] != surah:
                # The title and the introduction of a surah go to its first ayah.
                page_start = page_starts[limits[ayah[0]][0]] if separate else None
                title = self.surah_start(text, previous, start, ayah[0], page_start)
                if title is not None:
                    if ayah[1] > 1 and (ayah[0], 1) in pages:
                        starts.append(((ayah[0], 1), title))
                    else:
                        start = title
                surah = ayah[0]
            starts.append((ayah, start))
            previous = start + 1
        return starts

    def quotes_ayah(self, keys, ayah):
        verse = self.words[ayah]
        size = min(3, len(verse))
        parts = {tuple(verse[at : at + size]) for at in range(len(verse) - size + 1)}
        return any(tuple(keys[at : at + size]) in parts for at in range(len(keys) - size + 1))

    def split_pages(self, text, page_starts, pages, use_numbers=True):
        """Return {ayah: (start, end)} of the commentary in the text of printed pages."""
        words = split_words(text)
        quotes = self.find_starts(text, words, page_starts, pages, use_numbers)
        return self.cut(text, self.section_starts(text, quotes, page_starts, pages), pages)

    def cut(self, text, starts, pages):
        ends = [start for _ayah, start in starts[1:]] + [len(text)]
        sections = {ayah: (start, end) for (ayah, start), end in zip(starts, ends)}

        def section_keys(ayah):
            return [word for word, _start, _end in split_words(text[slice(*sections[ayah])])]

        # An ayah that is quoted but not explained belongs to the passage that follows.
        for (ayah, _start), (following, _next) in reversed(list(zip(starts, starts[1:]))):
            if ayah[0] == following[0]:
                quoted = FILLERS.union(self.words[ayah])
                if all(word in quoted for word in section_keys(ayah)):
                    sections[ayah] = (sections[ayah][0], sections[following][1])

        # An ayah without a start of its own can be quoted in the passage before it.
        last = None
        for ayah in self.order:
            if ayah in sections:
                last = ayah
            elif ayah in pages and last and last[0] == ayah[0] and self.quotes_ayah(section_keys(last), ayah):
                sections[ayah] = sections[last]
        return sections


def section_start(text, line, quote):
    """Return the start of the words that introduce a quote, for example "And His saying:"."""
    opening = re.search(r"(?:^\s*[•*\[]*\s*\d+\s*[-\]]*\s*)?[﴿({\[«\"•\s]*$", text[line:quote])
    start = line + opening.start()
    for match in reversed(list(WORD_RE.finditer(text, max(line, start - 80), start))[-6:]):
        if re.search(r"[.؟!﴾)]\s", text[match.end() : start]):
            break
        if plain(match[0]) in LEAD_INS:
            return match.start()
    while start < quote and text[start].isspace():
        start += 1
    return start
