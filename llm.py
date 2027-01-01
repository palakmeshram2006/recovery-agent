"""Asks a Gemini model to choose the warehouse."""
from google import genai

from actions import StepError, TemporaryError

MODEL = "gemini-3.8-flash"


def ask_ai(order, stock, banned, lessons):
    options = {name: qty for name, qty in stock.items()
               if name not in banned and qty >= order["qty"]}
    if not options:
        raise StepError("no suitable warehouse left")

    prompt = (
        f"Choose a warehouse for this order: {order}\n"
        f"Available warehouses and stock: {options}\n"
        f"Earlier failures to learn from: {lessons}\n"
        "Reply with the warehouse name only."
    )
    try:
        client = genai.Client()  # reads GEMINI_API_KEY
        reply = client.interactions.create(model=MODEL, input=prompt)
    except Exception as error:
        raise TemporaryError(f"AI request failed: {error}")

    name = reply.output_text.strip()
    if name not in options:  # never trust AI output blindly
        raise TemporaryError(f"AI gave an invalid answer: {name}")
    return name
