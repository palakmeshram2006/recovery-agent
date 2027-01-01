"""Compares three designs on the same orders: python evaluate.py"""
import contextlib
import io

from actions import STEPS, StepError, new_world, rule_chooser
from agent import run_agent, run_with_retry
from checker import check_warehouse


def no_recovery(order, world):
    state = {"order": order, "banned": [], "lessons": [],
             "chooser": rule_chooser, "checker": None}
    try:
        for action, _, _ in STEPS:
            run_with_retry(action, state, world)
        return "SUCCESS"
    except StepError:
        return "FAILED"


def recovery(order, world):
    return run_agent(order, world, approve=lambda: True)


def with_checker(order, world):
    return run_agent(order, world, approve=lambda: True,
                     checker=check_warehouse)


orders = [{"city": city, "qty": qty, "amount": 500 * qty}
          for city in ("Pune", "Mumbai", "Delhi") for qty in range(1, 7)]

for design in (no_recovery, recovery, with_checker):
    success = broken = 0
    for order in orders:
        world = new_world()
        with contextlib.redirect_stdout(io.StringIO()):
            result = design(order, world)
        if result == "SUCCESS":
            success += 1
        elif (world["stock"], world["money"]) != (new_world()["stock"], 0):
            broken += 1  # failed and left stock or money changed
    print(f"{design.__name__:13} completed {success}/{len(orders)}, "
          f"left broken {broken}")
