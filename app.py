"""STA304 Survey Explorer — Shiny for Python Application.

Explores survey findings on syllabus assessment weightings and academic performance.
"""
from pathlib import Path

import pandas as pd
from shiny import App, reactive, render, ui
from shinywidgets import render_widget

from components.layout import build_ui
from components.plots import (
    fairness_plot as make_fairness_plot,
    scatter_plot as make_scatter_plot,
    routine_plot as make_routine_plot,
)
from components.stats import paired_fairness, scatter_statistics, monte_carlo_chi_square
from components.interpret import paired_interpretation, scatter_interpretation, routine_interpretation
from config import RATING_VARIABLES, MAJOR_LABELS


DATA_PATH = Path(__file__).resolve().parent / "data" / "survey_clean.csv"
DATA = pd.read_csv(DATA_PATH)


def server(input, output, session):
    # =========================================================================
    # Reactive Data Filtering
    # =========================================================================

    @reactive.calc
    def filtered_data():
        data = DATA.copy()
        selected_majors = list(input.major())
        data = data[
            data["major_text"].apply(
                lambda text: any(
                    major in [part.strip() for part in text.split(",")]
                    for major in selected_majors
                )
            )
        ]
        selected_load = list(input.course_load())
        if selected_load:
            data = data[data["course_load"].isin(selected_load)]
        else:
            data = data.iloc[0:0]
        return data

    @reactive.effect
    def reset_filters():
        if input.reset_filters():
            ui.update_checkbox_group(
                "major",
                selected=list(MAJOR_LABELS.values()),
            )
            ui.update_checkbox_group(
                "course_load",
                selected=["4 or fewer", "5 or more"],
            )
            ui.update_select("palette", selected="Colour-blind safe")

    # =========================================================================
    # Sample Size KPI
    # =========================================================================

    @render.text
    def sample_size():
        n = len(filtered_data())
        return f"Showing {n} of 66 responses."

    # =========================================================================
    # Fairness Tab Controls & Outputs
    # =========================================================================

    @render_widget
    def fairness_plot():
        options = input.fairness_plot_options() or ()
        return make_fairness_plot(
            filtered_data(),
            input.palette(),
            [1,10],
            "points" in options,
            "outliers" in options,
        )

    @render.text
    def fairness_result():
        return paired_interpretation(paired_fairness(filtered_data()))

    # =========================================================================
    # Stress & Deadlines Tab Controls & Outputs
    # =========================================================================

    @render.ui
    def scatter_controls_x():
        choices = {key: label for key, label in RATING_VARIABLES.items()}
        return ui.input_select("x_var", "X variable", choices=choices, selected="competing_deadlines")

    @render.ui
    def scatter_controls_y():
        choices = {key: label for key, label in RATING_VARIABLES.items()}
        return ui.input_select("y_var", "Y variable", choices=choices, selected="stress_level_exam_heavy")

    @render.ui
    def scatter_controls_regression():
        return ui.input_checkbox("scatter_regression", "Show regression line", True)

    @render.ui
    def scatter_controls_band():
        return ui.input_select(
            "scatter_band",
            "Confidence band",
            choices={
                "off": "Off",
                "85": "85%",
                "90": "90%",
                "95": "95%",
                "99": "99%",
            },
            selected="95",
            selectize=False,
        )

    @render_widget
    def scatter_plot():
        band = input.scatter_band() or "95"
        show_band = band != "off"
        confidence_level = float(band) / 100 if show_band else 0.95

        return make_scatter_plot(
            filtered_data(),
            input.palette(),
            input.x_var(),
            input.y_var(),
            [1, 10],
            [1, 10],
            input.scatter_regression(),
            show_band,
            False,
            confidence_level=confidence_level,
        )

    @render.text
    def scatter_result():
        result = scatter_statistics(filtered_data(), input.x_var(), input.y_var())
        return scatter_interpretation(
            result,
            RATING_VARIABLES[input.x_var()].split(" (")[0],
            RATING_VARIABLES[input.y_var()].split(" (")[0],
        )

    # =========================================================================
    # Study Routine Tab Controls & Outputs
    # =========================================================================

    @render.ui
    def routine_controls_mode():
        return ui.input_radio_buttons(
            "routine_mode",
            "Display",
            {"Percent": "Percent", "Count": "Count"},
            selected="Percent",
        )

    @render.ui
    def routine_controls_ymax():
        return ui.input_slider("routine_ymax", "Y-axis maximum", 10, 100, value=100)

    @render_widget
    def routine_plot():
        mode = "Count" if input.routine_mode() == "Count" else "Percent"
        return make_routine_plot(filtered_data(), input.palette(), mode, input.routine_ymax())

    @render.text
    def routine_result():
        return routine_interpretation(monte_carlo_chi_square(filtered_data()))

app = App(build_ui(), server, static_assets=Path(__file__).resolve().parent / "www")