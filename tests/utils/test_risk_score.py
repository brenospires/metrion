import unittest

from utils.risk_score import (
    classify_risk_score,
    clip_score,
    score_higher_value_is_riskier,
    score_higher_value_is_safer,
    score_lower_value_is_riskier,
    score_lower_value_is_safer,
)


class TestRiskScoreUtils(unittest.TestCase):
    def test_clip_score_bounds_values(self) -> None:
        self.assertEqual(clip_score(-10.0), 0.0)
        self.assertEqual(clip_score(40.0), 40.0)
        self.assertEqual(clip_score(110.0), 100.0)

    def test_classify_risk_score(self) -> None:
        self.assertEqual(classify_risk_score(None), "Unavailable")
        self.assertEqual(classify_risk_score(10.0), "Very low risk")
        self.assertEqual(classify_risk_score(30.0), "Low")
        self.assertEqual(classify_risk_score(50.0), "Moderate risk")
        self.assertEqual(classify_risk_score(70.0), "High risk")
        self.assertEqual(classify_risk_score(90.0), "Very high risk")

    def test_scores_company_metric_directions(self) -> None:
        self.assertEqual(
            score_higher_value_is_safer(value=1.5, strong=2.0, weak=1.0),
            50.0,
        )
        self.assertEqual(
            score_lower_value_is_safer(value=0.5, strong=0.25, weak=0.75),
            50.0,
        )

    def test_scores_macro_metric_directions(self) -> None:
        self.assertEqual(
            score_higher_value_is_riskier(value=5.0, low=2.0, high=8.0),
            50.0,
        )
        self.assertEqual(
            score_lower_value_is_riskier(value=1.0, low=-2.0, high=4.0),
            50.0,
        )


if __name__ == "__main__":
    unittest.main()
