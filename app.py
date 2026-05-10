"""LeleAI SmartFarm — entrypoint. Jalankan: streamlit run app.py"""

from __future__ import annotations

import pandas as pd
import streamlit as st
st.set_page_config(
    page_title="LeleAI SmartFarm",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items=None
)

hide_streamlit_style = """
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
</style>
"""

st.markdown(hide_streamlit_style, unsafe_allow_html=True)
from src.charts import growth_chart
from src.database import get_db_session
from src.queries import estimate_biomass_kg, latest_growth, load_batch, survival_rate_pct
from src.shell import render_sidebar, setup_app


def main():
    setup_app("Dashboard", "🐟")
    uid = st.session_state["user_id"]
    batch_id = render_sidebar(uid)
    if batch_id is None:
        st.info("Silakan buat data kolam di menu **Pengaturan**.")
        return

    with get_db_session() as session:
        batch = load_batch(session, uid, batch_id)
        if not batch:
            st.error("Kolam tidak ditemukan.")
            return
        name = batch.name
        initial_bibit = batch.initial_bibit
        alive = batch.current_alive
        target_kg = batch.target_harvest_kg
        surv = survival_rate_pct(batch)
        g_last = latest_growth(batch)
        avg_w = g_last.avg_weight_g if g_last else 0.0
        biomass = round(alive * (avg_w / 1000.0), 2)
        growth_rows = sorted(
            [{"recorded_at": g.recorded_at, "avg_weight_g": g.avg_weight_g} for g in batch.growth_points],
            key=lambda x: x["recorded_at"],
        )

    st.markdown(
        f"""
        <div class="hero-wrap">
          <div class="hero">
            <p class="hero-kicker">Ringkasan operasional</p>
            <h1>{name}</h1>
            <p class="hero-sub">Pantau populasi, supervivorship, biomassa, dan tren pertumbuhan secara real-time.</p>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total bibit awal", f"{initial_bibit:,}".replace(",", "."))
    with c2:
        st.metric("Ikan hidup (est.)", f"{alive:,}".replace(",", "."))
    with c3:
        st.metric("Survival rate", f"{surv}%")
    with c4:
        st.metric("Estimasi biomassa", f"{biomass:.1f} kg".replace(".", ","))

    c5, c6 = st.columns(2)
    with c5:
        st.metric("Estimasi panen (target)", f"{target_kg:,.0f} kg".replace(",", "."))
    with c6:
        st.metric("Berat rata-rata terakhir", f"{avg_w:.0f} g/ekor" if avg_w else "—")

    st.divider()
    if len(growth_rows) < 2:
        st.warning("Data pertumbuhan belum cukup untuk grafik.")
    else:
        df = pd.DataFrame(growth_rows)
        st.plotly_chart(growth_chart(df), use_container_width=True)


if __name__ == "__main__":
    main()
