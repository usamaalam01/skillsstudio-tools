"""Compare a tailored resume with the original and list what needs a second look.

    python check_resume.py original tailored [--job advert.txt] [--keep "Job title" --keep "Employer" ...]

Reads .txt, .md and .docx. Exit code 0 means nothing to check, 1 means read the list, 2 means it could not run.

It finds numbers, dates and words that are new. It cannot tell whether a sentence is true.
"""
from __future__ import annotations

import argparse
import datetime
import pathlib
import re
import sys
import unicodedata
import zipfile
from xml.etree import ElementTree

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

NUMBER_WORDS = {w: str(n) for n, w in enumerate(
    "two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
    "eighteen nineteen twenty".split(), start=2)}

# Words that raise someone's level of responsibility or skill when they appear only in the tailored version.
STRONG = ("led lead leading mentored mentoring managed managing manager designed architected architect owned "
          "ownership spearheaded directed headed head launched founded expert expertise deep extensive advanced "
          "senior principal certified optimised optimized implemented delivered drove trained coached supervised "
          "proven strategic leadership independently solely significantly substantially dozens hundreds thousands "
          "millions billions").split()

IRREGULAR = {"led": "lead", "built": "build", "ran": "run", "wrote": "write", "drove": "drive", "made": "make"}

STOP = set("""a about across all also an and any are around as at be been being both but by can could day do done
for from had has have help helped helping here how if in into is it its job join just like make may more most must
new nice no not of on one or other our out over per plus role so some such team than that the their them then there
these they this those through to too under up us use used using very want was way we well were what when where which
while who whose why will with within work worked working would year years you your experience looking skills strong
good great including include includes ability able apply candidate company etc need needs required requirements
responsibilities share build""".split())

MONTHS = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), start=1)}
MONTH = (r"\b(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t(?:ember)?)?|"
         r"oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\b\.?")
POINT = rf"(?:{MONTH}\s+|(\d{{1,2}})/)?((?:19|20)\d\d)"
RANGE = re.compile(rf"{POINT}\s*(?:-|to)\s*(?:{POINT}|(present|current|now|today|date))")


def stop_run(message: str):
    print(message)
    sys.exit(2)


