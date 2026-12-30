"""Check an Etsy listings spreadsheet against Etsy's text limits and against the seller's own notes.

    python check_listings.py listings.csv [--source products.csv]

listings.csv columns: SKU, TITLE, DESCRIPTION, TAGS (comma separated), MATERIALS, PRICE, QUANTITY.
--source is the seller's product list with an sku column; every other column is read as their notes.
Exit code 0 means nothing to fix, 1 means read the list, 2 means it could not run.

The limits come from Etsy's developer documentation and seller help pages (read December 2026) and may change.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import re
import sys
import unicodedata

TITLE_MAX, TAGS_MAX, TAG_LENGTH = 140, 13, 20
ONCE_ONLY = "%:&+"
SIGNS = "\u2122\u00a9\u00ae"   # trade mark, copyright, registered

# Claims a buyer relies on: flagged when the seller's notes don't use the word.
CLAIMS = ["solid", "sterling", "genuine", "real", "gold", "silver", "leather", "organic", "natural", "handmade",
          "non toxic", "nontoxic", "baby safe", "food safe", "skin safe", "dishwasher", "microwave", "waterproof",
          "hypoallergenic", "eco", "recycled", "sustainable", "vegan", "antique", "oak", "wooden", "wood",
          "cotton", "wool", "linen", "silk", "soy", "beeswax", "washable", "bpa free", "lead free", "nickel free"]
HEALTH = ["anxiety", "insomnia", "arthritis", "pain", "teething", "cure", "cures", "heal", "heals", "healing",
          "therapeutic", "relieve", "relieves", "antibacterial", "antiviral", "sleep aid", "stress relief", "eczema",
          "psoriasis", "acne", "migraine", "depression", "inflammation", "detox", "immune", "immunity"]
# A short reminder list, not a trade mark search.
BRANDS = ["disney", "harry potter", "marvel", "star wars", "pokemon", "lego", "barbie", "taylor swift", "stanley",
          "nike", "adidas", "gucci", "chanel", "hello kitty", "studio ghibli", "bluey", "peppa pig"]

_MAKING = r"(made|knitted|sewn|crocheted|poured|thrown|carved|forged|woven|printed|painted|drawn|lettered|embroidered)"
MADE_BY_SELLER = (r"\b(hand (made|knitted|knit|thrown|sewn|stitched|crocheted|forged|carved|woven|poured)|"
                  rf"{_MAKING} by (me|my)|i (make|made|knit|knitted|sew|crochet|pour))\b")
BOUGHT_IN = r"\b(wholesal\w*|resell\w*|re sell\w*|resale|ready made|drop ?ship\w*|imported)\b"
OVERFLOW = "more values than columns"   # set on a CSV row that was cut short


def stop_run(message: str):
    print(message)
    sys.exit(2)


def rows(path: str) -> list[dict]:
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            found = []
            for r in csv.DictReader(f):
                row = {k.strip().lower(): (v or "").strip() for k, v in r.items() if k is not None}
                if any(x.strip() for x in r.get(None) or []):
                    row[OVERFLOW] = "yes"
                found.append(row)
            return found
    except FileNotFoundError:
        stop_run(f"No such file: {path}")
    except UnicodeDecodeError:
        stop_run(f"{path} is not UTF-8 text. Save it as 'CSV UTF-8' and run again.")


def plain(text: str) -> str:
    return re.sub(r"[\s\-]+", " ", text.lower().replace("\u2019", "'"))


def mentions(term: str, text: str) -> bool:
    """True if the text uses the term, ignoring 'not solid gold' and the like."""
    return any(not re.search(r"\b(not|no)( \w+){0,2} $", text[: m.start()])
               for m in re.finditer(rf"\b{re.escape(term)}\b", text))


def title_char_ok(c: str) -> bool:
    kind = unicodedata.category(c)
    return kind[0] in "LP" or kind in ("Nd", "Sm", "Zs") or c in SIGNS


def tag_char_ok(c: str) -> bool:
    kind = unicodedata.category(c)
    return kind[0] == "L" or kind in ("Nd", "Zs") or c in "-'" + SIGNS


def material_char_ok(c: str) -> bool:
    kind = unicodedata.category(c)
    return kind[0] == "L" or kind in ("Nd", "Zs")


def bad_chars(text: str, ok) -> str:
    return " ".join(dict.fromkeys(c if c.isprintable() else repr(c) for c in text if not ok(c)))


def split(cell: str) -> list[str]:
    return [x.strip() for x in cell.split(",") if x.strip()]


def check_rules(row: dict) -> tuple[list, list]:
    """Etsy's limits. Returns (must fix, worth a look)."""
    fix, look = [], []
    title, tags = row.get("title", ""), split(row.get("tags", ""))
    if not title:
        fix.append("no title")
    if len(title) > TITLE_MAX:
        fix.append(f"title is {len(title)} characters, limit {TITLE_MAX}")
    if bad := bad_chars(title, title_char_ok):
        fix.append(f"title has characters Etsy rejects: {bad}")
    for c in ONCE_ONLY:
        if title.count(c) > 1:
            fix.append(f"title uses '{c}' {title.count(c)} times; Etsy allows it once")
    if len(title.split()) >= 15:
        look.append(f"title is {len(title.split())} words; Etsy suggests fewer than 15")
    if len(tags) > TAGS_MAX:
        fix.append(f"{len(tags)} tags, limit {TAGS_MAX}")
    elif len(tags) < TAGS_MAX:
        look.append(f"only {len(tags)} of {TAGS_MAX} tags used")
    seen = set()
    for tag in tags:
        if len(tag) > TAG_LENGTH:
            fix.append(f"tag '{tag}' is {len(tag)} characters, limit {TAG_LENGTH}")
        if bad := bad_chars(tag, tag_char_ok):
            fix.append(f"tag '{tag}' has characters Etsy rejects: {bad}")
        if plain(tag) in seen:
            fix.append(f"tag '{tag}' is repeated")
        seen.add(plain(tag))
    for material in split(row.get("materials", "")):
        if bad := bad_chars(material, material_char_ok):
            fix.append(f"material '{material}' has characters Etsy rejects: {bad}")
    if not row.get("description"):
        fix.append("no description")
    return fix, look


