"""The controller: runs steps, retries, rolls back and asks a human."""
import memory
from actions import STEPS, StepError, TemporaryError, rule_chooser


def ask_human():
    return input("   Approve? (y/n): ").strip().lower() == "y"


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


def run_agent(order, world, approve=ask_human, chooser=rule_chooser,
              memory_file=None, checker=None):
    state = {"order": order, "banned": [], "lessons": [],
             "chooser": chooser, "checker": checker}
    if memory_file:
        past = memory.load(memory_file).get(order["city"], {})
        state["banned"] = list(past)
        state["lessons"] = list(past.values())
        if past:
            print(f"(memory) avoiding {', '.join(past)}")
    done = []
    recoveries = 0

    while len(done) < len(STEPS):
        step = STEPS[len(done)]
        action, _, needs_approval = step
        print(f"-> {action.__name__}")

        if needs_approval and not approve():
            rollback(done, state, world)
            return "CANCELLED by human"

        try:
            run_with_retry(action, state, world)
            done.append(step)
        except StepError as error:
            print(f"!! FAILURE: {error}")
            recoveries += 1
            state["lessons"].append(str(error))
            names = [s[0].__name__ for s in done]
            if error.cause not in names or recoveries > 3:
                rollback(done, state, world)
                return "NEEDS HUMAN HELP"

            print(f"   source of the mistake: {error.cause}")
            start = names.index(error.cause)
            rollback(done[start:], state, world)
            state["banned"].append(state["warehouse"])  # don't repeat it
            if memory_file:
                memory.remember(memory_file, order["city"],
                                state["warehouse"], str(error))
            del done[start:]

    return "SUCCESS"
