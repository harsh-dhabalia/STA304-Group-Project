"""Enhanced Plotly Visualizations for STA304 Survey Explorer.

Modern, accessible charts with improved aesthetics, interactions, and annotations.
"""
import numpy as np
import pandas as pd
from scipy import stats
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from .interpret import format_p_value

from config import (
    PALETTES,
    RATING_VARIABLES,
    DEADLINE_LABELS,
    STUDY_LABELS,
)


# =============================================================================
# Design Tokens for Charts
# =============================================================================

CHART_FONT = "Inter, Aptos, Segoe UI, system-ui, sans-serif"
CHART_FONT_SIZE = 13
CHART_TITLE_SIZE = 16
CHART_AXIS_TITLE_SIZE = 13
CHART_TICK_SIZE = 13
CHART_LEGEND_SIZE = 12

# Color-blind safe palette (Okabe-Ito)
CB_PALETTE = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#D55E00", "#56B4E9", "#F0E442", "#999999"]

# Semantic colors
COLOR_PRIMARY = "#16324f"      # navy
COLOR_ACCENT = "#d8a629"       # gold
COLOR_TEAL = "#009E73"         # teal
COLOR_CORAL = "#e67e22"        # coral
COLOR_GRID = "#e2e8f0"         # slate-200
COLOR_TEXT = "#0f172a"         # slate-900
COLOR_TEXT_MUTED = "#475569"   # slate-500
COLOR_BACKGROUND = "#ffffff"   # white
COLOR_PAPER = "#f8fafc"        # slate-50

# Dark mode colors (applied via template)
DARK_COLORS = {
    "COLOR_TEXT": "#f1f5f9",
    "COLOR_TEXT_MUTED": "#94a3b8",
    "COLOR_BACKGROUND": "#1e293b",
    "COLOR_PAPER": "#0f172a",
    "COLOR_GRID": "#334155",
}


def get_template(is_dark: bool = False) -> dict:
    """Get Plotly template configuration."""
    colors = DARK_COLORS if is_dark else {
        "COLOR_TEXT": COLOR_TEXT,
        "COLOR_TEXT_MUTED": COLOR_TEXT_MUTED,
        "COLOR_BACKGROUND": COLOR_BACKGROUND,
        "COLOR_PAPER": COLOR_PAPER,
        "COLOR_GRID": COLOR_GRID,
    }

    return {
        "layout": {
            "font": {"family": CHART_FONT, "size": CHART_FONT_SIZE, "color": colors["COLOR_TEXT"]},
            "title": {
                "font": {"family": CHART_FONT, "size": CHART_TITLE_SIZE, "color": colors["COLOR_TEXT"], "weight": 600},
                "x": 0.02,
                "xanchor": "left",
                "y": 0.95,
            },
            "paper_bgcolor": colors["COLOR_PAPER"],
            "plot_bgcolor": colors["COLOR_BACKGROUND"],
            "margin": {"l": 60, "r": 24, "t": 56, "b": 56, "pad": 8},
            "xaxis": {
                "title": {"font": {"size": CHART_AXIS_TITLE_SIZE, "color": colors["COLOR_TEXT_MUTED"], "weight": 500}},
                "tickfont": {"size": CHART_TICK_SIZE, "color": colors["COLOR_TEXT_MUTED"]},
                "gridcolor": colors["COLOR_GRID"],
                "gridwidth": 1,
                "zeroline": False,
                "showline": True,
                "linecolor": colors["COLOR_GRID"],
                "linewidth": 1,
                "ticks": "outside",
                "tickcolor": colors["COLOR_GRID"],
                "ticklen": 4,
            },
            "yaxis": {
                "title": {"font": {"size": CHART_AXIS_TITLE_SIZE, "color": colors["COLOR_TEXT_MUTED"], "weight": 500}},
                "tickfont": {"size": CHART_TICK_SIZE, "color": colors["COLOR_TEXT_MUTED"]},
                "gridcolor": colors["COLOR_GRID"],
                "gridwidth": 1,
                "zeroline": False,
                "showline": True,
                "linecolor": colors["COLOR_GRID"],
                "linewidth": 1,
                "ticks": "outside",
                "tickcolor": colors["COLOR_GRID"],
                "ticklen": 4,
            },
            "legend": {
                "font": {"size": CHART_LEGEND_SIZE, "color": colors["COLOR_TEXT"]},
                "bgcolor": "rgba(0,0,0,0)",
                "bordercolor": colors["COLOR_GRID"],
                "borderwidth": 1,
                "orientation": "h",
                "yanchor": "bottom",
                "y": 1.02,
                "xanchor": "left",
                "x": 0,
                "itemclick": "toggle",
                "itemdoubleclick": "toggleothers",
            },
            "hoverlabel": {
                "font": {"family": CHART_FONT, "size": CHART_FONT_SIZE, "color": colors["COLOR_TEXT"]},
                "bgcolor": colors["COLOR_BACKGROUND"],
                "bordercolor": colors["COLOR_GRID"],
                "align": "left",
            },
            "hovermode": "closest",
            "dragmode": False,
                        "annotations": [],
            "shapes": [],
        }
    }


