"""Word document generation for Proof of Test."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from app.models import AppSettings, TestSession
from app.utils import cm_to_inches, safe_filename, timestamp_compact, timestamp_display, unique_versioned_path


RESULT_COLORS = {
    "PASS": RGBColor(34, 197, 94),
    "FAIL": RGBColor(239, 68, 68),
    "BLOCKED": RGBColor(245, 158, 11),
    "IN PROGRESS": RGBColor(107, 114, 128),
}


class DocumentBuilder:
    def __init__(self, settings: AppSettings) -> None:
        self.settings = settings

    def build(self, session: TestSession) -> Path:
        document = Document()
        self._configure_document(document)
        self._add_footer(document)
        self._add_title(document)
        self._add_metadata_table(document, session)
        self._add_section(document, "1. Test Objective", session.objective or "No objective entered.")
        self._add_section(document, "2. Test Context", self.settings.context_text)
        if self.settings.include_general_comment:
            self._add_section(document, "3. General Comment", session.general_comment or "No general comment entered.")
        self._add_screenshots(document, session)
        self._add_final_result(document, session.result)

        filename = (
            f"{safe_filename(session.test_id, 'TEST')}_"
            f"{safe_filename(session.test_name, 'Test_Session')}_"
            f"Proof_of_Test_{timestamp_compact()}.docx"
        )
        output_path = unique_versioned_path(session.output_folder / filename)
        document.save(output_path)
        return output_path

    def _configure_document(self, document: Document) -> None:
        section = document.sections[0]
        section.top_margin = Inches(0.65)
        section.bottom_margin = Inches(0.65)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)
        style = document.styles["Normal"]
        style.font.name = "Segoe UI"
        style.font.size = Pt(10)

    def _add_footer(self, document: Document) -> None:
        section = document.sections[0]
        footer = section.footer.paragraphs[0]
        footer.text = f"{self.settings.footer_text} | Page "
        self._add_page_number(footer)
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER

    def _add_page_number(self, paragraph) -> None:
        run = paragraph.add_run()
        fld_char_begin = OxmlElement("w:fldChar")
        fld_char_begin.set(qn("w:fldCharType"), "begin")
        instr_text = OxmlElement("w:instrText")
        instr_text.set(qn("xml:space"), "preserve")
        instr_text.text = "PAGE"
        fld_char_end = OxmlElement("w:fldChar")
        fld_char_end.set(qn("w:fldCharType"), "end")
        run._r.append(fld_char_begin)
        run._r.append(instr_text)
        run._r.append(fld_char_end)

    def _add_title(self, document: Document) -> None:
        paragraph = document.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run(self.settings.header_text)
        run.bold = True
        run.font.size = Pt(20)
        run.font.color.rgb = RGBColor(0, 59, 92)

    def _add_metadata_table(self, document: Document, session: TestSession) -> None:
        rows = [
            ("Project", session.project),
            ("Test ID", session.test_id),
            ("Test Name", session.test_name),
            ("Application", session.application),
            ("Tester", session.tester),
            ("Execution Date", timestamp_display(session.created_at)),
            ("Result", session.result),
        ]
        table = document.add_table(rows=0, cols=2)
        table.style = "Table Grid"
        for label, value in rows:
            cells = table.add_row().cells
            cells[0].text = f"{label}:"
            cells[1].text = value
            cells[0].paragraphs[0].runs[0].bold = True
            if label == "Result" and cells[1].paragraphs[0].runs:
                cells[1].paragraphs[0].runs[0].bold = True
                cells[1].paragraphs[0].runs[0].font.color.rgb = RESULT_COLORS.get(value, RGBColor(31, 41, 55))
        document.add_paragraph()

    def _add_section(self, document: Document, heading: str, body: str) -> None:
        paragraph = document.add_paragraph()
        run = paragraph.add_run(heading)
        run.bold = True
        run.font.size = Pt(13)
        run.font.color.rgb = RGBColor(0, 59, 92)
        document.add_paragraph(body)

    def _add_screenshots(self, document: Document, session: TestSession) -> None:
        self._add_section(document, "4. Captured Proof", "")
        if not session.screenshots:
            warning = document.add_paragraph()
            run = warning.add_run("No screenshots were captured for this session.")
            run.bold = True
            run.font.color.rgb = RGBColor(245, 158, 11)
            return

        max_width = Inches(cm_to_inches(self.settings.image_width_cm))
        for screenshot in sorted(session.screenshots, key=lambda item: (item.captured_at, item.sequence)):
            heading = document.add_paragraph()
            run = heading.add_run(f"Screenshot {screenshot.sequence:03d}")
            run.bold = True
            run.font.color.rgb = RGBColor(0, 59, 92)
            if self.settings.include_timestamps:
                document.add_paragraph(f"Captured at: {timestamp_display(screenshot.captured_at)}")
            image_path = Path(screenshot.full_path)
            if image_path.exists():
                image_para = document.add_paragraph()
                image_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                image_para.add_run().add_picture(str(image_path), width=max_width)
            else:
                document.add_paragraph(f"Warning: missing screenshot file skipped: {image_path}")

    def _add_final_result(self, document: Document, result: str) -> None:
        self._add_section(document, "5. Final Result", "")
        paragraph = document.add_paragraph()
        run = paragraph.add_run(result)
        run.bold = True
        run.font.size = Pt(14)
        run.font.color.rgb = RESULT_COLORS.get(result, RGBColor(31, 41, 55))
