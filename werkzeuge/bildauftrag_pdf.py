# Aufruf: python3 werkzeuge/bildauftrag_pdf.py <liste.json> <ausgabe.pdf> (höchstens 10 Bilder pro Liste, ein PDF = eine ZIP-Datei)
import json, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont('DV', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DVB', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))

src, out = sys.argv[1], sys.argv[2]
items = json.load(open(src))
import os
ZIPNAME = os.path.splitext(os.path.basename(out))[0] + '.zip'
BATCH = len(items)

h1 = ParagraphStyle('h1', fontName='DVB', fontSize=16, leading=20, spaceAfter=8)
h2 = ParagraphStyle('h2', fontName='DVB', fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=4)
b = ParagraphStyle('b', fontName='DV', fontSize=9.5, leading=13, spaceAfter=4)
li = ParagraphStyle('li', parent=b, leftIndent=12, bulletIndent=2)
pr = ParagraphStyle('pr', parent=b, leftIndent=10)

ids = [i['id'] for i in items]
nb = (len(items) + BATCH - 1) // BATCH
story = [
    Paragraph('Image generation job: game assets', h1),
    Paragraph(f'{len(items)} images, IDs listed below. Result: one ZIP file named {ZIPNAME}.', b),
    Paragraph('Instructions for the assistant (please follow exactly)', h2),
]
rules = [
    'Work through the entries <b>strictly one image at a time, in the order listed</b>. Generate exactly ONE image per reply, never two.',
    'Every ID is a <b>different subject</b>. Never repeat or re-use an earlier image, never produce duplicates or variations of a previous entry.',
    'After each image reply with only one line: "&lt;ID&gt; done, next: &lt;next ID&gt;". Then wait. When the user writes "next" (or anything else), '
    'generate the next entry.',
    'All people are <b>fictional</b>. Do not make anyone resemble a real actor, celebrity or other real person.',
    'People: photorealistic, natural light, shallow depth of field, suburban Virginia (USA) in November 2018, '
    'ordinary clothing of that time. Icons/avatars: clean flat graphics. Documents/objects: realistic photo unless stated otherwise.',
    '<b>No text, captions, logos or watermarks</b> in any image unless the entry explicitly gives the text to show. '
    'No name labels on portraits.',
    'Use the format given in each entry (square 1024x1024, landscape 1536x1024 or portrait 1024x1536).',
    'Name each image file exactly <b>&lt;ID&gt;.png</b> (for example B007.png).',
    '<b>The user must not see descriptions of the images.</b> Do not describe, summarize or comment on any image, and do not repeat the prompt.',
    f'When all entries are done, put all images into <b>one ZIP file named {ZIPNAME}</b>, with exactly one file per ID, and offer it for download. Reply only with the download link.',
    'If an image is refused or a usage limit is reached, write only "&lt;ID&gt; skipped" or "Limit reached, continue from &lt;ID&gt;". '
    'When the user later writes "continue from &lt;ID&gt;", resume there.',
    '<b>Consistency:</b> if an entry says "same person as ..." (an earlier ID or a reference image the user uploaded '
    'with this PDF), use that image as the visual reference and keep face, age, hair, build and skin tone identical. '
    'Only pose, clothing, setting and expression may change as described.',
    'Do not ask questions unless something is impossible. Keep every reply to one line.',
]
for r in rules:
    story.append(Paragraph(r, li, bulletText='•'))

for n in range(nb):
    batch = items[n * BATCH:(n + 1) * BATCH]
    story.append(Paragraph('Entries', h2))
    for it in batch:
        story.append(KeepTogether([
            Paragraph(f'<b>{it["id"]}</b>  ·  {it["format"]}  ·  {it["style"]}', b),
            Paragraph(it['prompt'].replace('&', '&amp;').replace('<', '&lt;'), pr),
            *([Paragraph('<b>Same person as:</b> ' + it['referenz'], pr)] if it.get('referenz') else []),
            Spacer(1, 3),
        ]))

SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm,
                  bottomMargin=16 * mm, title='Bildauftrag').build(story)
print('ok', len(items), nb)
