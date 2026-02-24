import logging
from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image as RLImage,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from sqlalchemy.orm import Session

from app.config import settings
from app.models.damage import Damage
from app.models.vehicle import Vehicle
from app.services.inspection_service import get_inspection
from app.services.upload_service import get_images_for_inspection

logger = logging.getLogger(__name__)


def generate_report(db: Session, inspection_id: int) -> str:
    inspection = get_inspection(db, inspection_id)
    if not inspection:
        raise ValueError(f"Inspection {inspection_id} not found")

    vehicle = db.query(Vehicle).filter(Vehicle.id == inspection.vehicle_id).first()
    damages = db.query(Damage).filter(Damage.inspection_id == inspection_id).all()
    images = get_images_for_inspection(db, inspection_id)

    report_dir = Path(settings.REPORTS_DIR)
    report_dir.mkdir(parents=True, exist_ok=True)
    report_path = str(
        report_dir / f"inspection_{inspection_id}_{datetime.utcnow():%Y%m%d_%H%M%S}.pdf"
    )

    doc = SimpleDocTemplate(report_path, pagesize=letter)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "Title2", parent=styles["Title"], fontSize=20, spaceAfter=20
    )
    heading_style = ParagraphStyle(
        "Heading", parent=styles["Heading2"], spaceAfter=10
    )

    elements = []

    elements.append(Paragraph("Vehicle Damage Inspection Report", title_style))
    elements.append(Spacer(1, 12))

    vehicle_name = vehicle.name if vehicle else "Unknown"
    plate = vehicle.plate_number if vehicle else "N/A"
    vehicle_info = [
        ["Vehicle:", vehicle_name],
        ["Plate Number:", plate],
        ["Inspector:", inspection.inspector_name or "N/A"],
        ["Date:", inspection.created_at.strftime("%Y-%m-%d %H:%M")],
        ["Status:", inspection.status],
    ]
    t = Table(vehicle_info, colWidths=[1.5 * inch, 4 * inch])
    t.setStyle(
        TableStyle([
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ])
    )
    elements.append(t)
    elements.append(Spacer(1, 20))

    elements.append(Paragraph("Damage Summary", heading_style))
    new_damages = [d for d in damages if d.is_new]
    existing_damages = [d for d in damages if not d.is_new]

    summary_data = [
        ["Total Damages Found:", str(len(damages))],
        ["New Damages:", str(len(new_damages))],
        ["Pre-existing Damages:", str(len(existing_damages))],
    ]
    t = Table(summary_data, colWidths=[2 * inch, 2 * inch])
    t.setStyle(
        TableStyle([
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ])
    )
    elements.append(t)
    elements.append(Spacer(1, 20))

    if damages:
        elements.append(Paragraph("Damage Details", heading_style))
        table_data = [["#", "Type", "Severity", "New?", "Confidence", "Location"]]
        for i, d in enumerate(damages, 1):
            table_data.append([
                str(i),
                d.damage_type,
                d.severity,
                "YES" if d.is_new else "No",
                f"{d.confidence:.0%}",
                d.location_description,
            ])
        t = Table(
            table_data,
            colWidths=[0.4 * inch, 1.2 * inch, 0.9 * inch, 0.6 * inch, 0.9 * inch, 1.5 * inch],
        )
        t.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.Color(0.95, 0.95, 0.95)]),
            ])
        )
        elements.append(t)
        elements.append(Spacer(1, 20))

    for img in images:
        if img.annotated_path and Path(img.annotated_path).exists():
            elements.append(Paragraph(f"Annotated: {img.angle} view", heading_style))
            try:
                elements.append(RLImage(img.annotated_path, width=5 * inch, height=3.5 * inch))
                elements.append(Spacer(1, 12))
            except Exception as e:
                logger.warning("Could not add image %s: %s", img.annotated_path, e)

    doc.build(elements)
    return report_path
