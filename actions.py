"""The pretend business: errors, data, actions and their undo functions."""


class TemporaryError(Exception):
    """A problem that may go away if we try again."""


class StepError(Exception):
    """A real failure. 'cause' names the earlier step that led to it."""
    def __init__(self, message, cause=None):
        super().__init__(message)
        self.cause = cause


DELIVERS_TO = {"Mumbai": ["Mumbai"], "Pune": ["Pune", "Mumbai"]}


def new_world():
    return {"stock": {"Mumbai": 5, "Pune": 3}, "money": 0, "payment_calls": 0}


def rule_chooser(order, stock, banned, lessons):
    # Weakness on purpose: it checks stock but forgets the customer's city
    for name, qty in stock.items():
        if name not in banned and qty >= order["qty"]:
            return name
    raise StepError("no suitable warehouse left")


def pick_warehouse(state, world):
    while True:  # ends because the chooser fails when no option is left
        name = state["chooser"](
            state["order"], world["stock"], state["banned"], state["lessons"])
        checker = state["checker"]
        reason = checker(state["order"], name) if checker else None
        if reason is None:
            break
        print(f"   checker rejected: {reason}")
        state["banned"].append(name)
        state["lessons"].append(reason)
    state["warehouse"] = name
    print(f"   picked {name}")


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