def apply_template(fig: go.Figure, is_dark: bool = False) -> go.Figure:
    """Apply consistent template to figure."""
    template = get_template(is_dark)
    fig.update_layout(template["layout"])
    return fig


def add_annotation(fig: go.Figure, text: str, x: float, y: float,
                   xref: str = "paper", yref: str = "paper",
                   showarrow: bool = False, **kwargs) -> go.Figure:
    """Add annotation with consistent styling."""
    default_style = {
        "font": {"family": CHART_FONT, "size": 11, "color": COLOR_TEXT_MUTED},
        "align": "left",
        "bgcolor": "rgba(255,255,255,0.9)",
        "bordercolor": COLOR_GRID,
        "borderwidth": 1,
        "borderpad": 4,
    }
    default_style.update(kwargs)
    fig.add_annotation(text=text, x=x, y=y, xref=xref, yref=yref,
                       showarrow=showarrow, **default_style)
    return fig


# =============================================================================
# Fairness Plot (Paired Box Plot)
# =============================================================================

def fairness_plot(data, palette_name, y_range, show_points, show_outliers, is_dark=False):
    """Enhanced paired box plot for fairness comparison."""
    if data.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="No data available for selected filters",
            x=0.5, y=0.5, xref="paper", yref="paper",
            showarrow=False, font={"size": 16, "color": COLOR_TEXT_MUTED}
        )
        return apply_template(fig, is_dark)

    palette = PALETTES[palette_name]
    colors = [palette[0], palette[1]]

    melted = pd.DataFrame({
        "Course": ["Exam-heavy"] * len(data) + ["Non-exam-heavy"] * len(data),
        "Fairness": pd.concat([
            data["fairness_exam_heavy"],
            data["fairness_non_exam"],
        ], ignore_index=True),
        "Respondent": pd.concat([
            data["respondent_id"],
            data["respondent_id"],
        ], ignore_index=True),
    })

    fig = go.Figure()

    for idx, course in enumerate(["Exam-heavy", "Non-exam-heavy"]):
        values = melted.loc[melted["Course"] == course, "Fairness"]
        respondents = melted.loc[melted["Course"] == course, "Respondent"]

        plot_values = values
        plot_respondents = respondents

        if not show_outliers:
            q1 = values.quantile(0.25)
            q3 = values.quantile(0.75)
            iqr = q3 - q1
            lower_fence = q1 - 1.5 * iqr
            upper_fence = q3 + 1.5 * iqr
            keep_mask = values.between(lower_fence, upper_fence)
            plot_values = values[keep_mask]
            plot_respondents = respondents[keep_mask]

        if show_points:
            boxpoints = "all"
            jitter = 0.3
        elif show_outliers:
            boxpoints = "outliers"
            jitter = 0
        else:
            boxpoints = False
            jitter = 0

        fig.add_trace(go.Box(
            x=[course]*len(plot_values),
            y=plot_values,
            name=course,
            width=0.35,
            boxpoints=boxpoints,
            jitter=jitter,
            pointpos=0,
            marker={"color": colors[idx], "size": 5, "opacity": 0.8},
            line={"color": colors[idx], "width": 2},
            fillcolor=f"rgba{tuple(list(bytes.fromhex(colors[idx][1:])) + [0.15])}" if len(colors[idx]) == 7 else "rgba(0,0,0,0.1)",
            whiskerwidth=0.5,
            boxmean=False,
            notched=False,
            hovertemplate=(
                "<b>%{fullData.name}</b><br>"
                "Respondent: %{customdata}<br>"
                "Fairness: %{y}<br>"
                "<extra></extra>"
            ),
            customdata=plot_respondents,
            showlegend=False,
        ))

    # Add paired difference annotation if enough data
    if len(data) >= 10:
        diff = data["fairness_exam_heavy"] - data["fairness_non_exam"]
        mean_diff = diff.mean()
        direction = "higher" if mean_diff > 0 else "lower"
        fig = add_annotation(
            fig,
            f"Mean paired difference: {abs(mean_diff):.2f} points {direction} for exam-heavy",
            x=0.5, y=0.95,
            xref="x", yref="paper",
            xanchor="center",
            showarrow=False,
            font={"size": 11, "color": COLOR_TEXT, "weight": 500},
            bgcolor="rgba(255,255,255,0.95)",
            bordercolor=colors[0] if mean_diff > 0 else colors[1],
            borderwidth=2,
        )

    fig.update_yaxes(
        range=y_range,
        dtick=1,
        title="Fairness (1 = very unfair, 10 = very fair)",
    )
    fig.update_xaxes(title="Course structure")
    fig.update_layout(boxmode="group", boxgroupgap=0.15, boxgap=0.1)

    fig = apply_template(fig, is_dark)

    return apply_layout(
        fig,
        "Perceived fairness: exam-heavy vs non-exam-heavy courses",
        "Course structure",
        "Fairness (1 = very unfair, 10 = very fair)",
    )


