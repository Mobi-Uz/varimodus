import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from varimodus import ConfigMatrix, FlagDefinition, MatchOperator, Rule


class TestConfigMatrix(unittest.TestCase):
    def setUp(self) -> None:
        self.matrix = ConfigMatrix()
        self.matrix.add_layer(
            "base",
            values={"max_connections": 10, "timeout_ms": 1000, "debug": False},
        )
        self.matrix.add_layer(
            "environment",
            values={"max_connections": 50},
            rules=[
                (Rule("env", MatchOperator.EQUALS, "production"), {"timeout_ms": 2500, "debug": False}),
                (Rule("env", MatchOperator.EQUALS, "development"), {"debug": True}),
            ],
        )

    def test_basic_cascading_and_defaults(self) -> None:
        self.assertEqual(self.matrix.get("max_connections"), 50)
        self.assertEqual(self.matrix.get("non_existent", default="fallback"), "fallback")

    def test_rule_based_resolution(self) -> None:
        prod_res = self.matrix.resolve("timeout_ms", context={"env": "production"})
        self.assertEqual(prod_res.value, 2500)
        self.assertEqual(prod_res.trace.source_layer, "environment")
        self.assertIsNotNone(prod_res.trace.matched_rule)

        dev_res = self.matrix.resolve("debug", context={"env": "development"})
        self.assertTrue(dev_res.value)

        base_res = self.matrix.resolve("timeout_ms", context={"env": "staging"})
        self.assertEqual(base_res.value, 1000)

    def test_feature_flags_and_rollout(self) -> None:
        flag = FlagDefinition(name="new_checkout_flow", default_enabled=True, rollout_percentage=50.0)
        self.matrix.register_flag(flag)

        user_1_enabled = self.matrix.is_flag_enabled("new_checkout_flow", entity_id="user_101")
        user_1_again = self.matrix.is_flag_enabled("new_checkout_flow", entity_id="user_101")
        self.assertEqual(user_1_enabled, user_1_again)

        self.matrix.add_layer(
            "override_layer",
            values={"flag:new_checkout_flow": True},
        )
        self.assertTrue(self.matrix.is_flag_enabled("new_checkout_flow", entity_id="any_user"))

    def test_unregistered_flag(self) -> None:
        self.assertFalse(self.matrix.is_flag_enabled("unknown_flag", entity_id="user1"))
