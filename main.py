"""Start here: python main.py"""
from actions import new_world
from agent import run_agent

world = new_world()
order = {"city": "Pune", "qty": 1, "amount": 500}
print("RESULT:", run_agent(order, world))
print("FINAL STATE:", world["stock"], "money:", world["money"])
