import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from varimodus.rules import MatchOperator, Rule


class TestRuleEngine(unittest.TestCase):
    def test_equals_and_not_equals(self) -> None:
        rule_eq = Rule("env", MatchOperator.EQUALS, "production")
        rule_neq = Rule("env", MatchOperator.NOT_EQUALS, "production")

        self.assertTrue(rule_eq.evaluate({"env": "production"}))
        self.assertFalse(rule_eq.evaluate({"env": "staging"}))
        self.assertFalse(rule_eq.evaluate({}))

        self.assertFalse(rule_neq.evaluate({"env": "production"}))
        self.assertTrue(rule_neq.evaluate({"env": "staging"}))

    def test_in_and_not_in(self) -> None:
        rule_in = Rule("region", MatchOperator.IN, ["us-east-1", "us-west-2"])
        rule_notin = Rule("region", MatchOperator.NOT_IN, ["us-east-1", "us-west-2"])

        self.assertTrue(rule_in.evaluate({"region": "us-east-1"}))
        self.assertFalse(rule_in.evaluate({"region": "eu-central-1"}))

        self.assertFalse(rule_notin.evaluate({"region": "us-east-1"}))
        self.assertTrue(rule_notin.evaluate({"region": "eu-central-1"}))

    def test_contains_and_glob(self) -> None:
        rule_contains = Rule("roles", MatchOperator.CONTAINS, "admin")
        rule_glob = Rule("hostname", MatchOperator.GLOB, "prod-db-*.internal")

        self.assertTrue(rule_contains.evaluate({"roles": ["user", "admin"]}))
        self.assertFalse(rule_contains.evaluate({"roles": ["user"]}))

        self.assertTrue(rule_glob.evaluate({"hostname": "prod-db-01.internal"}))
        self.assertFalse(rule_glob.evaluate({"hostname": "dev-db-01.internal"}))

    def test_numerical_comparisons(self) -> None:
        rule_gt = Rule("tier", MatchOperator.GREATER_THAN, 2)
        rule_lt = Rule("tier", MatchOperator.LESS_THAN, 5)

        self.assertTrue(rule_gt.evaluate({"tier": 3}))
        self.assertFalse(rule_gt.evaluate({"tier": 2}))

        self.assertTrue(rule_lt.evaluate({"tier": 4}))
        self.assertFalse(rule_lt.evaluate({"tier": 5}))
