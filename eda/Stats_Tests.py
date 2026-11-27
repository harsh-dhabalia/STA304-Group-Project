import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

df = pd.read_csv("data-raw/survey_raw.csv")

# Test 1: RQ1 Paired t-test (Fairness)
t_stat_q1, p_val_q1 = stats.ttest_rel(
    df['fairness_exam_heavy'], df['fairness_non_exam']
)
print(f"RQ1 Paired t-test: t = {t_stat_q1:.3f}, p = {p_val_q1:.4f}")

# Test 2: RQ4 Paired t-test (Expected Grades)
t_stat_q4, p_val_q4 = stats.ttest_rel(
    df['expected_grade_exam_heavy'], df['expected_grade_non_exam']
)
print(f"RQ4 Paired t-test: t = {t_stat_q4:.3f}, p = {p_val_q4:.4f}")

# Test 3: RQ3 Chi-Square Test of Independence
contingency_table = pd.crosstab(
    df['deadline_distribution'], df['study_routine']
)
chi2_stat, p_val_chi2, dof, expected = stats.chi2_contingency(
    contingency_table
)
print(
    f"RQ3 Chi-Square Test: Chi2 = {chi2_stat:.3f}, dof = {dof}, p ="
    f" {p_val_chi2:.4f}"
)

# Test 4: RQ2 Simple Linear Regression
slope, intercept, r_value, p_value, std_err = stats.linregress(
    df['fairness_exam_heavy'], df['stress_level_exam_heavy']
)
print(
    f"RQ2 Linear Regression: slope = {slope:.3f}, intercept = {intercept:.3f},"
    f" R2 = {r_value**2:.3f}, p = {p_value:.4f}"
)

# Test 5: Advanced Statistical Test (Multiple Linear Regression)
model_mult = smf.ols(
    'expected_grade_exam_heavy ~ stress_level_exam_heavy + deadline_distribution + fairness_exam_heavy', 
    data=df
).fit()
print(model_mult.summary())