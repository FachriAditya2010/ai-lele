from __future__ import annotations

import streamlit as st
from sqlalchemy import select
from werkzeug.security import check_password_hash, generate_password_hash

from src.database import get_db_session, init_db
from src.models import User


def ensure_db():
    init_db()


def login(username: str, password: str) -> bool:
    ensure_db()
    with get_db_session() as session:
        user = session.scalar(select(User).where(User.username == username))
        if user and check_password_hash(user.password_hash, password):
            st.session_state["authenticated"] = True
            st.session_state["user_id"] = user.id
            st.session_state["username"] = user.username
            st.session_state["display_name"] = user.display_name
            return True
    return False


def logout():
    for k in ("authenticated", "user_id", "username", "display_name"):
        st.session_state.pop(k, None)


def register(username: str, password: str, display_name: str) -> tuple[bool, str]:
    ensure_db()
    if len(username) < 3 or len(password) < 6:
        return False, "Username min 3 karakter, password min 6."
    with get_db_session() as session:
        if session.scalar(select(User).where(User.username == username)):
            return False, "Username sudah dipakai."
        session.add(
            User(
                username=username,
                password_hash=generate_password_hash(password),
                display_name=display_name or username,
            )
        )
        session.commit()
    return True, "Akun dibuat. Silakan login."


def require_login() -> None:
    """Panggil di awal setiap halaman. Menghentikan render jika belum login."""
    ensure_db()
    if st.session_state.get("authenticated"):
        return
    _render_login_gate()
    st.stop()


def _render_login_gate():
    st.markdown(
        """
        <div class="hero-wrap">
          <div class="hero">
            <p class="hero-kicker">SaaS Budidaya Lele</p>
            <h1>LeleAI SmartFarm</h1>
            <p class="hero-sub">Kelola bibit, pakan, kualitas air, dan proyeksi profit dalam satu dashboard modern.</p>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_login, tab_reg = st.tabs(["Masuk", "Daftar"])

    with tab_login:
        u = st.text_input("Username", key="login_u")
        p = st.text_input("Password", type="password", key="login_p")
        if st.button("Login", type="primary", use_container_width=True):
            if login(u.strip(), p):
                st.success("Selamat datang!")
                st.rerun()
            else:
                st.error("Username atau password salah. Coba demo / demo123")

    with tab_reg:
        nu = st.text_input("Username baru", key="reg_u")
        np = st.text_input("Password baru", type="password", key="reg_p")
        dn = st.text_input("Nama tampilan", key="reg_dn")
        if st.button("Buat akun", use_container_width=True):
            ok, msg = register(nu.strip(), np, dn.strip())
            if ok:
                st.success(msg)
            else:
                st.error(msg)

    st.caption("Akun demo: **demo** / **demo123**")
