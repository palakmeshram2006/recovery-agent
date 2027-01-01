"""python main.py (AI)   or   python main.py --simple (fixed rule)"""
import sys

from actions import new_world, rule_chooser
from agent import run_agent
from llm import ask_ai

chooser = rule_chooser if "--simple" in sys.argv else ask_ai
world = new_world()
order = {"city": "Pune", "qty": 1, "amount": 500}
print("RESULT:", run_agent(order, world, chooser=chooser,
                           memory_file="memory.json"))
print("FINAL STATE:", world["stock"], "money:", world["money"])
