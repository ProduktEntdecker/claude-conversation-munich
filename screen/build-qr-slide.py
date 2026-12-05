#!/usr/bin/env python3
"""Build the screen slide that sends guests to the table sheet.

    python3 screen/build-qr-slide.py

Writes qr-slide.svg and qr-slide.png next to this file. Needs qrencode and
rsvg-convert (brew install qrencode librsvg).

qrencode is asked for no quiet zone (-m 0) and the slide puts four modules of
white around the code itself, so the card carries the margin a scanner needs.
The code was decoded back from the rendered PNG before it shipped, full size
and at a third of it.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

URL = "https://produktentdecker.github.io/claude-conversation-munich/"
TYPED = "produktentdecker.github.io/claude-conversation-munich"
HERE = Path(__file__).resolve().parent

if URL != "https://" + TYPED + "/":
    sys.exit("ABORT the scanned and the typed address differ")

with tempfile.TemporaryDirectory() as tmp:
    raw = Path(tmp) / "qr.svg"
    subprocess.run(
        ["qrencode", "-t", "SVG", "-o", str(raw), "-l", "M", "-m", "0", URL],
        check=True,
    )
    svg = raw.read_text(encoding="utf-8")

m = re.search(r'viewBox="0 0 (\d+) (\d+)"', svg)
if not m or m.group(1) != m.group(2):
    sys.exit("ABORT could not read a square viewBox from qrencode")
modules = int(m.group(1))

# qrencode emits one <rect> per dark module inside nested groups, so take
# everything from the QRcode group to the end of the document rather than
# matching a closing tag.
if '<g id="QRcode">' not in svg or svg.count("</svg>") != 1:
    sys.exit("ABORT qrencode output is not shaped as expected")
qr_body = svg[svg.index('<g id="QRcode">'):svg.rindex("</svg>")].strip()
if not qr_body.endswith("</g>"):
    sys.exit("ABORT the QR group is not closed")
if qr_body.count("<rect") < 100:
    sys.exit("ABORT too few modules: %d" % qr_body.count("<rect"))

QR_PX = 594.0
quiet = round(QR_PX / modules * 4)
card = QR_PX + 2 * quiet
card_x = 1920 - 140 - card
# Sits above centre so the typed address can run across the full width
# underneath it instead of disappearing behind the card.
card_y = 140.0
qr_x = card_x + quiet
qr_y = card_y + quiet

SANS = "Helvetica Neue, Helvetica, Arial, sans-serif"
MONO = "Menlo, Consolas, monospace"

slide = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080"
     viewBox="0 0 1920 1080" font-family="{SANS}">
  <rect width="1920" height="1080" fill="#1a1a17"/>

  <text x="140" y="318" fill="#d97757" font-size="27" font-weight="600"
        letter-spacing="4.5">CLAUDE CONVERSATION &#183; TUESDAY 8 DECEMBER</text>

  <text x="140" y="440" fill="#f5f1e8" font-size="88" font-weight="700"
        letter-spacing="-1.5">Open your</text>
  <text x="140" y="542" fill="#f5f1e8" font-size="88" font-weight="700"
        letter-spacing="-1.5">table sheet</text>

  <text x="140" y="638" fill="#b8b2a3" font-size="35">The person who arrived last
  at your table</text>
  <text x="140" y="686" fill="#b8b2a3" font-size="35">opens it, once, for the
  whole table.</text>

  <rect x="140" y="760" width="92" height="3" fill="#cc785c"/>

  <text x="140" y="832" fill="#8f8a7d" font-size="24">No app and no sign-in. Any
  phone works.</text>

  <text x="140" y="936" fill="#d97757" font-size="24" font-weight="600"
        letter-spacing="3">NO SCANNER? TYPE THIS</text>
  <text x="140" y="996" fill="#f5f1e8" font-size="31"
        font-family="{MONO}">{TYPED}</text>

  <rect x="{card_x}" y="{card_y}" width="{card}" height="{card}" rx="18"
        fill="#ffffff"/>
  <svg x="{qr_x}" y="{qr_y}" width="{QR_PX}" height="{QR_PX}"
       viewBox="0 0 {modules} {modules}">
    {qr_body}
  </svg>
</svg>
"""

(HERE / "qr-slide.svg").write_text(slide, encoding="utf-8")
subprocess.run(
    ["rsvg-convert", "-w", "1920", "-h", "1080",
     "-o", str(HERE / "qr-slide.png"), str(HERE / "qr-slide.svg")],
    check=True,
)
print("modules %d, quiet zone %dpx, card %.0fpx, png %d bytes"
      % (modules, quiet, card, (HERE / "qr-slide.png").stat().st_size))
