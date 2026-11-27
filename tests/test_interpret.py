import unittest

import pandas as pd

from components.interpret import scatter_interpretation
from components.stats import scatter_statistics


class ScatterInterpretationTests(unittest.TestCase):
    def setUp(self):
        self.result = {
            "eligible": True,
            "pearson_r": 0.356,
            "pearson_p": 0.0033,
            "slope": 0.284,
            "regression_p": 0.0033,
        }

    def test_explains_association_and_regression(self):
        interpretation = scatter_interpretation(
            self.result, "Competing Deadlines", "Stress"
        )

        self.assertIn("competing deadlines and stress", interpretation)
        self.assertIn("direction and strength of a linear association", interpretation)
        self.assertNotIn("Spearman", interpretation)
        self.assertNotIn("monotonic association", interpretation)
        self.assertNotIn("using ranks", interpretation)
        self.assertIn(
            "average change in stress for each one-point increase in competing deadlines",
            interpretation,
        )
        self.assertIn("p = 0.0033", interpretation)
        self.assertIn(
            "provide evidence of a linear association between competing deadlines and stress",
            interpretation,
        )
        self.assertNotIn("causation", interpretation)
        self.assertNotIn("responses", interpretation)

    def test_nonsignificant_correlation_has_casewise_conclusion(self):
        self.result["pearson_p"] = 0.08
        self.result["regression_p"] = 0.08

        interpretation = scatter_interpretation(
            self.result, "Competing Deadlines", "Stress"
        )

        self.assertIn(
            "do not provide sufficient evidence of a linear association",
            interpretation,
        )

    def test_ineligible_result_keeps_reason(self):
        interpretation = scatter_interpretation(
            {"eligible": False, "reason": "Not enough responses."},
            "Competing Deadlines",
            "Stress",
        )

        self.assertEqual(interpretation, "Not enough responses.")

    def test_scatter_statistics_omits_spearman_test(self):
        data = pd.DataFrame({"x": range(10), "y": range(10)})

        result = scatter_statistics(data, "x", "y")

        self.assertTrue(result["eligible"])
        self.assertNotIn("spearman_rho", result)
        self.assertNotIn("spearman_p", result)


if __name__ == "__main__":
    unittest.main()
