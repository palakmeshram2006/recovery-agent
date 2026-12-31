"""A tiny self-recovering agent that processes an online order."""


class TemporaryError(Exception):
    """A problem that may go away if we try again."""


class StepError(Exception):
    """A real failure. 'cause' names the earlier step that led to it."""
    def __init__(self, message, cause=None):
        super().__init__(message)
        self.cause = cause


# ---------- The pretend business ----------
DELIVERS_TO = {"Mumbai": ["Mumbai"], "Pune": ["Pune", "Mumbai"]}


def new_world():
    return {"stock": {"Mumbai": 5, "Pune": 3}, "money": 0, "payment_calls": 0}


# ---------- Actions and how to undo them ----------
def pick_warehouse(state, world):
    # Weakness on purpose: it checks stock but forgets the customer's city
    for name, qty in world["stock"].items():
        if name not in state["banned"] and qty >= state["order"]["qty"]:
            state["warehouse"] = name
            print(f"   picked {name}")
            return
    raise StepError("no suitable warehouse left")


def reserve_stock(state, world):
    world["stock"][state["warehouse"]] -= state["order"]["qty"]


def release_stock(state, world):
    world["stock"][state["warehouse"]] += state["order"]["qty"]


def charge_payment(state, world):
    world["payment_calls"] += 1
    if world["payment_calls"] == 1:  # fake a network problem once
        raise TemporaryError("payment gateway timed out")
    world["money"] += state["order"]["amount"]


def refund_payment(state, world):
    world["money"] -= state["order"]["amount"]


def book_courier(state, world):
    city = state["order"]["city"]
    if city not in DELIVERS_TO[state["warehouse"]]:
        raise StepError(f"{state['warehouse']} cannot deliver to {city}",
                        cause="pick_warehouse")


def send_email(state, world):
    print("   email sent to customer")


# (action, undo, needs human approval)
STEPS = [
    (pick_warehouse, None, False),
    (reserve_stock, release_stock, False),
    (charge_payment, refund_payment, False),
    (book_courier, None, False),
    (send_email, None, True),  # an email cannot be unsent
]


# ---------- The agent ----------
def run_with_retry(action, state, world, tries=3):
    for attempt in range(1, tries + 1):
        try:
            action(state, world)
            return
        except TemporaryError as error:
            print(f"   attempt {attempt} failed: {error}")
    raise StepError(f"{action.__name__} failed {tries} times")


def rollback(done, state, world):
    for action, undo, _ in reversed(done):
        if undo:
            undo(state, world)
            print(f"   rolled back {action.__name__}")


def run_agent(order, world):
    state = {"order": order, "banned": []}
    done = []
    recoveries = 0

    while len(done) < len(STEPS):
        step = STEPS[len(done)]
        action, _, needs_approval = step
        print(f"-> {action.__name__}")

        if needs_approval and input("   Approve? (y/n): ").strip().lower() != "y":
            rollback(done, state, world)
            return "CANCELLED by human"

        try:
            run_with_retry(action, state, world)
            done.append(step)
        except StepError as error:
            print(f"!! FAILURE: {error}")
            recoveries += 1
            names = [s[0].__name__ for s in done]
            if error.cause not in names or recoveries > 3:
                rollback(done, state, world)
                return "NEEDS HUMAN HELP"

            print(f"   source of the mistake: {error.cause}")
            start = names.index(error.cause)
            rollback(done[start:], state, world)
            state["banned"].append(state["warehouse"])  # don't repeat it
            del done[start:]

    return "SUCCESS"


if __name__ == "__main__":
    world = new_world()
    order = {"city": "Pune", "qty": 1, "amount": 500}
    print("RESULT:", run_agent(order, world))
    print("FINAL STATE:", world["stock"], "money:", world["money"])
