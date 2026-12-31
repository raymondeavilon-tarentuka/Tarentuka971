import unittest
import importlib.util
import pathlib

RULES_PATH = (
    pathlib.Path(__file__).resolve().parents[1]
    / "mod"
    / "mon_petit_internat"
    / "rules.py"
)
SPEC = importlib.util.spec_from_file_location("internat_rules", str(RULES_PATH))
rules = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(rules)


class BoardingRulesTests(unittest.TestCase):
    def setUp(self):
        self.state = {}

    def test_enrollment_rejects_unknown_plan(self):
        with self.assertRaises(ValueError):
            rules.enroll(self.state, 10, 20, "jour")

    def test_boarding_visits_require_parent_permission_and_presence(self):
        rules.enroll(self.state, 10, 20, "internat")
        with self.assertRaises(ValueError):
            rules.record_visit(self.state, 10, 20)
        rules.set_visits_allowed(self.state, 10, 20, True)
        with self.assertRaises(ValueError):
            rules.record_visit(self.state, 10, 20)
        rules.set_status(self.state, 10, 20, "internat")
        rules.record_visit(self.state, 10, 20)
        self.assertEqual(rules.get_record(self.state, 10, 20)["visits"], 1)

    def test_weekly_fees_and_progress_differ_by_plan(self):
        rules.enroll(self.state, 10, 20, "internat")
        rules.enroll(self.state, 10, 21, "demi")
        self.assertEqual(rules.record_week(self.state, 10, 20, True), (500, 2))
        self.assertEqual(rules.record_week(self.state, 10, 21, True), (250, 1))

    def test_unpaid_week_carries_arrears_without_progress(self):
        rules.enroll(self.state, 10, 20, "demi")
        self.assertEqual(rules.record_week(self.state, 10, 20, False), (250, 0))
        self.assertEqual(rules.record_week(self.state, 10, 20, True), (500, 1))
        record = rules.get_record(self.state, 10, 20)
        self.assertEqual(record["arrears"], 0)
        self.assertEqual(record["weeks"], 1)

    def test_week_without_educator_is_paid_but_has_no_progress(self):
        rules.enroll(self.state, 10, 20, "internat")
        self.assertEqual(
            rules.record_week(self.state, 10, 20, True, supervised=False),
            (500, 0),
        )
        self.assertEqual(rules.get_record(self.state, 10, 20)["progress"], 0)


if __name__ == "__main__":
    unittest.main()

