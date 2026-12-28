from __future__ import annotations

import uuid
from datetime import datetime, timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image as RLImage
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session

from app.db.models.analysis import Analysis
from app.db.models.face_artifact import FaceArtifact
from app.db.models.frame_score import FrameScore
from app.db.models.media import MediaAsset
from app.db.models.region_finding import RegionFinding
from app.db.models.report import ForensicReport
from app.services.metadata_service import build_metadata_response
from app.services.storage_service import storage_service
from app.utils.disclaimers import STANDARD_DISCLAIMER
from app.utils.score_bands import band_meta


def build_report_summary(db: Session, analysis: Analysis) -> dict:
    media = db.query(MediaAsset).filter(MediaAsset.id == analysis.media_id).first()
    regions = db.query(RegionFinding).filter(RegionFinding.analysis_id == analysis.id).all()
    faces = db.query(FaceArtifact).filter(FaceArtifact.analysis_id == analysis.id).all()
    frames = (
        db.query(FrameScore)
        .filter(FrameScore.analysis_id == analysis.id)
        .order_by(FrameScore.frame_index.asc())
        .all()
    )
    bm = band_meta(analysis.likelihood_band)
    meta = build_metadata_response(analysis, media)
    flagged_frames = [f for f in frames if f.flagged]

    return {
        "analysis_id": analysis.id,
        "title": analysis.title,
        "media_type": analysis.media_type,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "manipulation_likelihood": analysis.manipulation_likelihood,
            "confidence_interval_95": [analysis.ci_low, analysis.ci_high],
            "likelihood_band": analysis.likelihood_band,
            "likelihood_band_label": bm["label"],
            "model_disagreement": analysis.model_disagreement,
            "disagreement_index": analysis.disagreement_index,
            "runtime_mode": analysis.runtime_mode,
            "processing_ms": analysis.processing_ms,
            "narrative": meta.get("summary_narrative", ""),
        },
        "media_metadata": meta,
        "model_breakdown": analysis.model_breakdown or {},
        "suspicious_regions": [
            {
                "label": r.label,
                "artifact_type": r.artifact_type,
                "score": r.score,
                "bbox": [r.x, r.y, r.width, r.height],
                "frame_index": r.frame_index,
                "timestamp_sec": r.timestamp_sec,
                "explanation": r.explanation,
            }
            for r in regions
        ],
        "faces": [
            {
                "face_index": f.face_index,
                "manipulation_score": f.manipulation_score,
                "symmetry_score": f.symmetry_score,
                "sharpness_ratio": f.sharpness_ratio,
                "color_mismatch_score": f.color_mismatch_score,
                "blink_anomaly_flag": f.blink_anomaly_flag,
                "landmark_drift": f.landmark_drift,
                "notes": f.notes,
            }
            for f in faces
        ],
        "timeline_summary": (
            {
                "sampled_frames": len(frames),
                "flagged_frames": len(flagged_frames),
                "peak_score": max((f.score for f in frames), default=0.0),
                "peak_timestamp_sec": max(frames, key=lambda x: x.score).timestamp_sec if frames else 0.0,
            }
            if frames
            else None
        ),
        "limitations": meta.get("limitations", []),
        "disclaimer": STANDARD_DISCLAIMER,
    }


