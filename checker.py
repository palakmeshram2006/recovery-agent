"""The checker: reviews a decision against business rules before acting."""
from actions import DELIVERS_TO


def check_warehouse(order, warehouse):
    """Return the reason for rejecting, or None if the choice is fine."""
    if order["city"] not in DELIVERS_TO.get(warehouse, []):
        return f"{warehouse} does not deliver to {order['city']}"
    return None
