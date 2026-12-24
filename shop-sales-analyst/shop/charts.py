"""Plotly charts. One colour for sales; blue/red only where the sign matters."""

import math

import plotly.graph_objects as go

from .money import inr, inr_short

BLUE, RED, INK, MUTED, GRID = "#257de0", "#dc3c3d", "#191919", "#5f6670", "#e8ebef"
CONFIG = {"displayModeBar": False, "responsive": True}


def _ticks(low, high, count=4):
    span = (high - low) or 1
    raw = span / count
    mag = 10 ** math.floor(math.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    first = math.floor(low / step)
    return [i * step for i in range(first, math.ceil(high / step) + 1)]


def _layout(fig, height, money_axis, values, other_axis=None):
    ticks = _ticks(min(0, min(values)), max(0, max(values)))
    axis = dict(tickvals=ticks, ticktext=[inr_short(t) for t in ticks], gridcolor=GRID, zeroline=False,
                range=[ticks[0], ticks[-1] * 1.03 if ticks[-1] > 0 else 0], fixedrange=True, title=None, automargin=True, tickfont=dict(color=MUTED))
    other = dict(showgrid=False, zeroline=False, fixedrange=True, title=None, automargin=True,
                 tickfont=dict(color=MUTED), **(other_axis or {}))
    fig.update_layout(
        height=height, margin=dict(l=4, r=12, t=8, b=4), paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", showlegend=False, bargap=0.35, barcornerradius=4,
        font=dict(color=MUTED, size=13, family="Source Sans, sans-serif"), hoverlabel=dict(bgcolor="#ffffff", bordercolor=GRID, font=dict(color=INK)),
        **({"yaxis": axis, "xaxis": other} if money_axis == "y" else {"xaxis": axis, "yaxis": other}),
    )
    return fig


def period_labels(periods, grain):
    if grain == "month":
        return [p.strftime("%b %Y") for p in periods]
    return [f"{p.day} {p.strftime('%b')}" for p in periods]


def trend(frame, grain, column):
    labels = period_labels(frame["period"], grain)
    values = frame[column].fillna(0)
    colors = [RED if v < 0 else BLUE for v in values]
    prefix = "Week of " if grain == "week" else ""
    name = "Sales" if column == "revenue" else "Profit"
    fig = go.Figure(go.Bar(
        x=labels, y=values, marker_color=colors,
        customdata=[[prefix + l, inr(v)] for l, v in zip(labels, values)],
        hovertemplate="%{customdata[0]}<br><b>%{customdata[1]}</b> " + name.lower() + "<extra></extra>"))
    return _layout(fig, 270, "y", values, dict(type="category", nticks=8, tickangle=0))


def ranked(names, values, unit):
    names, values = list(names)[::-1], list(values)[::-1]
    fig = go.Figure(go.Bar(
        x=values, y=names, orientation="h", marker_color=[RED if v < 0 else BLUE for v in values],
        text=[inr_short(v) for v in values], textposition="outside", cliponaxis=False,
        textfont=dict(color=INK), customdata=[inr(v) for v in values],
        hovertemplate="%{y}<br><b>%{customdata}</b> " + unit + "<extra></extra>"))
    _layout(fig, 60 + 30 * len(names), "x", values, dict(ticksuffix="  "))
    low, high = min(0, min(values)), max(0, max(values))
    pad = (high - low) * 0.16
    fig.update_xaxes(visible=False, range=[low - (pad if low < 0 else 0), high + pad])
    return fig


def weekdays(frame, names):
    values = list(frame["average_sales"])
    labels = [names[int(d) - 1] for d in frame["day_number"]]
    fig = go.Figure(go.Bar(
        x=[l[:3] for l in labels], y=values, marker_color=BLUE,
        customdata=[[l, inr(v)] for l, v in zip(labels, values)],
        hovertemplate="Average %{customdata[0]}<br><b>%{customdata[1]}</b><extra></extra>"))
    return _layout(fig, 270, "y", values)
