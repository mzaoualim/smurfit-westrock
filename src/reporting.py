from __future__ import annotations

import json
from datetime import datetime
from io import BytesIO
from typing import Any, Dict
from zipfile import ZIP_DEFLATED, ZipFile

import pandas as pd


def build_audit_trail(
    *,
    dataset_source: str,
    n_rows: int,
    columns: list[str],
    scoring_version: str,
    params: Dict[str, Any],
) -> Dict[str, Any]:
    """Create a lightweight audit trail payload.

    In public sector contexts, reproducibility and traceability matter.
    This JSON can be stored with the export file to support audit/review.
    """

    return {
        "generated_at_utc": datetime.utcnow().isoformat(timespec="seconds") + "Z",
        "dataset_source": dataset_source,
        "rows": int(n_rows),
        "columns": list(columns),
        "scoring_version": scoring_version,
        "parameters": params,
    }


def audit_trail_to_bytes(payload: Dict[str, Any]) -> bytes:
    return json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


def make_zip_bytes(files: Dict[str, bytes]) -> bytes:
    """Create a ZIP archive in-memory.

    Args:
        files: mapping of filename -> file bytes

    Returns:
        ZIP bytes suitable for st.download_button.
    """

    buffer = BytesIO()
    with ZipFile(buffer, mode="w", compression=ZIP_DEFLATED) as zf:
        for name, content in (files or {}).items():
            if not name:
                continue
            zf.writestr(str(name), content if content is not None else b"")
    buffer.seek(0)
    return buffer.read()


def make_pdf_kpi_summary(title: str, kpis: Dict[str, Any], locale: str = "fr_qc") -> bytes:
    """Generate a small PDF KPI summary (optional) for executive sharing."""
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.units import inch
        from reportlab.pdfgen import canvas
    except Exception:
        # If reportlab is not installed, return empty.
        return b""

    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)

    width, height = letter
    x = 0.75 * inch
    y = height - 0.9 * inch

    c.setFont("Helvetica-Bold", 16)
    c.drawString(x, y, title)

    y -= 0.4 * inch
    c.setFont("Helvetica", 10)
    generated_lbl = "Généré le" if locale != "en" else "Generated"
    c.drawString(x, y, f"{generated_lbl}: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

    y -= 0.35 * inch
    c.setFont("Helvetica-Bold", 12)
    c.drawString(x, y, "Indicateurs clés" if locale != "en" else "Key indicators")

    y -= 0.25 * inch
    c.setFont("Helvetica", 11)

    for k, v in kpis.items():
        if y < 1.0 * inch:
            c.showPage()
            y = height - 1.0 * inch
            c.setFont("Helvetica", 11)
        c.drawString(x, y, f"• {k}: {v}")
        y -= 0.22 * inch

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer.read()


def make_pdf_briefing_note(
    *,
    locale: str,
    title: str,
    subtitle: str,
    as_of: str,
    kpis: Dict[str, Any],
    top_actions: list[tuple[str, int]] | None = None,
    plan_30_60_90: list[tuple[str, list[str]]] | None = None,
    disclaimer: str | None = None,
) -> bytes:
    """Generate a 'note de service / briefing note' PDF for interview demos.

    The content is intentionally short and executive-friendly.
    """

    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.units import inch
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfgen import canvas
    except Exception:
        return b""

    def wrap_text(txt: str, max_width: float, font_name: str, font_size: int) -> list[str]:
        words = txt.split()
        lines: list[str] = []
        cur: list[str] = []
        for w in words:
            candidate = " ".join(cur + [w])
            if pdfmetrics.stringWidth(candidate, font_name, font_size) <= max_width:
                cur.append(w)
            else:
                if cur:
                    lines.append(" ".join(cur))
                cur = [w]
        if cur:
            lines.append(" ".join(cur))
        return lines or [""]

    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    margin_x = 0.75 * inch
    y = height - 0.85 * inch
    max_w = width - 2 * margin_x

    # Header
    c.setFont("Helvetica-Bold", 16)
    c.drawString(margin_x, y, title)
    y -= 0.35 * inch
    c.setFont("Helvetica", 11)
    for line in wrap_text(subtitle, max_w, "Helvetica", 11):
        c.drawString(margin_x, y, line)
        y -= 0.2 * inch

    y -= 0.05 * inch
    c.setFont("Helvetica", 9)
    c.drawString(margin_x, y, as_of)
    y -= 0.35 * inch

    # KPI block
    c.setFont("Helvetica-Bold", 12)
    c.drawString(margin_x, y, "Indicateurs clés" if locale != "en" else "Key indicators")
    y -= 0.25 * inch
    c.setFont("Helvetica", 11)

    for k, v in kpis.items():
        if y < 1.2 * inch:
            c.showPage()
            y = height - 0.9 * inch
            c.setFont("Helvetica", 11)
        line = f"• {k}: {v}"
        for wrapped in wrap_text(line, max_w, "Helvetica", 11):
            c.drawString(margin_x, y, wrapped)
            y -= 0.2 * inch

    # Top actions
    if top_actions:
        y -= 0.1 * inch
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin_x, y, "Actions suggérées (top)" if locale != "en" else "Suggested actions (top)")
        y -= 0.25 * inch
        c.setFont("Helvetica", 11)
        for action, cnt in top_actions:
            if y < 1.2 * inch:
                c.showPage()
                y = height - 0.9 * inch
                c.setFont("Helvetica", 11)
            line = f"• {action} — {cnt}"
            for wrapped in wrap_text(line, max_w, "Helvetica", 11):
                c.drawString(margin_x, y, wrapped)
                y -= 0.2 * inch

    # 30-60-90 plan
    if plan_30_60_90:
        y -= 0.1 * inch
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin_x, y, "Plan 30–60–90 jours" if locale != "en" else "30–60–90 day plan")
        y -= 0.25 * inch
        c.setFont("Helvetica", 11)
        for block_title, bullets in plan_30_60_90:
            if y < 1.4 * inch:
                c.showPage()
                y = height - 0.9 * inch
                c.setFont("Helvetica", 11)
            c.setFont("Helvetica-Bold", 11)
            c.drawString(margin_x, y, block_title)
            y -= 0.22 * inch
            c.setFont("Helvetica", 11)
            for b in bullets:
                for wrapped in wrap_text(f"• {b}", max_w, "Helvetica", 11):
                    c.drawString(margin_x + 0.15 * inch, y, wrapped)
                    y -= 0.2 * inch
            y -= 0.08 * inch

    # Disclaimer
    if disclaimer:
        y -= 0.05 * inch
        c.setFont("Helvetica", 9)
        for wrapped in wrap_text(disclaimer, max_w, "Helvetica", 9):
            if y < 0.9 * inch:
                c.showPage()
                y = height - 0.9 * inch
                c.setFont("Helvetica", 9)
            c.drawString(margin_x, y, wrapped)
            y -= 0.16 * inch

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer.read()
