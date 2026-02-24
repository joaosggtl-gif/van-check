from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services import inspection_service, report_service

router = APIRouter(tags=["reports"])


@router.post("/inspections/{inspection_id}/report")
def generate_report(inspection_id: int, db: Session = Depends(get_db)):
    inspection = inspection_service.get_inspection(db, inspection_id)
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")

    report_path = report_service.generate_report(db, inspection_id)
    return {"detail": "Report generated", "path": report_path}


@router.get("/inspections/{inspection_id}/report/download")
def download_report(inspection_id: int, db: Session = Depends(get_db)):
    inspection = inspection_service.get_inspection(db, inspection_id)
    if not inspection:
        raise HTTPException(status_code=404, detail="Inspection not found")

    report_path = report_service.generate_report(db, inspection_id)
    if not Path(report_path).exists():
        raise HTTPException(status_code=404, detail="Report not found")

    return FileResponse(
        report_path,
        media_type="application/pdf",
        filename=f"inspection_{inspection_id}_report.pdf",
    )