def check_claims(row: dict, notes: str) -> list[str]:
    """Wording to check against the seller's notes."""
    look = []
    short = [plain(row.get("title", ""))] + [plain(t) for t in split(row.get("tags", ""))] \
        + [plain(m) for m in split(row.get("materials", ""))]
    everything = " . ".join(short + [plain(row.get("description", ""))])
    notes = plain(notes)

    for term in HEALTH:
        if mentions(term, everything):
            look.append(f"health claim or health word '{term}': remove it unless it is plainly not a claim")
    for term in BRANDS:
        if mentions(term, everything):
            look.append(f"brand or franchise name '{term}': likely to break Etsy's intellectual property rules")

    if notes.strip():
        bought_in = re.search(BOUGHT_IN, notes)
        by_seller = not bought_in and re.search(MADE_BY_SELLER, notes)
        if bought_in:
            look.append(f"the notes say '{bought_in.group(0)}': Etsy items must be handmade, vintage or a craft supply")
        for material in split(row.get("materials", "")):
            parts = [w for w in plain(material).split() if len(w) > 2]
            if parts and not any(re.search(rf"\b{re.escape(w[:4])}", notes) for w in parts):
                look.append(f"material '{material}' is not in the seller's notes")
        for term in CLAIMS:
            if term == "handmade" and by_seller:
                continue
            if mentions(term, everything) and not re.search(rf"\b{re.escape(term)}", notes):
                look.append(f"'{term}' is not in the seller's notes")
        if re.search(r"\bplat(ed|ing)\b", notes):
            for metal in ("gold", "silver"):
                loose = [p for p in short if mentions(metal, p) and not re.search(r"plat|tone|vermeil|colou?r", p)]
                if loose:
                    look.append(f"plated item, but '{loose[0]}' says {metal} without 'plated'")
        if re.search(r"\b(vegan|faux|pu)\b", notes) and "leather" in notes:
            loose = [p for p in short if mentions("leather", p) and not re.search(r"\b(vegan|faux|pu)\b", p)]
            if loose:
                look.append(f"not real leather, but '{loose[0]}' says leather on its own")

    if mentions("vintage", everything):
        cutoff = datetime.date.today().year - 20
        years = [int(y) for y in re.findall(r"\b(19\d\d|20\d\d)(?=s?\b)", notes)]
        if not years:
            look.append("'vintage' with no year in the notes; Etsy requires the item to be at least 20 years old")
        elif min(years) > cutoff:
            look.append(f"'vintage', but the notes say {min(years)}; Etsy requires {cutoff} or earlier")
    return look


