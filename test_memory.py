import tempfile
import unittest
from pathlib import Path

from actions import new_world
from agent import run_agent
from memory import load


class MemoryTests(unittest.TestCase):
    def test_mistake_is_remembered(self):
        order = {"city": "Pune", "qty": 1, "amount": 500}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "memory.json"
            run_agent(order, new_world(), approve=lambda: True, memory_file=path)
            self.assertIn("Mumbai", load(path)["Pune"])
            # Second run must not even try the warehouse that failed
            world = new_world()
            world["stock"]["Pune"] = 0
            result = run_agent(order, world, approve=lambda: True,
                               memory_file=path)
            self.assertEqual(result, "NEEDS HUMAN HELP")
            self.assertEqual(world["stock"]["Mumbai"], 5)
