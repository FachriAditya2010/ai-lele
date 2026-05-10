"""Kalkulator pakan harian & estimasi FCR."""

from __future__ import annotations

import streamlit as st

from src.database import get_db_session
from src.feed_calculator import daily_feed_kg, estimate_fcr, feed_cost_daily
from src.queries import latest_growth, load_batch
from src.shell import render_sidebar, setup_app


def main():
    setup_app("Feed Calculator", "📊")
    uid = st.session_state["user_id"]
    batch_id = render_sidebar(uid)
    if batch_id is None:
        return

    with get_db_session() as session:
        batch = load_batch(session, uid, batch_id)
        if not batch:
            st.error("Kolam tidak ditemukan.")
            return
        alive = batch.current_alive
        g = latest_growth(batch)
        avg_w = float(g.avg_weight_g) if g else 0.0
        cum_feed = float(g.cumulative_feed_kg) if g else 0.0
        feed_price = batch.feed_price_per_kg

    st.title("Feed Calculator")
    st.caption("Hitung kebutuhan pakan harian, FCR perkiraan, dan biaya pakan.")

    rate = st.slider("Feeding rate (% biomassa / hari)", 1.0, 6.0, 3.5, 0.1)
    avg_input = st.number_input(
        "Berat rata-rata ikan (g/ekor)", min_value=0.0, value=max(avg_w, 1.0), step=1.0
    )
    count = st.number_input("Jumlah ikan hidup", min_value=0, value=int(alive), step=100)

    d_feed = daily_feed_kg(int(count), float(avg_input), feeding_rate_pct=float(rate))
    cost = feed_cost_daily(d_feed, feed_price)

    m1, m2, m3 = st.columns(3)
    m1.metric("Kebutuhan pakan harian", f"{d_feed} kg")
    m2.metric("Estimasi biaya pakan / hari", f"Rp {cost:,.0f}".replace(",", "."))
    m3.metric("Harga pakan / kg", f"Rp {feed_price:,.0f}".replace(",", "."))

    st.divider()
    st.subheader("Estimasi FCR (siklus)")
    initial_weight_g = st.number_input(
        "Berat awal rata-rata (g) — stoking", min_value=0.1, value=2.0, step=0.5
    )
    initial_total = count * (initial_weight_g / 1000.0)
    current_total = count * (avg_input / 1000.0)
    cum_input = st.number_input(
        "Total pakan terpakai kumulatif (kg)", min_value=0.0, value=max(cum_feed, 0.0), step=10.0
    )
    fcr = estimate_fcr(cum_input, initial_total, current_total)
    if fcr is None:
        st.info("FCR membutuhkan kenaikan biomassa positif.")
    else:
        st.success(f"FCR perkiraan: **{fcr}** (makin kecil makin efisien)")


main()
