from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go


def growth_chart(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["recorded_at"],
            y=df["avg_weight_g"],
            mode="lines+markers",
            name="Berat rata-rata (g)",
            line=dict(color="#22c55e", width=3),
            marker=dict(size=8),
        )
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=8, r=8, t=40, b=8),
        title=dict(text="Kurva pertumbuhan (data kolam)", font=dict(size=16)),
        xaxis_title="Tanggal",
        yaxis_title="gram/ekor",
        hovermode="x unified",
        height=420,
    )
    return fig


def biomass_bar(labels: list[str], values: list[float], title: str) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=labels,
            y=values,
            marker_color="#38bdf8",
        )
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        title=dict(text=title, font=dict(size=15)),
        height=360,
        margin=dict(l=8, r=8, t=48, b=8),
    )
    return fig
