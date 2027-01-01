import unittest

from actions import new_world
from agent import run_agent
from checker import check_warehouse


class CheckerTests(unittest.TestCase):
    def test_bad_choice_is_stopped_before_payment(self):
        world = new_world()
        order = {"city": "Pune", "qty": 1, "amount": 500}
        result = run_agent(order, world, approve=lambda: True,
                           checker=check_warehouse)
        self.assertEqual(result, "SUCCESS")
        self.assertEqual(world["stock"], {"Mumbai": 5, "Pune": 2})
        self.assertEqual(world["money"], 500)
