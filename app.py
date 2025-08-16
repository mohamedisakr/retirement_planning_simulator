import streamlit as st
import pandas as pd
import numpy as np
import requests
import io

from simulator import (
    get_simulation_params,
    inflation_adjusted_income,
    simulate_monte_carlo,
    simulate_growth,
    simulate_drawdown,
    generate_glide_path
)

from visuals import (
    plot_monte_carlo,
    plot_growth,
    plot_drawdown,
    plot_glide_path
)

from notes import generate_planner_notes

# --- Page Config ---
st.set_page_config(
    page_title="Retirement Planning Simulator", layout="centered")
st.title("📈 Retirement Planning Simulator")

st.markdown("""
Upload a client case file or auto-load Sarah Elwood’s profile to simulate retirement outcomes.
""")

# --- Sidebar Inputs ---
st.sidebar.header("Client Profile")
uploaded_file = st.sidebar.file_uploader("Upload CSV", type=["csv"])
default_url = "https://raw.githubusercontent.com/yourusername/yourrepo/main/sarah_elwood_case.csv"
if st.sidebar.button("🔄 Load Sarah Elwood Case"):
    try:
        response = requests.get(default_url)
        uploaded_file = io.StringIO(response.text)
        st.sidebar.success("Sarah's case loaded successfully.")
    except:
        st.sidebar.error("Failed to load Sarah's case.")

# --- Parse CSV ---
if uploaded_file:
    try:
        df = pd.read_csv(uploaded_file)
        client = df.iloc[0]

        # Extract values
        name = client["Name"]
        age = int(client["Age"])
        income = float(client["Annual_Income"])
        contribution = float(client["Annual_Contribution"])
        retirement_age = int(client["Retirement_Age"])
        desired_income = float(client["Desired_Retirement_Income"])
        risk = client["Risk_Tolerance"]

        st.subheader(f"👤 Client Profile: {name}")
        st.markdown(f"""
        - **Age:** {age}  
        - **Annual Income:** £{income:,.0f}  
        - **Annual Contribution:** £{contribution:,.0f}  
        - **Retirement Goal:** Age {retirement_age}  
        - **Desired Retirement Income:** £{desired_income:,.0f}  
        - **Risk Tolerance:** {risk}
        """)

        st.divider()
        st.subheader("🔧 Adjust Inputs (Optional)")
        age = st.number_input("Age", value=age)
        income = st.number_input("Annual Income (£)", value=income)
        contribution = st.number_input(
            "Annual Contribution (£)", value=contribution)
        retirement_age = st.number_input(
            "Retirement Age Goal", value=retirement_age)
        desired_income = st.number_input(
            "Desired Retirement Income (£)", value=desired_income)
        risk = st.selectbox("Risk Tolerance", options=["Conservative", "Moderate", "Aggressive"], index=[
                            "Conservative", "Moderate", "Aggressive"].index(risk))

        st.divider()
        st.subheader("📊 Simulation Results")

        # --- Simulation Parameters ---
        current_age = age
        years_to_retirement = retirement_age - current_age
        retirement_duration = 90 - retirement_age
        inflation_rate = 0.025
        n_simulations = 500

        mean_return, std_dev = get_simulation_params(risk)
        real_income = inflation_adjusted_income(
            desired_income, years_to_retirement, inflation_rate)

        final_balances = simulate_monte_carlo(
            contribution, real_income, years_to_retirement, retirement_duration, mean_return, std_dev, n_simulations)
        success_rate = np.mean(final_balances > 0) * 100
        median_balance = np.median(final_balances)
        p10 = np.percentile(final_balances, 10)
        p90 = np.percentile(final_balances, 90)

        st.markdown(f"""
        - ✅ **Success Rate:** {success_rate:.1f}%  
        - 📊 **Median Final Balance (Age 90):** £{median_balance:,.0f}  
        - 🔻 **10th Percentile:** £{p10:,.0f}  
        - 🔺 **90th Percentile:** £{p90:,.0f}
        """)

        st.plotly_chart(plot_monte_carlo(final_balances),
                        use_container_width=True)

        # --- Growth & Drawdown ---
        years, growth_path = simulate_growth(
            contribution, current_age, retirement_age, mean_return, std_dev)
        drawdown_years, drawdown_path = simulate_drawdown(
            growth_path[-1], retirement_age, mean_return, std_dev, real_income)
        glide_years, equity_alloc, bond_alloc = generate_glide_path(
            current_age, retirement_age)

        st.subheader("📈 Savings Growth Until Retirement")
        st.plotly_chart(plot_growth(years, growth_path),
                        use_container_width=True)

        st.subheader("📊 Glide Path Allocation Over Time")
        st.plotly_chart(plot_glide_path(glide_years, equity_alloc,
                        bond_alloc), use_container_width=True)

        st.subheader("📉 Retirement Drawdown Projection")
        st.plotly_chart(plot_drawdown(
            drawdown_years, drawdown_path), use_container_width=True)

        # --- Planner’s Notes ---
        st.subheader("🧠 Planner’s Notes")
        notes = generate_planner_notes(
            success_rate, p10, median_balance, real_income)
        for note in notes:
            st.markdown(f"- {note}")

    except Exception as e:
        st.error(f"Error processing file: {e}")
else:
    st.warning("Please upload a CSV file or load Sarah Elwood’s case to begin.")

# --- Footer ---
st.markdown("---")
st.caption("Built by Mohamed • Planner-grade simulation powered by Streamlit")
