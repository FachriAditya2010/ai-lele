from __future__ import annotations

import streamlit as st

from src.auth import logout, require_login
from src.database import get_db_session
from src.queries import get_user, get_user_batches
from src.ui import inject_global_style


def setup_app(page_title: str, icon: str = "🐟"):
    st.set_page_config(
        page_title=f"{page_title} · LeleAI SmartFarm",
        page_icon=icon,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_global_style()
    require_login()


def render_sidebar(user_id: int) -> int | None:
    """Mengembalikan `batch_id` kolam aktif, atau None jika belum ada kolam."""
    st.sidebar.markdown("### LeleAI SmartFarm")
    st.sidebar.caption("Manajemen budidaya lele — SaaS")
    st.sidebar.divider()

    with get_db_session() as session:
        user = get_user(session, user_id)
        batches = get_user_batches(session, user_id)
        # Detach for use after session closes - we only need ids and names
        batch_meta = [(b.id, b.name) for b in batches]

    if user:
        st.sidebar.write(f"Halo, **{user.display_name}**")

    if not batch_meta:
        st.sidebar.warning("Belum ada kolam. Tambah di Pengaturan.")
        if st.sidebar.button("Keluar"):
            logout()
            st.rerun()
        return None

    ids = [x[0] for x in batch_meta]
    names = [x[1] for x in batch_meta]
    if "selected_batch_id" not in st.session_state or st.session_state["selected_batch_id"] not in ids:
        st.session_state["selected_batch_id"] = ids[0]

    idx = ids.index(st.session_state["selected_batch_id"])
    choice = st.sidebar.selectbox("Kolam aktif", range(len(names)), format_func=lambda i: names[i], index=idx)
    st.session_state["selected_batch_id"] = ids[choice]

    if st.sidebar.button("Keluar", use_container_width=True):
        logout()
        st.rerun()

    return st.session_state["selected_batch_id"]
