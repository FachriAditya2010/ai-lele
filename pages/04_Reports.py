"""Ekspor laporan PDF."""

from __future__ import annotations

import streamlit as st

from src.database import get_db_session
from src.pdf_export import build_summary_pdf
from src.queries import estimate_biomass_kg, latest_growth, load_batch, survival_rate_pct
from src.shell import render_sidebar, setup_app


def main():
    setup_app("Reports", "📄")
    uid = st.session_state["user_id"]
    batch_id = render_sidebar(uid)
    if batch_id is None:
        return

    with get_db_session() as session:
        batch = load_batch(session, uid, batch_id)
        if not batch:
            st.error("Kolam tidak ditemukan.")
            return
        surv = survival_rate_pct(batch)
        bio = estimate_biomass_kg(batch)
        g = latest_growth(batch)
        avg_w = g.avg_weight_g if g else 0.0
        last_water = sorted(batch.water_readings, key=lambda w: w.recorded_at, reverse=True)[:1]
        wtxt = (
            f"pH {last_water[0].ph}, {last_water[0].temperature_c}°C, status {last_water[0].status}"
            if last_water
            else "Belum ada data"
        )

    st.title("Reports")
    st.caption("Ringkasan operasional siap cetak untuk tim atau investor.")

    lines = [
        ("Kolam", batch.name),
        ("Bibit awal", str(batch.initial_bibit)),
        ("Ikan hidup (est.)", str(batch.current_alive)),
        ("Survival rate", f"{surv}%"),
        ("Estimasi biomassa (kg)", str(bio)),
        ("Berat rata-rata (g)", f"{avg_w:.1f}"),
        ("Target panen (kg)", str(batch.target_harvest_kg)),
        ("Kualitas air terakhir", wtxt),
    ]

    for title, val in lines:
        st.markdown(f"**{title}:** {val}")

    pdf_bytes = build_summary_pdf(f"Ringkasan — {batch.name}", lines)
    st.download_button(
        label="Unduh PDF",
        data=pdf_bytes,
        file_name="leleai_laporan.pdf",
        mime="application/pdf",
        type="primary",
        use_container_width=True,
    )


main()
