from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from src.models import Batch, GrowthPoint, User


def get_user_batches(session: Session, user_id: int) -> list[Batch]:
    return list(
        session.scalars(
            select(Batch)
            .where(Batch.user_id == user_id)
            .options(
                selectinload(Batch.growth_points),
                selectinload(Batch.water_readings),
            )
            .order_by(Batch.id)
        )
    )


def get_user(session: Session, user_id: int) -> User | None:
    return session.get(User, user_id)


def load_batch(session: Session, user_id: int, batch_id: int) -> Batch | None:
    return session.scalar(
        select(Batch)
        .where(Batch.id == batch_id, Batch.user_id == user_id)
        .options(
            selectinload(Batch.growth_points),
            selectinload(Batch.water_readings),
        )
    )


def latest_growth(batch: Batch) -> GrowthPoint | None:
    if not batch.growth_points:
        return None
    return max(batch.growth_points, key=lambda g: g.recorded_at)


def survival_rate_pct(batch: Batch) -> float:
    if batch.initial_bibit <= 0:
        return 0.0
    return round(100.0 * batch.current_alive / batch.initial_bibit, 2)


def estimate_biomass_kg(batch: Batch) -> float:
    g = latest_growth(batch)
    if not g:
        return 0.0
    return round(batch.current_alive * (g.avg_weight_g / 1000.0), 2)