# =============================================================================
# Scatter Plot with Regression
# =============================================================================

def scatter_plot(data, palette_name, x_var, y_var, x_range, y_range,
                 regression, confidence_band, jitter, is_dark=False, confidence_level=0.95):
    """Enhanced scatter plot with regression and confidence band."""
    fig = go.Figure()

    if data.empty:
        fig.add_annotation(
            text="No data available for selected filters",
            x=0.5, y=0.5, xref="paper", yref="paper",
            showarrow=False, font={"size": 16, "color": COLOR_TEXT_MUTED}
        )
        return apply_template(fig, is_dark)

    palette = PALETTES[palette_name]
    point_color = palette[0]
    line_color = palette[1] if len(palette) > 1 else COLOR_ACCENT

    x = data[x_var].astype(float)
    y = data[y_var].astype(float)
    respondents = data["respondent_id"]

    if jitter and len(data) > 1:
        rng = np.random.default_rng(304)
        x = x + rng.uniform(-0.15, 0.15, len(data))
        y = y + rng.uniform(-0.15, 0.15, len(data))

    # Main scatter points
    fig.add_trace(go.Scatter(
        x=x,
        y=y,
        mode="markers",
        marker={
            "color": point_color,
            "size": 9,
            "opacity": 0.75,
            "line": {"color": "white", "width": 1},
        },
        text=respondents.map(lambda v: f"Respondent {v}"),
        hovertemplate=(
            "<b>%{text}</b><br>"
            f"{RATING_VARIABLES[x_var].split(' (')[0]}: %{{x:.1f}}<br>"
            f"{RATING_VARIABLES[y_var].split(' (')[0]}: %{{y:.1f}}"
            "<extra></extra>"
        ),
        name="Responses",
        showlegend=False,
    ))

    # Regression line and confidence band
    if (regression or confidence_band) and len(data) >= 2 and x.nunique() >= 2:
        coeff = np.polyfit(x, y, 1)
        grid = np.linspace(data[x_var].min(), data[x_var].max(), 100)
        fitted = coeff[0] * grid + coeff[1]

        if confidence_band and len(x)>2:
            residuals = y - (coeff[0] * x + coeff[1])
            residual_se = float(np.sqrt(np.sum(residuals.to_numpy() ** 2) / max(len(x) - 2, 1)))
            x_values = x.to_numpy()
            x_mean = float(np.mean(x_values))
            denominator = float(np.sum((x_values - x_mean) ** 2))
            se_mean = residual_se * np.sqrt(
                1 / len(x_values) + (grid - x_mean) ** 2 / max(denominator, 1e-9)
            )
            critical = stats.t.ppf((1 + confidence_level) / 2, df=len(x) - 2)
            lower = fitted - critical * se_mean
            upper = fitted + critical * se_mean

            fig.add_trace(go.Scatter(
                x=np.concatenate([grid, grid[::-1]]),
                y=np.concatenate([upper, lower[::-1]]),
                fill="toself",
                fillcolor=f"rgba{tuple(list(bytes.fromhex(line_color[1:])) + [0.15])}",
                line={"color": "rgba(255,255,255,0)"},
                hoverinfo="skip",
                showlegend=False,
                name=f"{confidence_level:.0%} CI",
            ))

        if regression:
            # Regression line
            fig.add_trace(go.Scatter(
                x=grid,
                y=fitted,
                mode="lines",
                line={"color": line_color, "width": 3, "dash": "solid"},
                name="Linear fit",
                hovertemplate=(
                    f"{RATING_VARIABLES[x_var].split(' (')[0]}: %{{x:.1f}}<br>"
                    f"Fitted {RATING_VARIABLES[y_var].split(' (')[0]}: %{{y:.1f}}"
                    "<extra></extra>"
                ),
                showlegend=True,
            ))

            # Add R² annotation
            pearson_r, pearson_p = stats.pearsonr(data[x_var], data[y_var])
            r_squared = pearson_r ** 2
            fig = add_annotation(
                fig,
                f"R² = {r_squared:.3f}  |  r = {pearson_r:.3f}  |  {format_p_value(pearson_p)}",
                x=0.98, y=0.98,
                xref="paper", yref="paper",
                showarrow=False,
                xanchor="right",
                font={"size": 11, "color": COLOR_TEXT, "weight": 500},
                bgcolor="rgba(255,255,255,0.95)",
                bordercolor=line_color,
                borderwidth=2,
            )

    fig.update_xaxes(
        range=x_range,
        dtick=1,
        title=RATING_VARIABLES[x_var],
    )
    fig.update_yaxes(
        range=y_range,
        dtick=1,
        title=RATING_VARIABLES[y_var],
    )

    fig = apply_template(fig, is_dark)

    return apply_layout(
        fig,
        f"{RATING_VARIABLES[y_var].split(' (')[0]} by {RATING_VARIABLES[x_var].split(' (')[0]}",
        RATING_VARIABLES[x_var],
        RATING_VARIABLES[y_var],
        legend_in_header=True,
    )


