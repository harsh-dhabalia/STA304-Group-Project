import numpy as np
import pandas as pd
from scipy import stats


def paired_fairness(data):
    if len(data) < 10:
        return {"n": len(data), "eligible": False}
    differences = data["fairness_exam_heavy"] - data["fairness_non_exam"]
    if differences.nunique() < 2:
        return {"n": len(data), "eligible": False, "reason": "There is no variation in the paired differences."}
    test = stats.ttest_rel(
        data["fairness_exam_heavy"],
        data["fairness_non_exam"],
        nan_policy="omit",
    )
    ci = stats.ttest_rel(
        data["fairness_exam_heavy"],
        data["fairness_non_exam"],
    ).confidence_interval()
    return {
        "n": len(data),
        "eligible": True,
        "mean_difference": float(differences.mean()),
        "ci_low": float(ci.low),
        "ci_high": float(ci.high),
        "t": float(test.statistic),
        "df": len(differences) - 1,
        "p": float(test.pvalue),
    }


def scatter_statistics(data, x_var, y_var):
    if len(data) < 10:
        return {"n": len(data), "eligible": False}
    if data[x_var].nunique() < 2 or data[y_var].nunique() < 2:
        return {"n": len(data), "eligible": False, "reason": "One of the selected variables has no variation."}
    pearson = stats.pearsonr(data[x_var], data[y_var])
    regression = stats.linregress(data[x_var], data[y_var])
    return {
        "n": len(data),
        "eligible": True,
        "pearson_r": float(pearson.statistic),
        "pearson_p": float(pearson.pvalue),
        "slope": float(regression.slope),
        "intercept": float(regression.intercept),
        "regression_p": float(regression.pvalue),
    }


def monte_carlo_chi_square(data, permutations=10000, seed=304):
    if len(data) < 10:
        return {"n": len(data), "eligible": False}
    contingency = pd.crosstab(data["deadline_distribution"], data["study_routine"])
    if contingency.shape[0] < 2 or contingency.shape[1] < 2:
        return {"n": len(data), "eligible": False, "reason": "The table needs at least two rows and two columns."}
    observed = contingency.to_numpy(dtype=int)
    chi2, classical_p, dof, expected = stats.chi2_contingency(observed)

    rng = np.random.default_rng(seed)
    row_totals = observed.sum(axis=1)
    col_totals = observed.sum(axis=0)
    extreme = 0
    for _ in range(permutations):
        # Permute a flattened contingency table by sampling the fixed column counts.
        permuted_labels = rng.permutation(np.repeat(np.arange(observed.shape[1]), col_totals))
        permuted = np.zeros_like(observed)
        row_cursor = 0
        for row, row_total in enumerate(row_totals):
            labels = permuted_labels[row_cursor:row_cursor + row_total]
            permuted[row] = np.bincount(labels, minlength=observed.shape[1])
            row_cursor += row_total
        simulated_chi2 = stats.chi2_contingency(permuted, correction=False)[0]
        if simulated_chi2 >= chi2:
            extreme += 1

    sparse = bool((expected < 5).any())
    low_expected_count = int((expected < 5).sum())
    return {
        "n": len(data),
        "eligible": True,
        "chi2": float(chi2),
        "dof": int(dof),
        "p": (extreme + 1) / (permutations + 1),
        "sparse": sparse,
        "low_expected_count": low_expected_count,
        "contingency": contingency,
    }
