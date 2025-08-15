# after plotly
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px

# --- Sidebar Inputs ---
st.sidebar.header("User Inputs")

age = st.sidebar.number_input(
    "Current Age", min_value=18, max_value=70, value=30)
retirement_age = st.sidebar.number_input(
    "Retirement Age", min_value=50, max_value=80, value=65)
current_savings = st.sidebar.number_input(
    "Current Savings ($)", min_value=0.0, value=50000.0)
annual_contribution = st.sidebar.number_input(
    "Annual Contribution ($)", min_value=0.0, value=10000.0)
expected_return = st.sidebar.slider(
    "Expected Annual Return (%)", 0.0, 12.0, 6.0) / 100
inflation_rate = st.sidebar.slider("Inflation Rate (%)", 0.0, 5.0, 2.5) / 100
num_simulations = st.sidebar.slider("Monte Carlo Simulations", 100, 5000, 1000)

# --- File Upload ---
st.sidebar.subheader("Upload Historical Returns (Optional)")
uploaded_file = st.sidebar.file_uploader(
    "CSV with 'returns' column", type=["csv"])
if uploaded_file:
    data = pd.read_csv(uploaded_file)
    historical_returns = data['returns'].dropna().values
else:
    historical_returns = np.random.normal(
        loc=expected_return, scale=0.15, size=1000)

# --- Glide Path Visualization ---


def glide_path(start_age, end_age):
    ages = np.arange(start_age, end_age + 1)
    equity = np.clip(1 - (ages - start_age) / (end_age - start_age), 0.2, 1.0)
    bond = 1 - equity
    return ages, equity * 100, bond * 100


ages, equity_alloc, bond_alloc = glide_path(age, retirement_age)
fig_glide = go.Figure()
fig_glide.add_trace(go.Scatter(x=ages, y=equity_alloc, mode='lines',
                    name='Equity Allocation', line=dict(color='blue')))
fig_glide.add_trace(go.Scatter(x=ages, y=bond_alloc, mode='lines',
                    name='Bond Allocation', line=dict(color='green')))
fig_glide.update_layout(title="Glide Path Asset Allocation",
                        xaxis_title="Age", yaxis_title="Allocation %", template="plotly_white")
st.plotly_chart(fig_glide, use_container_width=True)

# --- Retirement Projection ---
years = retirement_age - age
future_value_nominal = current_savings
for _ in range(years):
    future_value_nominal = (future_value_nominal +
                            annual_contribution) * (1 + expected_return)

future_value_real = future_value_nominal / ((1 + inflation_rate) ** years)

fig_projection = go.Figure(data=[
    go.Bar(name='Nominal', x=['Retirement Savings'], y=[
           future_value_nominal], marker_color='orange'),
    go.Bar(name='Inflation-Adjusted',
           x=['Retirement Savings'], y=[future_value_real], marker_color='teal')
])
fig_projection.update_layout(title="Retirement Savings Projection",
                             yaxis_title="Amount ($)", barmode='group', template="plotly_white")
st.plotly_chart(fig_projection, use_container_width=True)

# --- Monte Carlo Simulation ---


def monte_carlo_simulation(starting_balance, annual_contribution, returns, years, sims):
    results = []
    for _ in range(sims):
        balance = starting_balance
        sampled_returns = np.random.choice(returns, size=years, replace=True)
        for r in sampled_returns:
            balance = (balance + annual_contribution) * (1 + r)
        results.append(balance)
    return results


mc_results = monte_carlo_simulation(
    current_savings, annual_contribution, historical_returns, years, num_simulations)
fig_mc = px.histogram(mc_results, nbins=30, title="Monte Carlo Simulation: Final Retirement Balances",
                      labels={'value': 'Balance ($)'}, template="plotly_white")
fig_mc.update_layout(xaxis_title="Final Balance ($)", yaxis_title="Frequency")
st.plotly_chart(fig_mc, use_container_width=True)

# --- Summary Stats ---
st.subheader("Simulation Summary")
st.write(f"Median Final Balance: ${np.median(mc_results):,.0f}")
st.write(f"10th Percentile: ${np.percentile(mc_results, 10):,.0f}")
st.write(f"90th Percentile: ${np.percentile(mc_results, 90):,.0f}")


