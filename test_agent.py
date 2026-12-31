"""Automatic checks: python -m unittest"""
import unittest

from actions import new_world
from agent import run_agent


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.world = new_world()
        self.order = {"city": "Pune", "qty": 1, "amount": 500}

    def test_recovers_from_wrong_warehouse(self):
        result = run_agent(self.order, self.world, approve=lambda: True)
        self.assertEqual(result, "SUCCESS")
        self.assertEqual(self.world["stock"], {"Mumbai": 5, "Pune": 2})
        self.assertEqual(self.world["money"], 500)

    def test_rejection_undoes_everything(self):
        result = run_agent(self.order, self.world, approve=lambda: False)
        self.assertEqual(result, "CANCELLED by human")
        self.assertEqual(self.world["stock"], {"Mumbai": 5, "Pune": 3})
        self.assertEqual(self.world["money"], 0)

    def test_unknown_city_asks_for_help(self):
        self.order["city"] = "Delhi"
        result = run_agent(self.order, self.world, approve=lambda: True)
        self.assertEqual(result, "NEEDS HUMAN HELP")
        self.assertEqual(self.world["stock"], {"Mumbai": 5, "Pune": 3})
        self.assertEqual(self.world["money"], 0)


if __name__ == "__main__":
    unittest.main()
