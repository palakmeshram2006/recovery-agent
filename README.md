# Self-Recovering AI Agent

A prototype agent that processes a simulated online order. It detects failures,
goes back to the step that caused them, undoes reversible actions and asks a
human before doing something that cannot be undone.

## Problem statement
In long, multi-step tasks, an AI agent can make one wrong decision and keep
acting on it. The goal is to build a self-monitoring agent that notices the
failure and recovers safely instead of blindly continuing.

## Features
- Retries temporary errors (up to 3 attempts)
- Rolls back reversible actions in reverse order
- Checks decisions against a business rule before acting
- Asks for human approval before sending the email
- Remembers failed delivery choices between runs
- Uses a Gemini model or a simple rule to choose the warehouse

## Workflow
```mermaid
flowchart TD
    A[Order received] --> B[Pick warehouse]
    B --> C{Checker accepts?}
    C -- No --> B
    C -- Yes --> D[Reserve stock]
    D --> E[Charge payment]
    E --> F{Courier can deliver?}
    F -- No --> G[Refund, release stock, ban warehouse]
    G --> B
    F -- Yes --> H{Human approves?}
    H -- No --> I[Undo everything]
    H -- Yes --> J[Send email]
```
If no suitable warehouse remains, the agent undoes any changes and asks for help.

## Business rules
| Warehouse | Starting stock | Delivers to |
|---|---|---|
| Mumbai | 5 | Mumbai |
| Pune | 3 | Pune, Mumbai |

## Project structure
| File | Purpose |
|---|---|
| `main.py` | Runs one order in the terminal |
| `agent.py` | Controls retry, rollback, approval and memory |
| `actions.py` | Order steps, undo functions and errors |
| `checker.py` | Delivery-area rule |
| `llm.py` | Asks Gemini to choose a warehouse |
| `memory.py` | Saves and loads past mistakes |
| `app.py` | Streamlit demo screen |
| `evaluate.py` | Compares three designs |
| `test_*.py` | Automated tests |

## Setup
Requires Python and Git.

```
git clone https://github.com/palakmeshram2006/recovery-agent.git
cd recovery-agent
python -m pip install -r requirements.txt
```

For the AI version, create a key in Google AI Studio and set it (PowerShell):
```
$env:GEMINI_API_KEY="your-key"
```
Never save the key in the code or upload it.

## Usage
| Command | What it does |
|---|---|
| `python main.py --simple` | Rule-based run, no API key needed |
| `python main.py` | AI chooses the warehouse |
| `python main.py --simple --no-checker` | Shows failure and rollback |
| `python -m streamlit run app.py` | Opens the demo screen |
| `python -m unittest` | Runs the tests |
| `python evaluate.py` | Prints the comparison |

To see the rollback again, delete `memory.json` first.

## Testing
The 5 tests check that the agent recovers from a wrong warehouse, undoes
everything when approval is refused, asks for help for an unknown city,
remembers a mistake, and completes an order with the checker on.

## Results
18 orders (3 cities, quantities 1 to 6) using the rule-based chooser:

| Design | Completed | Failures leaving wrong money or stock |
|---|---|---|
| No recovery | 5 | 10 |
| Recovery | 8 | 0 |
| Recovery and checker | 8 | 0 |

Only 8 of the 18 orders can be fulfilled.

## Limitations
- Payment, courier and email are simulated.
- The cause of a courier failure is labelled in the code, not diagnosed by AI.
- The checker is a fixed rule, not a second AI agent.
- Memory never expires.
- The demo screen uses the rule-based chooser without memory.
- The results do not measure the AI model's accuracy.

## Future work
- Diagnose unknown failure causes automatically
- Add more business rules and failure types
- Let old memories expire
- Measure the AI chooser over many orders

## Author
GitHub: [palakmeshram2006](https://github.com/palakmeshram2006)
