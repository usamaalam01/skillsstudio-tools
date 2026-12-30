# Listing Pack for Etsy Sellers (free)

Turn your product notes into titles, descriptions, tags and materials in one spreadsheet.

## What you get
- A spreadsheet with a title, description, up to 13 tags and materials for each product
- A check against Etsy's title, tag and material limits
- A check for words your notes don't support, such as "organic", "handmade", "vintage" or "solid gold", and for health and brand words
- A list of products it held back and why, and details you still need to add

Etsy has no spreadsheet import for new listings. You copy each row into Shop Manager, or use a third-party bulk tool, which may want different column names.

## Install
**Claude Code**
```
/plugin marketplace add usamaalam01/skillsstudio-tools
/plugin install etsy-listing-pack@skillsstudio-tools
```
**Claude app:** download [etsy-listing-pack-1.0.0.skill](https://github.com/usamaalam01/skillsstudio-tools/raw/main/etsy-listing-pack-1.0.0.skill) and upload it in your skill settings. Skills need code execution to be enabled.

## Use it
Attach your product list, or describe the products, and ask: "Write Etsy listings for these."

## Good to know
The check is a Python script (3.8 or later) that runs where Claude runs and sends nothing anywhere. The limits were read from Etsy's published pages in December 2026 and may change. The word lists are short and are not a trademark search or a policy review, so read every listing before you publish it.

"Etsy" is a trademark of Etsy, Inc. This product is not made, endorsed or certified by Etsy.
