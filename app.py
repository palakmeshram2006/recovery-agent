"""Demo screen: python -m streamlit run app.py"""
import contextlib
import io

import streamlit as st

from actions import new_world
from agent import run_agent
from checker import check_warehouse

st.title("Self-Recovering Agent")
city = st.selectbox("Customer city", ["Pune", "Mumbai", "Delhi"])
qty = st.number_input("Quantity", 1, 6, 1)
use_checker = st.checkbox("Use checker", value=False)
approve = st.checkbox("I approve sending the email", value=True)

if st.button("Process order"):
    world = new_world()
    order = {"city": city, "qty": qty, "amount": 500 * qty}
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        result = run_agent(order, world, approve=lambda: approve,
                           checker=check_warehouse if use_checker else None)
    (st.success if result == "SUCCESS" else st.warning)(result)
    st.code(log.getvalue())
    st.write("Stock:", world["stock"], "Money:", world["money"])