def render_report_pdf(db: Session, report: ForensicReport, include_heatmaps: bool = True) -> str:
    analysis = db.query(Analysis).filter(Analysis.id == report.analysis_id).first()
    summary = report.summary_json or (build_report_summary(db, analysis) if analysis else {})
    rel_key = f"reports/{report.id}.pdf"
    pdf_path = storage_service.get_full_path(rel_key)
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        leftMargin=0.6 * inch,
        rightMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("DTTitle", parent=styles["Title"], textColor=colors.HexColor("#131c18"), fontSize=18)
    h2 = ParagraphStyle("DTH2", parent=styles["Heading2"], textColor=colors.HexColor("#0f766e"), spaceBefore=12, spaceAfter=6)
    body = ParagraphStyle("DTBody", parent=styles["Normal"], fontSize=9.5, leading=13, textColor=colors.HexColor("#2c332f"))
    warn_style = ParagraphStyle(
        "DTWarn",
        parent=styles["Normal"],
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#78350f"),
        backColor=colors.HexColor("#fef8e7"),
        borderPadding=6,
    )

    story = [
        Paragraph("DeepTrace AI — Probabilistic Forensic Analysis Report", title_style),
        Paragraph(f"<b>Report:</b> {report.title} &nbsp;|&nbsp; <b>ID:</b> {report.id} &nbsp;|&nbsp; <b>Generated:</b> {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}", body),
        Spacer(1, 8),
        Paragraph(f"<b>RESPONSIBLE AI NOTICE:</b> {STANDARD_DISCLAIMER}", warn_style),
        Spacer(1, 10),
    ]

    s = summary.get("summary", {})
    score_pct = f"{(s.get('manipulation_likelihood') or 0) * 100:.1f}%"
    ci = s.get("confidence_interval_95") or [0, 0]
    ci_str = f"{(ci[0] or 0) * 100:.1f}% – {(ci[1] or 0) * 100:.1f}%"
    story.append(Paragraph("Executive Probabilistic Summary", h2))
    summary_table = Table(
        [
            ["Likelihood Estimate", score_pct, "Indicator Band", s.get("likelihood_band_label", "Inconclusive")],
            ["95% Confidence Interval", ci_str, "Model Disagreement", str(s.get("model_disagreement", "low")).title()],
            ["Media Type", str(summary.get("media_type", "")).upper(), "Runtime Mode", str(s.get("runtime_mode", ""))],
        ],
        colWidths=[1.6 * inch, 1.7 * inch, 1.6 * inch, 2.2 * inch],
    )
    summary_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("PADDING", (0, 0), (-1, -1), 6),
        ])
    )
    story.append(summary_table)
    if s.get("narrative"):
        story.append(Spacer(1, 6))
        story.append(Paragraph(s["narrative"], body))

    # Model breakdown
    story.append(Paragraph("Model Ensemble Breakdown", h2))
    rows = [["Detector", "Score", "Weight", "Notes"]]
    for _, info in (summary.get("model_breakdown") or {}).items():
        rows.append([
            info.get("display_name", info.get("model", "")),
            f"{(info.get('score') or 0) * 100:.1f}%",
            f"{(info.get('weight') or 0) * 100:.0f}%",
            Paragraph(str(info.get("calibration_note", "")), body),
        ])
    mt = Table(rows, colWidths=[1.8 * inch, 0.7 * inch, 0.7 * inch, 3.9 * inch])
    mt.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#131c18")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 5),
        ])
    )
    story.append(mt)

    # Embedded heatmap visuals if available
    if include_heatmaps and analysis and analysis.artifacts_dir:
        orig_name = (analysis.artifact_files or {}).get("original")
        fused_name = (analysis.artifact_files or {}).get("fused_overlay")
        imgs_row = []
        for fname in (orig_name, fused_name):
            if fname:
                p = storage_service.get_full_path(f"{analysis.artifacts_dir}/{fname}")
                if p.exists():
                    imgs_row.append(RLImage(str(p), width=3.3 * inch, height=2.2 * inch, kind="proportional"))
        if imgs_row:
            story.append(Paragraph("Visual Evidence (Original vs. Fused Anomaly Overlay)", h2))
            img_tbl = Table([imgs_row], colWidths=[3.5 * inch] * len(imgs_row))
            story.append(img_tbl)

    # Suspicious regions
    regions = summary.get("suspicious_regions") or []
    if regions:
        story.append(Paragraph("Flagged Suspicious Regions", h2))
        r_rows = [["Region", "Artifact Type", "Score", "Explanation"]]
        for r in regions[:8]:
            r_rows.append([
                r.get("label", ""),
                r.get("artifact_type", "").replace("_", " "),
                f"{(r.get('score') or 0) * 100:.1f}%",
                Paragraph(str(r.get("explanation", "")), body),
            ])
        rt = Table(r_rows, colWidths=[1.5 * inch, 1.4 * inch, 0.7 * inch, 3.5 * inch])
        rt.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 5),
            ])
        )
        story.append(rt)

    # Limitations
    limitations = summary.get("limitations") or []
    if limitations:
        story.append(Paragraph("Known Limitations & Interpretation Guidance", h2))
        for item in limitations:
            story.append(Paragraph(f"• {item}", body))

    doc.build(story)
    report.pdf_path = rel_key
    db.commit()
    db.refresh(report)
    return rel_key


def create_forensic_report(
    db: Session,
    owner_id: str,
    analysis: Analysis,
    title: str | None = None,
    include_heatmaps: bool = True,
) -> ForensicReport:
    summary = build_report_summary(db, analysis)
    report = ForensicReport(
        id=f"rpt_{uuid.uuid4().hex[:12]}",
        owner_id=owner_id,
        analysis_id=analysis.id,
        title=(title or f"Forensic Report — {analysis.title}").strip()[:255],
        summary_json=summary,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    render_report_pdf(db, report, include_heatmaps=include_heatmaps)
    return report
