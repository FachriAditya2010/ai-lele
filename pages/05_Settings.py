"""Pengaturan kolam dan parameter ekonomi."""

from __future__ import annotations

from datetime import date

import streamlit as st

from src.database import get_db_session
from src.models import Batch
from src.queries import get_user_batches, load_batch
from src.shell import render_sidebar, setup_app


def main():
    setup_app("Settings", "⚙️")
    uid = st.session_state["user_id"]
    batch_id = render_sidebar(uid)
    st.title("Settings")
    st.caption("Kelola kolam, harga, dan struktur biaya default.")

    st.subheader("Kolam baru")
    with st.form("new_batch"):
        n_name = st.text_input("Nama kolam / siklus", value="Kolam Baru")
        n_bibit = st.number_input("Jumlah bibit awal", min_value=0, value=10_000, step=500)
        n_alive = st.number_input("Ikan hidup saat ini", min_value=0, value=10_000, step=500)
        n_start = st.date_input("Tanggal tebar", value=date.today())
        n_target = st.number_input("Target panen (kg)", min_value=0.0, value=2000.0, step=100.0)
        n_finger = st.number_input("Biaya bibit (Rp)", min_value=0.0, value=15_000_000.0, step=100_000.0)
        n_ops = st.number_input("Operasional / bulan (Rp)", min_value=0.0, value=4_000_000.0, step=100_000.0)
        n_sell = st.number_input("Harga jual / kg (Rp)", min_value=0.0, value=35_000.0, step=500.0)
        n_feedp = st.number_input("Harga pakan / kg (Rp)", min_value=0.0, value=12_000.0, step=100.0)
        if st.form_submit_button("Simpan kolam baru", type="primary"):
            with get_db_session() as session:
                b = Batch(
                    user_id=uid,
                    name=n_name.strip() or "Kolam",
                    initial_bibit=int(n_bibit),
                    current_alive=int(n_alive),
                    start_date=n_start,
                    target_harvest_kg=float(n_target),
                    fingerling_cost=float(n_finger),
                    operational_monthly=float(n_ops),
                    sell_price_per_kg=float(n_sell),
                    feed_price_per_kg=float(n_feedp),
                )
                session.add(b)
                session.flush()
                new_id = b.id
                session.commit()
                st.session_state["selected_batch_id"] = new_id
            st.success("Kolam ditambahkan.")
            st.rerun()

    st.divider()
    st.subheader("Edit kolam aktif")
    if batch_id is None:
        st.info("Pilih atau buat kolam di sidebar / formulir di atas.")
        return

    with get_db_session() as session:
        batch = load_batch(session, uid, batch_id)
        if not batch:
            st.error("Kolam tidak ditemukan.")
            return
        name = batch.name
        initial_bibit = batch.initial_bibit
        current_alive = batch.current_alive
        start_date = batch.start_date
        target_harvest_kg = batch.target_harvest_kg
        fingerling_cost = batch.fingerling_cost
        operational_monthly = batch.operational_monthly
        sell_price = batch.sell_price_per_kg
        feed_price = batch.feed_price_per_kg
        notes = batch.notes or ""

    with st.form("edit_batch"):
        e_name = st.text_input("Nama", value=name)
        e_bibit = st.number_input("Bibit awal", min_value=0, value=int(initial_bibit), step=100)
        e_alive = st.number_input("Ikan hidup", min_value=0, value=int(current_alive), step=100)
        e_start = st.date_input("Tanggal tebar", value=start_date)
        e_target = st.number_input("Target panen (kg)", min_value=0.0, value=float(target_harvest_kg), step=50.0)
        e_finger = st.number_input("Biaya bibit", min_value=0.0, value=float(fingerling_cost), step=50_000.0)
        e_ops = st.number_input("Operasional / bulan", min_value=0.0, value=float(operational_monthly), step=50_000.0)
        e_sell = st.number_input("Harga jual / kg", min_value=0.0, value=float(sell_price), step=500.0)
        e_feedp = st.number_input("Harga pakan / kg", min_value=0.0, value=float(feed_price), step=100.0)
        e_notes = st.text_area("Catatan", value=notes)
        if st.form_submit_button("Perbarui kolam"):
            with get_db_session() as session:
                b = load_batch(session, uid, batch_id)
                if not b:
                    st.error("Gagal memuat kolam.")
                    return
                b.name = e_name.strip() or b.name
                b.initial_bibit = int(e_bibit)
                b.current_alive = int(e_alive)
                b.start_date = e_start
                b.target_harvest_kg = float(e_target)
                b.fingerling_cost = float(e_finger)
                b.operational_monthly = float(e_ops)
                b.sell_price_per_kg = float(e_sell)
                b.feed_price_per_kg = float(e_feedp)
                b.notes = e_notes.strip() or None
                session.commit()
            st.success("Perubahan disimpan.")
            st.rerun()

    st.divider()
    with get_db_session() as session:
        all_b = get_user_batches(session, uid)
    st.caption(f"Total kolam terdaftar: **{len(all_b)}**")


main()
