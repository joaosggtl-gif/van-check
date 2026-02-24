from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.api.v1 import compare, dashboard, inspections, reports, upload, vehicles
from app.config import settings
from app.db.base import Base
from app.db.session import engine

BASE_DIR = Path(__file__).resolve().parent.parent


def create_app() -> FastAPI:
    application = FastAPI(title=settings.APP_NAME, debug=settings.DEBUG)

    Base.metadata.create_all(bind=engine)

    for d in [settings.UPLOAD_DIR, settings.ANNOTATED_DIR, settings.REPORTS_DIR, "data/db"]:
        Path(d).mkdir(parents=True, exist_ok=True)

    application.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
    application.mount("/data", StaticFiles(directory=str(BASE_DIR / "data")), name="data")

    application.include_router(vehicles.router, prefix="/api/v1")
    application.include_router(inspections.router, prefix="/api/v1")
    application.include_router(upload.router, prefix="/api/v1")
    application.include_router(compare.router, prefix="/api/v1")
    application.include_router(reports.router, prefix="/api/v1")
    application.include_router(dashboard.router, prefix="/api/v1")

    templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
    application.state.templates = templates

    @application.get("/")
    async def index(request: Request):
        return templates.TemplateResponse("index.html", {"request": request})

    @application.get("/vehicles/{vehicle_id}")
    async def vehicle_detail_page(request: Request, vehicle_id: int):
        return templates.TemplateResponse(
            "vehicle_detail.html", {"request": request, "vehicle_id": vehicle_id}
        )

    @application.get("/inspections/{inspection_id}/view")
    async def inspection_detail_page(request: Request, inspection_id: int):
        return templates.TemplateResponse(
            "inspection_detail.html",
            {"request": request, "inspection_id": inspection_id},
        )

    @application.get("/inspections/{inspection_id}/comparison")
    async def comparison_page(request: Request, inspection_id: int):
        return templates.TemplateResponse(
            "comparison.html",
            {"request": request, "inspection_id": inspection_id},
        )

    @application.get("/upload/{vehicle_id}")
    async def upload_page(request: Request, vehicle_id: int):
        return templates.TemplateResponse(
            "upload.html", {"request": request, "vehicle_id": vehicle_id}
        )

    return application


app = create_app()
