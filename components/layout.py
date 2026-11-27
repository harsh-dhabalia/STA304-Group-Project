"""Enhanced UI Layout Components for STA304 Survey Explorer.

Modern, accessible, responsive layout with improved UX patterns.
"""
from shiny import ui
from shinywidgets import output_widget

from config import MAJOR_LABELS


FILTER_CSS = """
<style>
.control-checkbox { display: flex; align-items: flex-end; min-height: 42px; }
.control-checkbox .form-check { width: 100%; }
.plot-help-wrapper { padding: var(--space-3) var(--space-5) 0; }
.plot-help { color: var(--ink-muted); font-size: var(--text-sm); line-height: var(--leading-relaxed); margin: 0; }
.card-subtitle { color: var(--ink-muted); font-size: var(--text-xs); font-weight: var(--font-normal); margin-left: var(--space-2); }
@media (max-width: 768px) {
  .sidebar-toggle { display: flex; align-items: center; justify-content: center; width: 44px; height: 44px; background: var(--surface); border: 1px solid var(--border-default); border-radius: var(--radius-md); }
  .sidebar-toggle:focus-visible { outline: 2px solid var(--border-focus); outline-offset: 2px; }
}
</style>
"""


def global_sidebar():
    majors = list(MAJOR_LABELS.values())
    course_loads = ["4 or fewer", "5 or more"]

    return ui.sidebar(
        ui.tags.a(
            "Skip to main content",
            href="#main-content",
            class_="skip-link",
        ),
        ui.tags.div(
            ui.tags.h4("Data filters", class_="sidebar-title"),
            ui.input_checkbox_group(
                "major",
                "Major of study",
                choices=majors,
                selected=majors,
            ),
            ui.input_checkbox_group(
                "course_load",
                "Courses per semester",
                choices=course_loads,
                selected=course_loads,
            ),
            ui.input_action_button(
                "reset_filters",
                "Reset filters",
                class_="reset-button",
            ),
            ui.tags.div(
                ui.tags.span("Current sample", class_="kpi-label"),
                ui.output_text("sample_size", inline=True),
                class_="sidebar-sample",
            ),
            ui.tags.div(
                ui.input_select(
                    "palette",
                    "Chart colours",
                    choices=["Colour-blind safe", "Academic blue", "Warm"],
                    selected="Colour-blind safe",
                    selectize=False,
                ),
                class_="sidebar-chart-colours",
            ),
            class_="sidebar-controls",
        ),
        open="always",
        width=300,
        class_="app-sidebar",
    )


def page_heading(title: str):
    return ui.div(
        ui.tags.h2(title, class_="page-title"),
        class_="page-heading",
    )


def control_band(*controls, gap: str = "var(--space-4)"):
    """Styled control band container."""
    return ui.div(
        {"class": "control-band", "style": f"gap: {gap};"}, *controls
    )


def insight_card(title: str, output_id: str, subtitle: str = None):
    """Insight card with header and text output."""
    header_content = title
    if subtitle:
        header_content = ui.div(
            ui.tags.span(title),
            ui.tags.span(subtitle, class_="card-subtitle"),
        )
    return ui.card(
        ui.card_header(header_content),
        ui.output_text(output_id),
        class_="insight-card",
    )


def plot_card(title: str, widget_id: str, help_text: str = None, *, controls=None):
    content = []

    if help_text:
        content.append(
            ui.tags.div(
                ui.tags.p(help_text, class_="plot-help"),
                class_="plot-help-wrapper",
            )
        )

    if controls is not None:
        content = [
            ui.card_body(
                *content,
                controls,
                fill=False,
                fillable=False,
                class_="plot-card-toolbar",
            )
        ]

    return ui.card(
        ui.card_header(title),
        *content,
        output_widget(widget_id),
        class_="plot-card",
    )


def how_to_read_card(title: str, markdown: str):
    """Standardized 'How to read this' card."""
    return ui.card(
        ui.card_header(title),
        ui.markdown(markdown),
        class_="insight-card",
    )


