"""Proyeksi omzet, profit, ROI, dan titik impas sederhana."""


def project_harvest_revenue(harvest_kg: float, price_per_kg: float) -> float:
    return round(harvest_kg * price_per_kg, 0)


def total_cost_estimate(
    fingerling_cost: float,
    feed_cost_total: float,
    operational_total: float,
) -> float:
    return fingerling_cost + feed_cost_total + operational_total


def profit(omzet: float, total_cost: float) -> float:
    return round(omzet - total_cost, 0)


def roi_pct(profit_value: float, investment: float) -> float | None:
    if investment <= 0:
        return None
    return round((profit_value / investment) * 100, 2)


def break_even_kg(fixed_costs: float, price_per_kg: float, variable_cost_per_kg: float) -> float | None:
    """
    BEP (kg) = fixed / (harga jual per kg - biaya variabel per kg).
    variable_cost_per_kg bisa diisi estimasi biaya pakan per kg ikan.
    """
    margin = price_per_kg - variable_cost_per_kg
    if margin <= 0:
        return None
    return round(fixed_costs / margin, 1)
