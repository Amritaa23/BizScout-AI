"""Database initialisation + first-run seed data."""
from pathlib import Path

from sqlalchemy import select

from .config import settings
from .database import SessionLocal, init_db
from .models import Business, User
from .services import csv_service
from .utils.security import hash_password

SAMPLE_CSV = Path(__file__).resolve().parents[2] / "dataset" / "sample_businesses.csv"
DEMO_EMAIL = "demo@bizscout.ai"
DEMO_PASSWORD = "Demo@12345"


def seed() -> None:
    init_db()
    with SessionLocal() as db:
        if not db.scalar(select(User).where(User.email == settings.ADMIN_EMAIL)):
            db.add(User(full_name="BizScout Admin", email=settings.ADMIN_EMAIL,
                        hashed_password=hash_password(settings.ADMIN_PASSWORD), role="admin"))
            db.commit()
        if settings.SEED_SAMPLE_DATA and csv_service.business_count(db) == 0 and SAMPLE_CSV.exists():
            csv_service.import_businesses(db, SAMPLE_CSV.read_bytes())
            demo = User(full_name="Demo Owner", email=DEMO_EMAIL,
                        hashed_password=hash_password(DEMO_PASSWORD), role="business")
            db.add(demo)
            db.flush()
            db.add(Business(
                owner_id=demo.id, name="GreenLeaf Organic Foods", industry="Food & Beverage",
                description="Organic snack and cold-pressed juice maker supplying cafes and stores.",
                products_offered="organic millet snacks, cold pressed juices, healthy granola",
                services_offered="private label food production",
                needs="eco-friendly food packaging pouches, bottles and labels, cold chain delivery logistics, "
                      "organic raw material grains and fruits",
                requirements="minimum 3 years operating, located in Karnataka",
                city="Bengaluru", state="Karnataka", country="India", business_size="small",
                years_operating=5, annual_revenue_lakhs=240, website="https://greenleaf.example.com",
                contact_email=DEMO_EMAIL, contact_phone="+91 90000 11111"))
            db.commit()


if __name__ == "__main__":
    seed()
    print("Database initialised.")
