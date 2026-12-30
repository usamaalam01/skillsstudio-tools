---
name: etsy-listing-pack
description: Write Etsy titles, descriptions, tags and materials for one product or a whole product list, save them as a spreadsheet, and check them against Etsy's length and character limits and the seller's own notes. Use this whenever someone wants Etsy listings written, rewritten, improved or checked, asks for Etsy tags or titles, or has products to list on Etsy, even for a single item.
---

# Write Etsy listings

The seller is responsible for every word: a wrong material or a health claim can get a listing removed, a shop suspended or a buyer hurt. So the listings describe what the seller actually told you, in words a buyer would search for.

## Before writing

You need the product list: names and notes, with price and quantity if they have them. Any form will do. Save it as `products.csv` with an `sku` column (make up `P01`, `P02` and so on if there are none), `price` and `quantity` columns under those names if known, and the seller's notes unchanged in the other columns, so the check can compare against them. Put quotes round any value that contains a comma, here and in `listings.csv`.

## Writing each listing

- **Title:** what the item is, then the one or two details a buyer would search for. Under 15 words and at most 140 characters. Each of `% : & +` only once, no emoji or currency signs.
- **Tags:** 13, each at most 20 characters, using only letters, numbers, spaces, hyphens and apostrophes. Use phrases a buyer would type, and vary them rather than repeating one word.
- **Description:** what it is, size and material, then anything the buyer must know, such as flaws, what isn't included or that it is a digital file.
- **Materials:** only those in the notes; letters, numbers and spaces.

Say only what the notes support. Don't invent sizes, care instructions, shipping times, safety or features. Plated is not solid, PU is not leather, and a printed wood effect is not wood. Leave out health claims even when customers make them.

**Hold back a listing, and say why, when writing it would be the wrong thing:**
- ready-made goods the seller only repackages or resells, which Etsy does not allow outside craft supplies and vintage
- "vintage" items less than 20 years old (offer to list it without that word, if Etsy allows the item at all)
- designs built on someone else's characters, brand, artwork or lyrics, even with the name left out
- items that could hurt someone, such as amber teething necklaces, or baby toys with unknown paint

## Save and check

Save `listings.csv` (UTF-8) with the columns `SKU, TITLE, DESCRIPTION, TAGS, MATERIALS, PRICE, QUANTITY`, tags and materials separated by commas. Then run the check. The script is in this skill's `scripts/` folder and needs only Python 3.8 or later; run it from the folder that holds the files, giving the full path to the script (use `python3` or `py` if `python` isn't found):

```
python scripts/check_listings.py listings.csv --source products.csv
```

Fix everything under FIX. Read each line under CHECK: change the wording if the notes don't support it, keep it if they do. Run it again after changes. If you can't run scripts, check the limits by hand and say that you did.

## Hand over

Give them `listings.csv`, then:
- **Held back:** each product without a listing and why.
- **To check or add:** missing sizes or options, claims to confirm, and safety or labelling rules that may apply where they sell.
- **Uploading:** Etsy has no spreadsheet import for new listings. They copy each row into Shop Manager, or use a third-party bulk tool, which may want different column names. Photos, category, who made it, when it was made and shipping are still to be filled in.
