"""Seed the database with sample data for development."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.vehicle import Vehicle


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        if db.query(Vehicle).count() > 0:
            print("Database already has data, skipping seed.")
            return

        vehicles = [
            Vehicle(
                name="Van #1",
                plate_number="ABC-1234",
                make="Ford",
                model="Transit",
                year=2022,
            ),
            Vehicle(
                name="Van #2",
                plate_number="XYZ-5678",
                make="Mercedes",
                model="Sprinter",
                year=2023,
            ),
            Vehicle(
                name="Truck #1",
                plate_number="DEF-9012",
                make="Chevrolet",
                model="Express",
                year=2021,
            ),
        ]

        for v in vehicles:
            db.add(v)

        db.commit()
        print(f"Seeded {len(vehicles)} vehicles.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
