from __future__ import annotations

from datetime import datetime
from pathlib import Path

import fpdf
from fpdf import FPDF


def _register_font(pdf: FPDF) -> str:
    """Gunakan DejaVu bila ada (Unicode Indonesia); fallback Helvetica."""
    font_dir = Path(fpdf.__file__).resolve().parent / "font"
    path = font_dir / "DejaVuSans.ttf"
    if path.is_file():
        pdf.add_font("DejaVu", "", str(path))
        return "DejaVu"
    return "Helvetica"


class PDF(FPDF):
    body_font: str = "Helvetica"

    def header(self):
        self.set_font(self.body_font, "B", 14)
        self.cell(0, 10, "LeleAI SmartFarm — Laporan", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def footer(self):
        self.set_y(-15)
        self.set_font(self.body_font, "I", 8)
        self.cell(
            0,
            10,
            f"Dicetak {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            align="C",
            new_x="LMARGIN",
            new_y="NEXT",
        )


def build_summary_pdf(title: str, lines: list[tuple[str, str]]) -> bytes:
    pdf = PDF()
    pdf.body_font = _register_font(pdf)
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_font(pdf.body_font, size=11)
    pdf.multi_cell(0, 8, title)
    pdf.ln(4)
    pdf.set_font(pdf.body_font, size=10)
    for label, value in lines:
        pdf.set_font(pdf.body_font, "B", 10)
        pdf.cell(60, 8, f"{label}:", new_x="RIGHT", new_y="TOP")
        pdf.set_font(pdf.body_font, "", 10)
        pdf.multi_cell(0, 8, str(value))
    out = pdf.output(dest="S")
    return out if isinstance(out, (bytes, bytearray)) else out.encode("latin-1")
