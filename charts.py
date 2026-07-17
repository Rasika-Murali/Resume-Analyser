"""
charts.py
---------
Plotly visualizations used in the AI Resume Analyzer:
  - Gauge chart for the overall Resume Match / ATS score
  - Bar chart comparing matched vs. missing skills
"""

import plotly.graph_objects as go


def match_score_gauge(score: float) -> go.Figure:
    """
    Build a gauge/indicator chart showing the resume match score (0-100).

    Args:
        score: match score percentage (0-100)

    Returns:
        plotly.graph_objects.Figure
    """
    if score >= 70:
        bar_color = "#2ecc71"   # green
    elif score >= 40:
        bar_color = "#f39c12"   # amber
    else:
        bar_color = "#e74c3c"   # red

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "%", "font": {"size": 40}},
            title={"text": "Resume Match / ATS Score", "font": {"size": 18}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1},
                "bar": {"color": bar_color, "thickness": 0.3},
                "bgcolor": "white",
                "borderwidth": 1,
                "bordercolor": "#ddd",
                "steps": [
                    {"range": [0, 40], "color": "#fdecea"},
                    {"range": [40, 70], "color": "#fef5e7"},
                    {"range": [70, 100], "color": "#eafaf1"},
                ],
                "threshold": {
                    "line": {"color": "black", "width": 3},
                    "thickness": 0.8,
                    "value": score,
                },
            },
        )
    )
    fig.update_layout(
        height=320,
        margin=dict(l=30, r=30, t=60, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig


def skills_coverage_chart(matched_count: int, missing_count: int) -> go.Figure:
    """
    Build a horizontal bar chart comparing the number of matched vs.
    missing skills between the resume and job description.

    Args:
        matched_count: number of skills found in both resume and JD
        missing_count: number of JD skills missing from the resume

    Returns:
        plotly.graph_objects.Figure
    """
    categories = ["Matched Skills", "Missing Skills"]
    values = [matched_count, missing_count]
    colors = ["#2ecc71", "#e74c3c"]

    fig = go.Figure(
        go.Bar(
            x=values,
            y=categories,
            orientation="h",
            marker_color=colors,
            text=values,
            textposition="outside",
        )
    )
    fig.update_layout(
        title="Skills Coverage",
        xaxis_title="Number of Skills",
        height=280,
        margin=dict(l=10, r=30, t=50, b=30),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(gridcolor="#eee"),
    )
    return fig
