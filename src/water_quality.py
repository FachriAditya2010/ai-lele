"""Klasifikasi kualitas air sederhana untuk budidaya lele (nilai orientasi)."""


def assess_water(ph: float, temperature_c: float, ammonia_mg_l: float) -> tuple[str, list[str]]:
    """
    Mengembalikan (status, alasan[]) dengan status ∈ {'aman', 'warning', 'bahaya'}.
    Amonia diasumsikan TAN (Total Ammonia Nitrogen) mg/L.
    """
    reasons: list[str] = []
    worst = 0  # 0 aman, 1 warning, 2 bahaya

    if ph < 6.0 or ph > 9.0:
        worst = max(worst, 2)
        reasons.append("pH ekstrem untuk lele (ideal ~6,5–8,5).")
    elif ph < 6.5 or ph > 8.5:
        worst = max(worst, 1)
        reasons.append("pH di luar zona nyaman.")

    if temperature_c < 20 or temperature_c > 34:
        worst = max(worst, 2)
        reasons.append("Suhu berisiko stres/mortalitas (optimal ~24–32°C).")
    elif temperature_c < 22 or temperature_c > 32:
        worst = max(worst, 1)
        reasons.append("Suhu perlu dipantau lebih dekat.")

    if ammonia_mg_l > 3.0:
        worst = max(worst, 2)
        reasons.append("Amonia tinggi — segera aerasi/penggantian air.")
    elif ammonia_mg_l > 1.0:
        worst = max(worst, 1)
        reasons.append("Amonia mulai mengkhawatirkan.")

    status = "aman" if worst == 0 else "warning" if worst == 1 else "bahaya"
    if not reasons:
        reasons.append("Parameter dalam rentang operasional yang wajar.")
    return status, reasons