# before plotly
# # app.py
# import streamlit as st
# import numpy as np
# import matplotlib.pyplot as plt
# import plotly.graph_objects as go
# import plotly.express as px


# # -------------------------------
# # Sidebar Inputs
# # -------------------------------
# st.set_page_config(page_title="Retirement Planning Simulator", layout="wide")
# st.title("🏖️ Retirement Planning Simulator")

# st.sidebar.header("Client Inputs")
# age = st.sidebar.slider("Current Age", 25, 60, 35)
# retirement_age = st.sidebar.slider("Retirement Age", 50, 70, 60)
# current_savings = st.sidebar.number_input("Current Savings ($)", value=50000)
# annual_contribution = st.sidebar.number_input(
#     "Annual Contribution ($)", value=12000)
# expected_return = st.sidebar.slider(
#     "Expected Annual Return (%)", 3.0, 10.0, 6.0) / 100
# inflation_rate = st.sidebar.slider("Inflation Rate (%)", 1.0, 5.0, 2.5) / 100
# life_expectancy = st.sidebar.slider("Life Expectancy", 80, 100, 90)

# # -------------------------------
# # Client Summary
# # -------------------------------
# st.subheader("👤 Client Profile Summary")
# st.markdown(f"""
# - **Age**: {age}
# - **Retirement Age**: {retirement_age}
# - **Current Savings**: ${current_savings:,.0f}
# - **Annual Contribution**: ${annual_contribution:,.0f}
# - **Expected Return**: {expected_return*100:.1f}%
# - **Inflation Rate**: {inflation_rate*100:.1f}%
# - **Life Expectancy**: {life_expectancy}
# """)

# # -------------------------------
# # Glide Path Allocation
# # -------------------------------


# def glide_path(start_age, end_age):
#     ages = list(range(start_age, end_age + 1))
#     equity = [max(0.2, 1 - (a - 30) * 0.02) for a in ages]
#     bond = [1 - e for e in equity]
#     return ages, equity, bond


# st.subheader("📈 Glide Path Asset Allocation")
# ages, equity, bond = glide_path(age, retirement_age)
# fig, ax = plt.subplots()
# ax.plot(ages, equity, label="Equity Allocation", color="blue")
# ax.plot(ages, bond, label="Bond Allocation", color="green")
# ax.set_xlabel("Age")
# ax.set_ylabel("Allocation %")
# ax.legend()
# st.pyplot(fig)

# # -------------------------------
# # Inflation-Adjusted Projection
# # -------------------------------


# def inflation_adjusted_projection():
#     years = retirement_age - age
#     future_value = current_savings
#     for _ in range(years):
#         future_value *= (1 + expected_return)
#         future_value += annual_contribution
#     real_value = future_value / ((1 + inflation_rate) ** years)
#     return future_value, real_value


# st.subheader("💰 Retirement Savings Projection")
# nominal, real = inflation_adjusted_projection()
# st.markdown(f"""
# - **Nominal Retirement Savings**: ${nominal:,.0f}
# - **Inflation-Adjusted Savings**: ${real:,.0f}
# """)

# # -------------------------------
# # Monte Carlo Simulation
# # -------------------------------


# def monte_carlo_simulation(n_simulations=1000):
#     years = life_expectancy - retirement_age
#     results = []
#     for _ in range(n_simulations):
#         savings = real
#         for _ in range(years):
#             draw = np.random.normal(loc=0.04, scale=0.10)
#             savings *= (1 + draw)
#             savings -= 40000  # Annual withdrawal
#             if savings <= 0:
#                 results.append(0)
#                 break
#         else:
#             results.append(savings)
#     return results


# st.subheader("🎲 Monte Carlo Simulation")
# results = monte_carlo_simulation()
# success_rate = sum([1 for r in results if r > 0]) / len(results)
# st.markdown(f"**Success Rate**: {success_rate*100:.1f}%")

# fig2, ax2 = plt.subplots()
# ax2.hist(results, bins=30, color="skyblue", edgecolor="black")
# ax2.set_title("Final Retirement Balances")
# ax2.set_xlabel("Balance ($)")
# ax2.set_ylabel("Frequency")
# st.pyplot(fig2)

# # -------------------------------
# # Footer
# # -------------------------------
# st.caption("Built by Mohamed – Aspiring Paraplanner Portfolio")
