import re

from docx import Document
from docx.shared import Pt, Cm

def create_docx(items, output_file):

    doc = Document()

    section = doc.sections[0]

    section.left_margin = Cm(2)
    section.right_margin = Cm(1.5)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)

    for item in items:

        item_type = item.get("type", "")
        text = item.get("text", "").strip()

        if not text:
            continue

        p = doc.add_paragraph()

        lines = text.split("\n")

        for i, line in enumerate(lines):

            run = p.add_run(line)

            run.font.name = "Times New Roman"

            if item_type == "item_heading":
                run.bold = True
                run.font.size = Pt(12)

            elif item_type == "main_heading":
                run.bold = True
                run.font.size = Pt(14)

            else:
                run.bold = False
                run.font.size = Pt(12)

            if i != len(lines) - 1:
                run.add_break()

        if item_type == "item_heading":

            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(4)

        elif item_type == "main_heading":

            p.paragraph_format.space_before = Pt(18)
            p.paragraph_format.space_after = Pt(10)

        else:

            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(6)

    doc.save(output_file)
