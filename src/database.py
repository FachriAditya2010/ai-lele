from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from src.models import Base, Batch, GrowthPoint, User, WaterReading

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DB_PATH = DATA_DIR / "leleai.db"

_engine = None
_SessionLocal = None


def get_engine():
    global _engine
    if _engine is None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        _engine = create_engine(
            f"sqlite:///{DB_PATH}",
            connect_args={"check_same_thread": False},
            echo=False,
        )
    return _engine


def get_session_factory():
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(bind=get_engine(), expire_on_commit=False)
    return _SessionLocal


def init_db() -> None:
    Base.metadata.create_all(bind=get_engine())
    SessionLocal = get_session_factory()
    with SessionLocal() as session:
        if session.scalar(select(User).where(User.username == "demo")):
            return
        from werkzeug.security import generate_password_hash

        user = User(
            username="demo",
            password_hash=generate_password_hash("demo123"),
            display_name="Demo Peternak",
        )
        session.add(user)
        session.flush()

        batch = Batch(
            user_id=user.id,
            name="Kolam Utama — Siklus A",
            initial_bibit=12_000,
            current_alive=10_800,
            start_date=date.today() - timedelta(days=75),
            target_harvest_kg=2400.0,
            fingerling_cost=18_000_000.0,
            operational_monthly=4_500_000.0,
            sell_price_per_kg=35_000.0,
            feed_price_per_kg=12_000.0,
            notes="Data contoh untuk demonstrasi LeleAI SmartFarm.",
        )
        session.add(batch)
        session.flush()

        # Dummy growth curve (berat rata-rata gram, kumulatif pakan)
        weights = [2, 5, 12, 28, 55, 95, 140, 190, 245, 310, 380, 450]
        base = batch.start_date
        feed_acc = 0.0
        for i, w in enumerate(weights):
            d = base + timedelta(days=i * 7)
            daily_feed_est = (batch.current_alive * w / 1000) * 0.035 * 7
            feed_acc += max(daily_feed_est, 50)
            session.add(
                GrowthPoint(
                    batch_id=batch.id,
                    recorded_at=d,
                    avg_weight_g=float(w),
                    cumulative_feed_kg=round(feed_acc, 1),
                )
            )

        session.add(
            WaterReading(
                batch_id=batch.id,
                recorded_at=datetime.utcnow() - timedelta(hours=5),
                ph=7.2,
                temperature_c=28.5,
                ammonia_mg_l=0.4,
                status="aman",
            )
        )
        session.commit()


def get_db_session() -> Session:
    return get_session_factory()()
