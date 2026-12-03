# Aufruf: python3 werkzeuge/bildauftrag_pdf.py <liste.json> <ausgabe.pdf> [bilder_pro_zip]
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
BATCH = int(sys.argv[3]) if len(sys.argv) > 3 else 8

h1 = ParagraphStyle('h1', fontName='DVB', fontSize=16, leading=20, spaceAfter=8)
h2 = ParagraphStyle('h2', fontName='DVB', fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=4)
b = ParagraphStyle('b', fontName='DV', fontSize=9.5, leading=13, spaceAfter=4)
li = ParagraphStyle('li', parent=b, leftIndent=12, bulletIndent=2)
pr = ParagraphStyle('pr', parent=b, leftIndent=10)

ids = [i['id'] for i in items]
nb = (len(items) + BATCH - 1) // BATCH
story = [
    Paragraph('Image generation job: game assets', h1),
    Paragraph(f'{len(items)} images, IDs {ids[0]} to {ids[-1]}, split into {nb} batches of up to {BATCH}.', b),
    Paragraph('Instructions for the assistant (please follow exactly)', h2),
]
rules = [
    'Generate the images <b>one at a time, in ID order</b>, exactly as described in the entry. One image per step.',
    'All people are <b>fictional</b>. Do not make anyone resemble a real actor, celebrity or other real person.',
    'People: photorealistic, natural light, shallow depth of field, suburban Virginia (USA) in November 2018, '
    'ordinary clothing of that time. Icons/avatars: clean flat graphics. Documents/objects: realistic photo unless stated otherwise.',
    '<b>No text, captions, logos or watermarks</b> in any image unless the entry explicitly gives the text to show. '
    'No name labels on portraits.',
    'Use the format given in each entry (square 1024x1024, landscape 1536x1024 or portrait 1024x1536).',
    'Save each image with the file name <b>&lt;ID&gt;.png</b> (for example B007.png). Nothing else in the name.',
    '<b>The user must not see descriptions of the images.</b> After each image, reply with only one line: '
    '"&lt;ID&gt; done". Do not describe, summarize or comment on any image, and do not repeat the prompt.',
    f'After every batch of {BATCH} images, put that batch into one ZIP file named <b>bilder-teil-&lt;n&gt;.zip</b> '
    '(n = batch number) and offer it for download. If you cannot access the generated image files to zip them, '
    'say only "ZIP not possible, please download individually" and continue.',
    'If an image is refused or a usage limit is reached, write only "<ID> skipped" or "Limit reached, continue from <ID>". '
    'When the user later writes "continue from <ID>", resume there.',
    '<b>Consistency:</b> if an entry says "same person as ..." (an earlier ID in this job or a reference image the user uploaded '
    'with this PDF), use that image as the visual reference and keep face, age, hair, build and skin tone identical. '
    'Only pose, clothing, setting and expression may change as described.',
    'Do not ask questions unless something is impossible. Keep every reply to one line.',
]
for r in rules:
    story.append(Paragraph(r, li, bulletText='•'))

for n in range(nb):
    batch = items[n * BATCH:(n + 1) * BATCH]
    story.append(Paragraph(f'Batch {n + 1}: {batch[0]["id"]} to {batch[-1]["id"]}  (ZIP: bilder-teil-{n + 1}.zip)', h2))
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
