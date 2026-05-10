"""Perhitungan pakan harian dan FCR perkiraan."""


def daily_feed_kg(
    fish_count: int,
    avg_weight_g: float,
    feeding_rate_pct: float = 3.5,
) -> float:
    """Kebutuhan pakan (kg/hari) = biomassa kg × feeding_rate_pct / 100."""
    biomass_kg = fish_count * (avg_weight_g / 1000.0)
    return round(biomass_kg * (feeding_rate_pct / 100.0), 2)


def estimate_fcr(cumulative_feed_kg: float, initial_total_weight_kg: float, current_total_weight_kg: float) -> float | None:
    """FCR = pakan / kenaikan biomassa. None jika tidak ada kenaikan."""
    gain = current_total_weight_kg - initial_total_weight_kg
    if gain <= 0:
        return None
    return round(cumulative_feed_kg / gain, 2)


def feed_cost_daily(daily_feed_kg: float, price_per_kg_feed: float) -> float:
    return round(daily_feed_kg * price_per_kg_feed, 0)
