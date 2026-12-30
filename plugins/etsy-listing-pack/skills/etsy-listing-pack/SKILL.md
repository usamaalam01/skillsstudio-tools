---
name: etsy-listing-pack
description: Write Etsy titles, descriptions, tags and materials for one product or a whole product list, save them as a spreadsheet, within Etsy's length and character limits and limited to what the seller's notes say. Use this whenever someone wants Etsy listings written, rewritten, improved or checked, asks for Etsy tags or titles, or has products to list on Etsy, even for a single item.
---

# Write Etsy listings

The seller is responsible for every word: a wrong material or a health claim can get a listing removed, a shop suspended or a buyer hurt. So the listings describe what the seller actually told you, in words a buyer would search for.

## Before writing

You need the product list: names and notes, with price and quantity if they have them. Any form will do. Give each product an SKU (`P01`, `P02` and so on if there are none).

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

Save `listings.csv` (UTF-8) with the columns `SKU, TITLE, DESCRIPTION, TAGS, MATERIALS, PRICE, QUANTITY`, tags and materials separated by commas. Put quotes round any value that contains a comma.

Then go through the saved file, one listing at a time. If you can run code, count with it rather than by eye.

- **Limits:** title at most 140 characters, each of `% : & +` once; at most 13 tags, each at most 20 characters, none repeated.
- **Against the notes:** every material and every claim, such as organic, handmade, vintage, solid, sterling or waterproof, is in that product's notes.
- **Plated and faux:** read every tag on its own, since a buyer sees it that way. A tag saying gold or silver about a plated item also says plated, and one saying leather about PU also says vegan or faux.
- **Risky words:** no health claims and no one else's brand or character names.
- **Figures:** price and quantity are as given.

## Hand over

Give them `listings.csv`, then:
- **Held back:** each product without a listing and why.
- **To check or add:** missing sizes or options, claims to confirm, and safety or labelling rules that may apply where they sell.
- **Uploading:** Etsy has no spreadsheet import for new listings. They copy each row into Shop Manager, or use a third-party bulk tool, which may want different column names. Photos, category, who made it, when it was made and shipping are still to be filled in.
