import tempfile
import unittest
from pathlib import Path

from trajectory_ir.runtime.policy import (
    PolicyError,
    ProjectorPolicy,
    load_projector_policy,
    policy_from_mapping,
)


class DefaultBudgetValidationTests(unittest.TestCase):
    def test_boolean_mapping_is_rejected(self):
        for value in (True, False):
            with (
                self.subTest(value=value),
                self.assertRaisesRegex(PolicyError, "default_budget must be an integer"),
            ):
                policy_from_mapping({"default_budget": value})

    def test_boolean_json_or_yaml_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            for suffix in (".json", ".yaml"):
                for value in ("true", "false"):
                    with self.subTest(suffix=suffix, value=value):
                        src = (
                            '{"default_budget": ' + value + "}"
                            if suffix == ".json"
                            else "default_budget: " + value + "\n"
                        )
                        path = Path(tmp) / ("policy" + suffix)
                        path.write_text(src, encoding="utf-8")
                        with self.assertRaisesRegex(
                            PolicyError, "default_budget must be an integer"
                        ):
                            load_projector_policy(path)

    def test_direct_boolean_budget_is_rejected(self):
        for value in (True, False):
            with (
                self.subTest(value=value),
                self.assertRaisesRegex(PolicyError, "default_budget must be an integer"),
            ):
                ProjectorPolicy(default_budget=value)

    def test_integer_and_none_controls_are_preserved(self):
        for value in (None, 0, 1, 50000):
            with self.subTest(value=value):
                result = policy_from_mapping({"default_budget": value})
                self.assertEqual(result.default_budget, value)

    def test_other_invalid_values_still_rejected(self):
        for value in (-1, "50000", 0.5):
            with self.subTest(value=value), self.assertRaises(PolicyError):
                policy_from_mapping({"default_budget": value})


if __name__ == "__main__":
    unittest.main()