# =============================================================================
# Routine Plot (Grouped Bar Chart)
# =============================================================================

def routine_plot(data, palette_name, mode, y_max, is_dark=False):
    """Enhanced grouped bar chart for study routines by deadline pattern."""
    palette = PALETTES[palette_name]
    deadline_codes = sorted(DEADLINE_LABELS)
    routine_codes = sorted(STUDY_LABELS)

    fig = go.Figure()

    if data.empty:
        fig.add_annotation(
            text="No data available for selected filters",
            x=0.5, y=0.5, xref="paper", yref="paper",
            showarrow=False, font={"size": 16, "color": COLOR_TEXT_MUTED}
        )
        return apply_template(fig, is_dark)

    contingency = pd.crosstab(data["deadline_distribution"], data["study_routine"])

    for i, routine_code in enumerate(routine_codes):
        counts = [
            int(contingency.loc[deadline, routine_code])
            if deadline in contingency.index and routine_code in contingency.columns
            else 0
            for deadline in deadline_codes
        ]
        row_totals = [
            int(contingency.loc[deadline].sum())
            if deadline in contingency.index else 0
            for deadline in deadline_codes
        ]
        percentages = [
            count / total * 100 if total else 0
            for count, total in zip(counts, row_totals)
        ]
        values = counts if mode == "Count" else percentages
        text = [f"n={count} ({pct:.1f}%)" for count, pct in zip(counts, percentages)]

        color = palette[i % len(palette)]

        fig.add_trace(go.Bar(
            name=STUDY_LABELS[routine_code],
            x=[DEADLINE_LABELS[code] for code in deadline_codes],
            y=values,
            marker={"color": color, "line": {"color": "white", "width": 1}},
            text=text,
            textposition="outside",
            textfont={"size": 10, "color": COLOR_TEXT},
            hovertemplate=(
                "<b>%{fullData.name}</b><br>"
                "Deadline pattern: %{x}<br>"
                "Count: %{customdata[0]}<br>"
                "Percentage: %{customdata[1]:.1f}%<br>"
                "<extra></extra>"
            ),
            customdata=list(zip(counts, percentages)),
            showlegend=True,
        ))

    fig.update_layout(
        barmode="group",
        bargap=0.15,
        bargroupgap=0.05,
    )

    deadline_names = [DEADLINE_LABELS[code] for code in deadline_codes]
    group_totals = contingency.sum(axis=1).reindex(deadline_codes, fill_value=0)

    fig.update_xaxes(
        tickangle=0,
        tickmode="array",
        tickvals=deadline_names,
        ticktext=[
            f"{name} (n={total})"
            for name, total in zip(deadline_names, group_totals)
        ],
        title="Deadline pattern",
    )
    
    fig.update_yaxes(
        range=[0, y_max],
        title="Count" if mode == "Count" else "Percentage of deadline group (%)",
    )

    # Add legend below chart
    fig.update_layout(
        legend={
            "orientation": "h",
            "yanchor": "top",
            "y": -0.35,
            "xanchor": "center",
            "x": 0.5,
            "font": {"size": 11, "color": COLOR_TEXT},
            "bgcolor": "rgba(0,0,0,0)",
        }
    )

    fig = apply_template(fig, is_dark)

    return apply_layout(
        fig,
        "Study routine by deadline pattern",
        "Deadline pattern",
        "Count" if mode == "Count" else "Percentage (%)",
        legend_in_header=True,
    )


