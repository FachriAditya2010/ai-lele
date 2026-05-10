from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(256), nullable=False)
    display_name: Mapped[str] = mapped_column(String(120), default="Peternak")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    batches: Mapped[list[Batch]] = relationship(back_populates="owner")


class Batch(Base):
    """Satu kolam / siklus budidaya."""

    __tablename__ = "batches"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    initial_bibit: Mapped[int] = mapped_column(Integer, nullable=False)
    current_alive: Mapped[int] = mapped_column(Integer, nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    target_harvest_kg: Mapped[float] = mapped_column(Float, default=0.0)
    fingerling_cost: Mapped[float] = mapped_column(Float, default=0.0)
    operational_monthly: Mapped[float] = mapped_column(Float, default=0.0)
    sell_price_per_kg: Mapped[float] = mapped_column(Float, default=35000.0)
    feed_price_per_kg: Mapped[float] = mapped_column(Float, default=12000.0)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    owner: Mapped[User] = relationship(back_populates="batches")
    growth_points: Mapped[list[GrowthPoint]] = relationship(
        back_populates="batch", cascade="all, delete-orphan"
    )
    water_readings: Mapped[list[WaterReading]] = relationship(
        back_populates="batch", cascade="all, delete-orphan"
    )


class GrowthPoint(Base):
    __tablename__ = "growth_points"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    batch_id: Mapped[int] = mapped_column(ForeignKey("batches.id"), nullable=False)
    recorded_at: Mapped[date] = mapped_column(Date, nullable=False)
    avg_weight_g: Mapped[float] = mapped_column(Float, nullable=False)
    cumulative_feed_kg: Mapped[float] = mapped_column(Float, default=0.0)

    batch: Mapped[Batch] = relationship(back_populates="growth_points")


class WaterReading(Base):
    __tablename__ = "water_readings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    batch_id: Mapped[int] = mapped_column(ForeignKey("batches.id"), nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    ph: Mapped[float] = mapped_column(Float, nullable=False)
    temperature_c: Mapped[float] = mapped_column(Float, nullable=False)
    ammonia_mg_l: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)  # aman, warning, bahaya

    batch: Mapped[Batch] = relationship(back_populates="water_readings")
