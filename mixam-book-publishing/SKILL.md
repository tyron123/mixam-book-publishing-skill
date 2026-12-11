---
name: mixam-book-publishing
description: Prepare print-ready files for a hardcover or softcover book ordered from Mixam (mixam.com / mixam.co.uk). Use when the user wants to upload a book to Mixam, needs cover, spine and interior PDFs with correct bleed, quiet areas, page count and file names, or is turning an HTML/Chromium-built book into upload files. Covers separate front/back/spine files, bleed, margins, spine width, CMYK and font rules.
---

# Preparing a book for Mixam

Based on a real project: A4 portrait, adhesive casebound hardcover, 284 interior pages, 135 g/m² matt, white ribbon, white endpapers, gloss-laminated outer cover. Mixam's own template PDF is the authority; if the user's template differs from the numbers below, the template wins. Ask for it, and for a screenshot of the order's Artwork tab.

## Files to deliver (hardcover, separate-file route)
| File | Size | Notes |
|---|---|---|
| `frontcover.pdf` | trim + **20 mm bleed** all sides (A4: 250 x 337 mm) | |
| `backcover.pdf` | same | |
| `spine.pdf` | spine width x trim height (e.g. 21 x 297 mm) | Mixam flagged "bleed missing" on a spine without bleed. Either supply 20 mm extra top and bottom, or use the uploader's bleed tool (Automatic works well on solid colours) |
| interior PDF | trim + **3 mm bleed** (A4: 216 x 303 mm) | One file, all pages, page 1 = first right-hand page |

Mixam recognises the words front, back, spine, inner, last in file names. Number files if split (page1.pdf ...). Inside covers: check the Artwork tab; endpapers are chosen in the order (stock white = nothing to upload).
Set TrimBox/BleedBox in the PDFs (pypdf) so the trim is explicit.

## Quiet areas (keep text and key elements out of these)
- Covers (hardcover): top/bottom 5 mm; outer edge 5 mm; **spine-side edge 10-15 mm**.
- Interior: top/bottom/outer 5 mm; **binding edge 12 mm** (PUR/casebound). Our layout used 22 mm inside, 18 mm outside: comfortably safe.
- Hardcover wraps around the board: a 20 mm cover bleed is mandatory, a 3 mm one is not enough.

## Page count and spine
- Do not guess the spine. Fix the page count first, enter it in Mixam's price calculator and read the spine width it shows (284 and 288 pages -> 21 mm; 300 -> 22 mm in the project). Rebuild the spine file with that width (`--spine-mm 21` in make_covers.py).
- Mixam's docs did not state a page-count multiple. Keep a multiple of 4 anyway; use ruled "notes" pages at the end to fill up.
- The interior must not contain the cover. Page 1 is a right-hand (odd) page.

## Colour, fonts, images
- Mixam converts to CMYK itself. Saturated yellows/oranges and bright greens dull a little. Prefer slightly deeper gold (e.g. #EBA91C instead of #F5B71C), dark greens and browns convert well. A soft proof is not possible without their profile; the user may not be able to order a test copy, so choose safe colours.
- All fonts must be embedded (Chromium/Playwright does this; check `pdffonts`). Files with missing fonts are rejected.
- Images 300 dpi ideal, below 100 dpi looks pixelated. Compute dpi = pixels / (mm / 25.4). A 1300 px image is fine at about 150 mm width (about 220 dpi) but not full-bleed across 250 mm.
- Do not print a barcode for a private edition.

## Workflow that worked
1. Build the interior (HTML -> Playwright `page.pdf` at trim + 3 mm, then set TrimBox). All sizes in mm; mirror margins by odd/even page.
2. Build covers as separate HTML pages at 250 x 337 mm with an inner 210 x 297 "trim" box at left/top 20 mm; render each with Playwright, set TrimBox at 20 mm inset.
3. Spine text reads top to bottom (German/English convention): `writing-mode: vertical-rl`.
4. Verify: `pdfinfo` page sizes, `pdffonts`, render a flat preview (back | spine | front, crop to trim) and look at it.
5. Tell the user to order the proof in Mixam and check page order before confirming (orders cannot change after confirming).

## Pitfalls
- Playwright PDFs are RGB with embedded fonts (fine for Mixam, which converts).
- Bash tool calls stop after 300 s: render in separate calls.
- Re-check TOC / "page x" cross-references after any change in page count; build them from data, never by hand.
- `scripts/make_covers.py` is a standalone generator for front cover, back cover (framed image + blurb) and spine at the correct sizes with TrimBox set. Run `python3 scripts/make_covers.py --help`. Needs `playwright` (with chromium) and `pypdf`. Treat it as a starting point and restyle freely.

## Upload fails or stalls? (learned the hard way)
Symptoms: the Mixam uploader "thinks", spins, then the file disappears; smaller batches fail too, one-by-one works for a few files and then stops. File size was NOT the cause (3 MB, no images).
Likely causes, both created by Chromium/Playwright PDFs:
1. **Variable fonts become Type 3 fonts.** Check with `pdffonts book.pdf` (column "type"). Fix: create static instances with fontTools (`scripts/make_static_fonts.py`), load them with `@font-face` (base64 data URIs) under the same family name, re-export. Result should list only `CID TrueType` (or TrueType/Type 1C), no `Type 3`.
2. **CSS gradients (e.g. repeating-linear-gradient for ruled lines) become hundreds of PDF shading patterns.** Check with `grep -c -a "/PatternType" book.pdf`. Fix: draw lines as plain elements with `border-bottom` inside an `overflow:hidden` box.
Outcome in the original project: after applying both fixes to the interior PDF it uploaded normally (reported by the user). The covers were not re-uploaded, so the cover-side effect is untested. Both fixes were the only changes made, which makes them the probable cause, though not proven.
After changing fonts, re-check every page for overflow (static instances can have slightly different widths than the variable font at the same size).
If it still fails, split the interior into a few numbered files (page001-072.pdf ...) or ask Mixam support, and give them the `pdffonts` output.