def check(listings: list[dict], source: list[dict] | None = None) -> tuple[list, list]:
    """Returns (must fix, worth a look), each line starting with the SKU."""
    fix, look = [], []
    if not listings:
        return ["the listings file has no rows"], []
    missing = [c for c in ("sku", "title", "description", "tags") if c not in listings[0]]
    if missing:
        return [f"the listings file has no column: {', '.join(missing)}"], []
    notes = {}
    if source is not None:
        if not source or "sku" not in source[0]:
            return ["the product list needs an 'sku' column"], []
        notes = {r.get("sku", ""): r for r in source}
        fix += [f"{r.get('sku', '')}: the product list row has {OVERFLOW} (a comma outside quotes?)"
                for r in source if OVERFLOW in r]
        for column in ("price", "quantity"):
            if column in source[0] and column not in listings[0]:
                fix.append(f"the listings file has no {column} column")

    seen = set()
    for row in listings:
        sku = row.get("sku", "")
        if OVERFLOW in row:
            fix.append(f"{sku}: the row has {OVERFLOW}; put quotes round text that contains commas")
        if sku in seen:
            fix.append(f"{sku}: SKU is used twice")
        seen.add(sku)
        must, maybe = check_rules(row)
        fix += [f"{sku}: {m}" for m in must]
        look += [f"{sku}: {m}" for m in maybe]
        product = notes.get(sku)
        if source is not None and product is None:
            fix.append(f"{sku}: not in the seller's product list")
        own = " . ".join(v for k, v in (product or {}).items() if k not in ("sku", "price", "quantity", OVERFLOW))
        look += [f"{sku}: {m}" for m in check_claims(row, own)]
        for column in ("price", "quantity"):
            if product and column in product and column in row and not same_number(product[column], row[column]):
                fix.append(f"{sku}: {column} is '{row[column]}', the product list says '{product[column]}'")
    for sku in notes:
        if sku not in seen:
            look.append(f"{sku}: in the product list but has no listing; tell the seller why")
    return fix, look


def same_number(a: str, b: str) -> bool:
    try:
        return float(re.sub(r"[^\d.]", "", a)) == float(re.sub(r"[^\d.]", "", b))
    except ValueError:
        return a == b


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description="Check Etsy listing text.")
    parser.add_argument("listings")
    parser.add_argument("--source", help="the seller's product list, a CSV with an sku column")
    args = parser.parse_args(argv)
    listings = rows(args.listings)
    fix, look = check(listings, rows(args.source) if args.source else None)
    print(f"{len(listings)} listings: {len(fix)} to fix, {len(look)} to check")
    for heading, items in (("FIX (Etsy would reject it, or it differs from the product list)", fix),
                           ("CHECK (read each one; some will be fine)", look)):
        if items:
            print(f"\n{heading}")
            for item in items:
                print(f"- {item}")
    return 1 if fix or look else 0


if __name__ == "__main__":
    sys.exit(main())
