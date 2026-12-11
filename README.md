# Mixam book publishing: a Claude skill

A [Claude skill](https://claude.com) that helps you turn a finished manuscript into print-ready files for a hardcover book ordered from [Mixam](https://mixam.com): correct bleed, quiet areas, separate front cover / back cover / spine files, spine width, page count and colour/font checks.

It was written during a real project, a 288-page A4 hardcover family cookbook, so the numbers are real, but **always check them against the template PDF in your own Mixam order**.

## What is in here
- `mixam-book-publishing/SKILL.md`: the skill itself (instructions and checklists)
- `mixam-book-publishing/scripts/make_covers.py`: standalone cover/spine generator (Playwright + pypdf)
- `mixam-book-publishing/scripts/make_static_fonts.py`: variable font -> static TrueType (avoids Type 3 fonts)

## Install in Claude.ai
1. Zip the `mixam-book-publishing` folder (the folder itself, containing `SKILL.md`).
2. Claude.ai > Settings > Capabilities > Skills > upload the zip.
3. Enable it, then ask for example: "Prepare my book for Mixam. A4 hardcover, 280 pages."

For Claude Code, copy the folder into your skills directory.

## Use the script on its own
```bash
pip install playwright pypdf pillow && playwright install chromium
python3 mixam-book-publishing/scripts/make_covers.py --title "My Book" --subtitle "Recipes" \
  --author "Jane Doe" --spine-mm 21 --image collage.png --blurb "Back cover text." --out covers
```
The spine width comes from Mixam's price calculator for your final page count.

## Disclaimer
Not affiliated with Mixam. Specifications can change; verify with Mixam's current template.

## License
MIT, see `LICENSE`.
