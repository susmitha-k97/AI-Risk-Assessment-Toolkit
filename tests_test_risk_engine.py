import unittest
from src.risk_engine import checklist_frame, assess

class RiskEngineTests(unittest.TestCase):
    def test_all_yes_is_zero_low(self):
        controls = checklist_frame().to_dict(orient="records")
        result = assess([{**c, "response": "Yes"} for c in controls])
        self.assertEqual(result["risk_score"], 0.0)
        self.assertEqual(result["risk_level"], "Low")

    def test_all_no_is_100_high(self):
        controls = checklist_frame().to_dict(orient="records")
        result = assess([{**c, "response": "No"} for c in controls])
        self.assertEqual(result["risk_score"], 100.0)
        self.assertEqual(result["risk_level"], "High")

    def test_not_applicable_is_excluded(self):
        result = assess([
            {"control_id": "A", "category": "Test", "question": "Q1", "response": "Yes"},
            {"control_id": "B", "category": "Test", "question": "Q2", "response": "Not applicable"},
        ])
        self.assertEqual(result["applicable_controls"], 1)
        self.assertEqual(result["not_applicable_controls"], 1)
        self.assertEqual(result["risk_score"], 0.0)

    def test_empty_applicable_set_raises(self):
        with self.assertRaises(ValueError):
            assess([{"response": "Not applicable"}])

if __name__ == "__main__":
    unittest.main()