def build_ui():
    """Build the complete application UI."""
    return ui.page_navbar(
        # Fairness Tab
        ui.nav_panel(
            "Fairness",
            page_heading("Do students rate exam-heavy and non-exam-heavy grading schemes differently?"),
            ui.layout_columns(
                ui.card(
                    ui.card_header("Perceived fairness"),
                    ui.card_body(
                        ui.div(
                            ui.tags.p(
                                "Each box shows how the same students rated one assessment format.",
                                class_="plot-help",
                            ),
                            ui.div(
                                ui.input_checkbox_group(
                                    "fairness_plot_options",
                                    None,
                                    choices={
                                        "points": "Show individual points",
                                        "outliers": "Show outliers",
                                    },
                                    selected=["points", "outliers"],
                                    inline=True,
                                ).add_class("mb-0"),
                                role="group",
                                aria_label="Fairness plot options",
                                style="margin-left: auto;",
                            ),
                            style=(
                                "display: flex; flex-wrap: wrap; align-items: center; "
                                "gap: 8px 24px; width: 100%; padding: 12px var(--space-5);"
                            ),
                        ),
                        fill=False,
                        fillable=False,
                        style="flex: 0 0 auto;",
                    ),
                    output_widget("fairness_plot"),
                    class_="plot-card",
                ),
                ui.card(
                    how_to_read_card(
                        "How to read this",
                        "The boxes compare **paired ratings** for the same respondents. "
                        "Higher scores mean greater perceived fairness. "
                        "The line inside each box is the median; the box spans the interquartile range (IQR). "
                        "Whiskers extend to 1.5× IQR. Points beyond are outliers.",
                    ),
                    insight_card(
                        "Live paired test",
                        "fairness_result",
                    ),
                    class_="insight-card",
                ),
                col_widths=[8, 4],
            ),
        ),
        # Stress & Deadlines Tab
        ui.nav_panel(
            "Stress and deadlines",
            page_heading("Do students who report more competing deadlines also report higher stress?"),
            control_band(
                ui.div(
                    ui.output_ui("scatter_controls_x"),
                ),
                ui.div(
                    ui.output_ui("scatter_controls_y"),
                ),
                ui.div(
                    ui.output_ui("scatter_controls_band"),
                ),
                ui.div(
                    ui.output_ui("scatter_controls_regression"),
                    class_="control-checkbox",
                ),
            ),
            ui.layout_columns(
                plot_card(
                    "Selected relationship",
                    "scatter_plot",
                    "Scatter plot with optional regression line and a selected confidence band. Hover points to see respondent IDs.",
                ),
                ui.card(
                    how_to_read_card(
                        "How to read this",
                        "The line summarizes the **association** for the selected pair. "
                        "The shaded band shows the confidence interval for the mean response at the selected level. "
                    ),
                    insight_card(
                        "Live correlations and regression",
                        "scatter_result",
                    ),
                    class_="insight-card",
                ),
                col_widths=[8, 4],
            ),
        ),
        # Study Routine Tab
        ui.nav_panel(
            "Study routine",
            page_heading("Are students’ study routines associated with how assessment deadlines are spaced?"),
            control_band(
                ui.div(
                    ui.output_ui("routine_controls_mode"),
                ),
                ui.div(
                    ui.output_ui("routine_controls_ymax"),
                ),
            ),
            ui.layout_columns(
                plot_card(
                    "Study routine distribution",
                    "routine_plot",
                    "Grouped bar chart showing study routines within each deadline pattern. "
                    "Switch between percentage and count views. Hover bars for exact values.",
                ),
                ui.card(
                    how_to_read_card(
                        "How to read this",
                        "Bars show **routines within each deadline pattern**. "
                        "Counts and percentages appear alongside every group. "
                        "The sample size beside each deadline pattern is the total number of respondents in that group. "
                        "Small sample sizes (e.g., n=1 for 'cram the day before') mean estimates are unstable.",
                    ),
                    insight_card(
                        "Live permutation chi-square test",
                        "routine_result",
                    ),
                    class_="insight-card",
                ),
                col_widths=[8, 4],
            ),
        ),
        # About Tab
        ui.nav_panel(
            "About",
            ui.card(
                ui.card_header("About this study"),
                ui.markdown(
                    """
### About
This project examines how syllabus assessment weightings, particularly exam-heavy versus assignment-heavy course structures, relate to students’ academic experiences and expected performance. It evaluates students’ perceptions of grading fairness, competing deadlines, study habits, academic stress and expected grades across different assessment formats. Data was collected through a student survey. The goal was to understand whether students feel that one assessment structure provides a fairer and more manageable learning experience than the other, and whether students expect to perform differently depending on how their courses are graded.

### Sampling and framing
A total of  66 students participated in the survey. Responses were collected through an online Google forms questionnaire, distributed.Therefore, the responses represent a convenience sample rather than a true random sample.
The survey collected students' opinions and experiences regarding their courses, including their study routines, perceived stress, grading fairness, and expected grades.

### Research Questions

Our study focuses on four research questions:

**RQ1 – Perceived Grading Fairness**

Does perceived fairness of the grading scheme differ between exam-heavy courses (where final exams account for 40% or more of the grade) and assignment-heavy courses (where continuous coursework accounts for 60% or more)?

**RQ2 – Academic Stress**

Is there a positive relationship between the percentage weight placed on tests and exams and students' self-reported stress levels?

**RQ3 – Assessment Deadlines and Study Habits**

Does the frequency and spacing of assessment deadlines relate to how consistently students study throughout the semester?

**RQ4 – Expected Academic Performance**

Do students expect to achieve higher grades in courses with heavy final exams (40% or more) or courses with heavy coursework (60% or more assignments)?

### Limitations and Considerations

- Our 66 participants were volunteers recruited through lectures, tutorials, and survey exchanges. This convenience sample may not represent the entire STA304H5 student population.
- Stress levels, fairness ratings, and expected grades were based on students' personal opinions rather than verified academic records.
- Some categories, particularly students who reported cramming the day before an assessment, had very few responses, making subgroup comparisons less reliable.
- Rating scales (1–10) and grade categories represent ordered responses. Therefore, means and regression results should be interpreted with caution.
- The survey did not collect the actual percentage of grades allocated to exams, limiting our ability to directly investigate the relationship between exam weight and stress.


### Team
Isabel Campuzano, Harsh Dhabalia, Kashish Panchal, and Mughil Saravanakumar.
"""
                ),
                class_="about-card",
            ),
        ),
        title="Syllabus Assessment Weightings",
        header=ui.tags.div(
            ui.tags.link(rel="stylesheet", href="styles.css"),
            ui.HTML(FILTER_CSS),
        ),
        sidebar=global_sidebar(),
        fillable=True,
        theme=ui.Theme(),
    )


# Additional CSS for collapsible filters (injected via header)
FILTER_CSS = """
<style>
.modebar, .modebar-container, .js-plotly-plot .modebar { display: none !important; }
.js-plotly-plot .plotly .nsewdrag,
.js-plotly-plot .plotly .drag,
.js-plotly-plot .plotly .cursor-crosshair { cursor: default !important; }
.control-checkbox { display: flex; align-items: flex-end; min-height: 42px; }
.control-checkbox .form-check { width: 100%; }
.plot-help-wrapper { padding: var(--space-3) var(--space-5) 0; }
.plot-help { color: var(--ink-muted); font-size: var(--text-sm); line-height: var(--leading-relaxed); margin: 0; }
.card-subtitle { color: var(--ink-muted); font-size: var(--text-xs); font-weight: var(--font-normal); margin-left: var(--space-2); }
@media (max-width: 768px) {
  .sidebar-toggle { display: flex; align-items: center; justify-content: center; width: 44px; height: 44px; background: var(--surface); border: 1px solid var(--border-default); border-radius: var(--radius-md); }
  .sidebar-toggle:focus-visible { outline: 2px solid var(--border-focus); outline-offset: 2px; }
}
</style>
"""
