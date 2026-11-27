
def format_p_value(p):
    if p < 0.0001:
        return "p < 0.0001"

    return f"p = {p:.4f}"


def paired_interpretation(result):
    if not result["eligible"]:
        return result.get("reason", "Not enough data to perform this analysis.")

    direction = (
        "higher" if result["mean_difference"] > 0 else "lower"
    )

    amount = abs(result["mean_difference"])

    explanation = (
        "The paired t-test compares fairness ratings for the "
        "two course types within the same respondents. "
        "The mean paired difference represents the average "
        "difference in fairness ratings between the two course types."
    )

    if result["p"] < 0.05:
        conclusion = (
            f"The results provide evidence that exam-heavy courses "
            f"have about {amount:.1f} fairness points {direction} "
            "than non-exam-heavy courses on average."
        )
    else:
        conclusion = (
            "The results do not provide sufficient evidence "
            "of a difference in fairness between the two course types."
        )

    return (
        f"{explanation} "
        f"The mean paired difference is "
        f"{result['mean_difference']:.2f} "
        f"(95% confidence interval "
        f"{result['ci_low']:.2f} to {result['ci_high']:.2f}). "
        f"The paired t-test gives "
        f"t = {result['t']:.3f}, "
        f"df = {result['df']}, "
        f"{format_p_value(result['p'])}. "
        f"{conclusion}"
    )


def scatter_interpretation(result, x_label, y_label):
    if not result["eligible"]:
        return result.get("reason", "Not enough data to perform this analysis.")

    x_name = x_label.lower()
    y_name = y_label.lower()
    explanation = (
        "Pearson r describes the direction and strength of a linear "
        "association. The regression slope estimates the average change "
        f"in {y_name} for each one-point increase in {x_name}."
    )

    if result["pearson_p"] < 0.05:
        conclusion = (
            f"The results provide evidence of a linear association between "
            f"{x_name} and {y_name}."
        )
    else:
        conclusion = (
            f"The results do not provide sufficient evidence of a linear "
            f"association between {x_name} and {y_name}."
        )

    return (
        f"{explanation} "
        f"For {x_name} and {y_name}, "
        f"Pearson r = {result['pearson_r']:.3f} "
        f"({format_p_value(result['pearson_p'])}). "
        f"Regression slope = {result['slope']:.3f} points of {y_name} per "
        f"one-point increase in {x_name} "
        f"({format_p_value(result['regression_p'])}). "
        f"{conclusion}"
    )


def routine_interpretation(result):
    if not result["eligible"]:
        return result.get("reason", "Not enough data to perform this analysis.")

    warning = ""

    if result["sparse"]:
        warning = (
            f" Warning: {result['low_expected_count']} table cells "
            "have an expected count below 5. "
            "The usual chi-square calculation may be inaccurate, "
            "so this analysis uses a permutation test."
        )

    explanation = (
        "The chi-square test examines whether the two categorical "
        "variables are associated. A permutation test checks whether "
        "the observed result could reasonably occur by chance. "
        "It does this by repeatedly rearranging the data and "
        "comparing the resulting chi-square values with the "
        "original result."
    )

    if result["p"] < 0.05:
        conclusion = (
            "The results provide evidence of an association "
            "between the two variables."
        )
    else:
        conclusion = (
            "The results do not provide sufficient evidence "
            "of an association between the two variables."
        )

    return (
        f"{explanation} "
        f"Chi-square = {result['chi2']:.3f}, "
        f"df = {result['dof']}, "
        f"permutation {format_p_value(result['p'])}. "
        f"{conclusion}{warning}"
    )
