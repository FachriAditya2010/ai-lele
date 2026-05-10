"""Monitoring kualitas air."""

from __future__ import annotations

from datetime import datetime

import streamlit as st

from src.database import get_db_session
from src.models import WaterReading
from src.queries import load_batch
from src.shell import render_sidebar, setup_app
from src.ui import pill_html
from src.water_quality import assess_water


def main():
    setup_app("Water Quality", "💧")
    uid = st.session_state["user_id"]
    batch_id = render_sidebar(uid)
    if batch_id is None:
        return

    st.title("Water Quality Monitoring")
    st.caption("Input parameter utama; sistem mengklasifikasikan status: aman, peringatan, atau bahaya.")

    col1, col2, col3 = st.columns(3)
    with col1:
        ph = st.number_input("pH", min_value=0.0, max_value=14.0, value=7.2, step=0.1)
    with col2:
        temp = st.number_input("Suhu (°C)", min_value=10.0, max_value=40.0, value=28.0, step=0.1)
    with col3:
        nh = st.number_input("Amonia TAN (mg/L)", min_value=0.0, value=0.5, step=0.05, format="%.2f")

    status, reasons = assess_water(ph, temp, nh)
    st.markdown(
        f"### Status: {pill_html(status)}",
        unsafe_allow_html=True,
    )
    for r in reasons:
        st.write(f"• {r}")

    if st.button("Simpan ke database", type="primary"):
        with get_db_session() as session:
            batch = load_batch(session, uid, batch_id)
            if not batch:
                st.error("Kolam tidak ditemukan.")
                return
            session.add(
                WaterReading(
                    batch_id=batch.id,
                    recorded_at=datetime.utcnow(),
                    ph=float(ph),
                    temperature_c=float(temp),
                    ammonia_mg_l=float(nh),
                    status=status,
                )
            )
            session.commit()
        st.success("Data kualitas air tersimpan.")

    st.divider()
    st.subheader("Riwayat terakhir")
    with get_db_session() as session:
        batch = load_batch(session, uid, batch_id)
        if not batch:
            return
        rows = sorted(batch.water_readings, key=lambda w: w.recorded_at, reverse=True)[:12]
    if not rows:
        st.info("Belum ada riwayat.")
    else:
        for w in rows:
            st.write(
                f"**{w.recorded_at.strftime('%Y-%m-%d %H:%M')}** — pH {w.ph}, "
                f"{w.temperature_c}°C, TAN {w.ammonia_mg_l} mg/L → **{w.status}**"
            )


main()
