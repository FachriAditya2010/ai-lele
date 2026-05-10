"""Proyeksi omzet, profit, ROI, BEP."""

from __future__ import annotations

import streamlit as st

from src.database import get_db_session
from src.profit import (
    break_even_kg,
    profit as profit_fn,
    project_harvest_revenue,
    roi_pct,
    total_cost_estimate,
)
from src.queries import latest_growth, load_batch
from src.shell import render_sidebar, setup_app


def main():
    setup_app("Profit Prediction", "💰")
    uid = st.session_state["user_id"]
    batch_id = render_sidebar(uid)
    if batch_id is None:
        return

    with get_db_session() as session:
        batch = load_batch(session, uid, batch_id)
        if not batch:
            st.error("Kolam tidak ditemukan.")
            return
        g = latest_growth(batch)
        avg_w = float(g.avg_weight_g) if g else 0.0
        alive = batch.current_alive
        harvest_kg_default = (
            round(alive * (avg_w / 1000.0), 1) if avg_w else batch.target_harvest_kg
        )

    st.title("Profit Prediction")
    st.caption("Model sederhana untuk estimasi omzet, profit, ROI, dan titik impas (BEP).")

    c1, c2 = st.columns(2)
    with c1:
        harvest_kg = st.number_input(
            "Estimasi panen (kg)", min_value=0.0, value=float(harvest_kg_default), step=50.0
        )
        price = st.number_input(
            "Harga jual / kg (Rp)", min_value=0.0, value=float(batch.sell_price_per_kg), step=500.0
        )
    with c2:
        fingerling = st.number_input(
            "Biaya bibit (Rp)", min_value=0.0, value=float(batch.fingerling_cost), step=100_000.0
        )
        feed_total = st.number_input(
            "Total biaya pakan siklus (Rp)", min_value=0.0, value=85_000_000.0, step=500_000.0
        )
        ops_months = st.number_input("Lama budidaya (bulan)", min_value=1, value=4, step=1)
        ops_monthly = st.number_input(
            "Operasional / bulan (Rp)",
            min_value=0.0,
            value=float(batch.operational_monthly),
            step=100_000.0,
        )

    ops_total = ops_monthly * ops_months
    total_cost = total_cost_estimate(fingerling, feed_total, ops_total)
    omzet = project_harvest_revenue(harvest_kg, price)
    prof = profit_fn(omzet, total_cost)
    invest = fingerling + ops_total * 0.5 + feed_total * 0.3
    roi = roi_pct(prof, invest if invest > 0 else total_cost)

    var_per_kg = (feed_total / harvest_kg) if harvest_kg > 0 else 0.0
    bep = break_even_kg(fingerling + ops_total * 0.4, price, var_per_kg * 0.7)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Omzet perkiraan", f"Rp {omzet:,.0f}".replace(",", "."))
    m2.metric("Profit perkiraan", f"Rp {prof:,.0f}".replace(",", "."))
    m3.metric("ROI (kasar)", f"{roi}%" if roi is not None else "—")
    m4.metric("BEP (kg)", f"{bep}" if bep is not None else "—")

    st.divider()
    st.caption(
        "Catatan: ROI memakai perkiraan investasi campuran; sesuaikan dengan pembukuan riil. "
        "BEP memakai biaya tetap kasar dan margin kontribusi per kg."
    )


main()