# =============================================================================
# Layout Application
# =============================================================================

def apply_layout(fig, title, x_title=None, y_title=None, *, legend_in_header=False):
    """Apply final layout touches."""
    fig.update_layout(
        title=title,
        template="plotly_white",
        font={"family": CHART_FONT, "size": CHART_FONT_SIZE},
        margin={"l": 60, "r": 24, "t": 56, "b": 56, "pad": 8},
    )

    if x_title:
        fig.update_xaxes(title=x_title)
    if y_title:
        fig.update_yaxes(title=y_title)

    if legend_in_header:
        fig.update_layout(
            title=dict(
                xref="container",
                x=0.05,
                xanchor="left",
                yref="container",
                y=0.945,
                yanchor="middle",
            ),
            legend=dict(
                orientation="h",
                xref="container",
                x=0.98,
                xanchor="right",
                yref="container",
                y=0.945,
                yanchor="middle",
                font=dict(size=11),
                itemclick="toggle",
                itemdoubleclick="toggleothers",
            ),
        )

    return fig


# =============================================================================
# Theme-Aware Factory Functions
# =============================================================================

def create_fairness_plot(data, palette_name, y_range, show_points, show_outliers, theme="light"):
    """Theme-aware fairness plot factory."""
    return fairness_plot(data, palette_name, y_range, show_points, show_outliers, is_dark=(theme == "dark"))


def create_scatter_plot(data, palette_name, x_var, y_var, x_range, y_range,
                        regression, confidence_band, jitter, theme="light"):
    """Theme-aware scatter plot factory."""
    return scatter_plot(data, palette_name, x_var, y_var, x_range, y_range,
                        regression, confidence_band, jitter, is_dark=(theme == "dark"))


def create_routine_plot(data, palette_name, mode, y_max, theme="light"):
    """Theme-aware routine plot factory."""
    return routine_plot(data, palette_name, mode, y_max, is_dark=(theme == "dark"))