def read(path: str) -> str:
    p = pathlib.Path(path)
    if not p.is_file():
        stop_run(f"No such file: {path}")
    if p.suffix.lower() == ".docx":
        try:
            return read_docx(p)
        except (zipfile.BadZipFile, ElementTree.ParseError, OSError):
            stop_run(f"{p.name} is damaged or is not really a .docx file. Save its text as a .txt file instead.")
    if p.suffix.lower() in (".pdf", ".doc", ".odt", ".rtf", ".pages"):
        stop_run(f"Cannot read {p.suffix} files. Save the text of {p.name} as a .txt file and give that instead.")
    data = p.read_bytes()
    encoding = "utf-16" if data[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    return data.decode(encoding, errors="replace").replace("\r\n", "\n")


def read_docx(p: pathlib.Path) -> str:
    lines = []
    with zipfile.ZipFile(p) as z:
        parts = [n for n in z.namelist() if re.fullmatch(r"word/(document|header\d*|footer\d*)\.xml", n)]
        for part in sorted(parts):
            for para in ElementTree.fromstring(z.read(part)).iter(W + "p"):
                lines.append("".join(
                    (el.text or "") if el.tag == W + "t" else " " if el.tag in (W + "tab", W + "br") else ""
                    for el in para.iter()))
    return "\n".join(lines)


def plain(text: str) -> str:
    """Lower case, straight quotes and hyphens, no markdown marks, single spaces."""
    text = unicodedata.normalize("NFC", text).lower().replace("\u2019", "'").replace("\u2013", "-").replace("\u2014", "-").replace("\u00a0", " ")
    text = re.sub(r"[*_`>|]+(?=\s|$)|(?<!\S)[*_`#>|]+|\*\*", " ", text)
    return re.sub(r"[ \t]+", " ", text)


def stem(word: str) -> str:
    word = IRREGULAR.get(word, word)
    if len(word) > 4 and word.endswith(("ies", "ied")):
        return word[:-3] + "y"
    for end in ("ing", "ed", "es", "s"):
        if word.endswith(end) and len(word) - len(end) >= 3:
            word = word[: -len(end)]
            if end in ("ing", "ed") and len(word) > 3 and word[-1] == word[-2] and word[-1] not in "aeiouls":
                word = word[:-1]   # running -> run, planned -> plan
            break
    return word[:-1] if word.endswith("e") and len(word) > 3 else word


def words(text: str) -> list[str]:
    return re.findall(r"[^\W\d_][^\W_]*[+#]*", plain(text))


def numbers(line: str) -> set[str]:
    line = re.sub(r"\s*(percent|per cent)\b", "%", plain(line))
    found = set()
    # Digits inside a name (EC2, S3, OAuth2) are not quantities.
    for token in re.findall(r"[^\W_]+(?:[.,]\d+)*%?", line):
        if m := re.match(r"(\d+(?:[.,]\d+)*)(k\b|m\b|bn\b|x\b|%)?", token):
            found.add((m.group(1).replace(",", "").lstrip("0") or "0") + (m.group(2) or ""))
    return found | {NUMBER_WORDS[w] for w in re.findall(r"[a-z]+", line) if w in NUMBER_WORDS}


def date_ranges(text: str) -> dict[tuple, str]:
    """{(start month, end month): the words used}. A month is year * 12 + month; None for a year on its own."""
    today = datetime.date.today()
    found = {}
    for m in RANGE.finditer(plain(text)):
        name1, num1, year1, name2, num2, year2, open_end = m.groups()
        def month(name, num):
            return MONTHS[name[:3]] if name else int(num) if num else None
        start = (int(year1), month(name1, num1))
        end = (today.year, today.month) if open_end else (int(year2), month(name2, num2))
        key = (start, "present" if open_end else end)
        found[key] = m.group(0)
    return found


def months_worked(ranges: dict) -> int:
    """Months covered by the ranges that name their months, counting overlaps once."""
    today = datetime.date.today()
    covered = set()
    for start, end in ranges:
        if end == "present":
            end = (today.year, today.month)
        if start[1] and end[1]:
            covered.update(range(start[0] * 12 + start[1] - 1, end[0] * 12 + end[1]))
    return len(covered)


def experience_only(text: str) -> str:
    """The text without an education section, so study years don't count as work."""
    keep, studying = [], False
    for line in text.splitlines():
        head = plain(line).strip(" :")
        if head and len(head) < 40:
            study = r"(education|qualifications|courses?|training|certifications?|certificates)"
            if re.fullmatch(rf"academic background|{study}(( and| &|,)? ?{study})*", head):
                studying = True
                continue
            if re.match(r"((work|professional|employment|relevant|career|other|volunteer|additional) )?"
                        r"(experience|history|employment)\b|career\b|skills|projects", head):
                studying = False
        if not studying:
            keep.append(line)
    return "\n".join(keep)


def check(original: str, tailored: str, job: str = "", keep: list[str] | None = None) -> tuple[list, list]:
    """Returns (things to check, notes)."""
    issues, notes = [], []
    lines = [ln.strip() for ln in tailored.splitlines() if ln.strip()]
    have_words = {stem(w) for w in words(original)}
    have_numbers = set().union(*(numbers(ln) for ln in original.splitlines())) if original.strip() else set()

    for line in lines:
        new = sorted(numbers(RANGE.sub(" ", plain(line))) - have_numbers)   # dates are compared separately
        if new:
            issues.append(f"New number {', '.join(new)}: {line}")

    old_ranges, new_ranges = date_ranges(original), date_ranges(tailored)
    for key, said in new_ranges.items():
        if key not in old_ranges:
            issues.append(f"Dates not in the original: {said}")
    for key, said in old_ranges.items():
        if key not in new_ranges:
            issues.append(f"Dates from the original are missing (fine only if you meant to drop that entry): {said}")

    dated = date_ranges(experience_only(original))
    total = months_worked(dated)
    if any(start[1] is None or (end != "present" and end[1] is None) for start, end in dated):
        notes.append("Some dates have no month, so claimed years of experience weren't checked. Check them yourself.")
    elif total:
        notes.append(f"The dated work in the original adds up to about {total // 12} years {total % 12} months.")
        for line in lines:
            for claim in re.findall(r"(\d+|" + "|".join(NUMBER_WORDS) + r")\s*\+?\s*years", plain(line)):
                years = int(NUMBER_WORDS.get(claim, claim))
                if years * 12 > total:
                    issues.append(f"Claims {years} years, more than the dated work adds up to: {line}")

    strong = {stem(w) for w in STRONG}
    flagged = set()
    for line in lines:
        for word in words(line):
            s = stem(word)
            if s in strong and s not in have_words:
                issues.append(f"Stronger wording than the original, '{word}': {line}")
                flagged.add(s)

    if job.strip():
        wanted = {}
        for word in words(job):
            if len(word) > 1 and word not in STOP:
                wanted.setdefault(stem(word), word)
        for line in lines:
            for word in words(line):
                s = stem(word)
                if s in wanted and s not in have_words and s not in flagged:
                    issues.append(f"'{word}' comes from the job advert, not the original: {line}")
                    flagged.add(s)
        used = {stem(w) for w in words(tailored)}
        dropped = sorted(w for s, w in wanted.items() if s in have_words and s not in used)
        if dropped:
            notes.append("In both the original and the advert but not in the tailored version: " + ", ".join(dropped))

    for item in keep or []:
        needle = plain(item).strip()
        if needle not in plain(original):
            issues.append(f"--keep '{item}' is not in the original as written; copy it exactly.")
        elif needle not in plain(tailored):
            issues.append(f"'{item}' is in the original but not in the tailored version (changed title or employer?)")

    return list(dict.fromkeys(issues)), notes


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description="List what a tailored resume adds to the original.")
    parser.add_argument("original")
    parser.add_argument("tailored")
    parser.add_argument("--job", help="the job advert, saved as a text file")
    parser.add_argument("--keep", action="append", default=[], help="a job title or employer that must appear unchanged")
    args = parser.parse_args(argv)
    original, tailored = read(args.original), read(args.tailored)
    if len(words(original)) < 20:
        stop_run(f"Found hardly any text in {args.original}. If it is a scan or uses text boxes, save its text as .txt.")
    if len(words(tailored)) < 20:
        stop_run(f"Found hardly any text in {args.tailored}, so there is nothing to compare.")
    issues, notes = check(original, tailored, read(args.job) if args.job else "", args.keep)
    print(f"{len(issues)} to check" if issues else "Nothing new found")
    for issue in issues:
        print(f"- {issue}")
    for note in notes:
        print(f"Note: {note}")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
