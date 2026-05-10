"""CSS dan komponen UI ringan."""

import streamlit as st


def inject_global_style():
    st.markdown(
        """
        <style>
          @import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,600;0,9..40,700;1,9..40,400&display=swap');
          html, body, [class*="css"]  {
            font-family: 'DM Sans', 'Segoe UI', sans-serif;
          }
          .block-container {
            padding-top: 1.2rem;
            padding-bottom: 2rem;
            max-width: 1200px;
          }
          div[data-testid="stSidebarNav"] {
            padding-top: 0.5rem;
          }
          .hero-wrap {
            background: radial-gradient(1200px 400px at 10% -10%, rgba(34,197,94,0.25), transparent),
                        radial-gradient(800px 300px at 90% 0%, rgba(56,189,248,0.2), transparent);
            border-radius: 16px;
            padding: 1.5rem 1.25rem;
            margin-bottom: 1rem;
            border: 1px solid rgba(148,163,184,0.2);
          }
          .hero h1 {
            margin: 0 0 0.35rem 0;
            font-size: 2rem;
            letter-spacing: -0.02em;
          }
          .hero-kicker {
            margin: 0;
            color: #86efac;
            font-weight: 600;
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 0.12em;
          }
          .hero-sub {
            margin: 0;
            color: #cbd5e1;
            max-width: 52ch;
            line-height: 1.5;
          }
          .metric-card {
            background: linear-gradient(145deg, rgba(30,41,59,0.95), rgba(15,23,42,0.9));
            border: 1px solid rgba(148,163,184,0.18);
            border-radius: 14px;
            padding: 1rem 1.1rem;
            box-shadow: 0 12px 40px rgba(0,0,0,0.35);
          }
          .pill-aman { color: #4ade80; font-weight: 700; }
          .pill-warning { color: #fbbf24; font-weight: 700; }
          .pill-bahaya { color: #f87171; font-weight: 700; }
          @media (max-width: 768px) {
            .hero h1 { font-size: 1.55rem; }
            .block-container { padding-left: 1rem; padding-right: 1rem; }
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


def pill_html(status: str) -> str:
    cls = {"aman": "pill-aman", "warning": "pill-warning", "bahaya": "pill-bahaya"}.get(
        status, "pill-warning"
    )
    label = {"aman": "AMAN", "warning": "PERINGATAN", "bahaya": "BAHAYA"}.get(
        status.upper(), status.upper()
    )
    return f'<span class="{cls}">{label}</span>'
