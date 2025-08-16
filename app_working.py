import streamlit as st
import pandas as pd
import numpy as np
import requests
import io
import plotly.graph_objects as go

# --- Page Config ---
st.set_page_config(
    page_title="Retirement Planning Simulator", layout="centered")
st.title("📈 Retirement Planning Simulator")

st.markdown("""
Upload a client case file or auto-load Sarah Elwood’s profile to simulate retirement outcomes.
""")

# --- Sidebar for CSV Upload ---
st.sidebar.header("📁 Upload Client Case")
uploaded_file = st.sidebar.file_uploader("Upload CSV", type=["csv"])

# --- Auto-load Sarah's Case from GitHub ---
default_url = "https://raw.githubusercontent.com/yourusername/yourrepo/main/sarah_elwood_case.csv"
if st.sidebar.button("🔄 Load Sarah Elwood Case"):
    try:
        response = requests.get(default_url)
        uploaded_file = io.StringIO(response.text)
        st.sidebar.success("Sarah's case loaded successfully.")
    except:
        st.sidebar.error("Failed to load Sarah's case. Check the URL.")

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

        # Optional overrides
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

        # --- Glide Path Risk Settings ---
        if risk == "Conservative":
            mean_return = 0.045
            std_dev = 0.08
        elif risk == "Moderate":
            mean_return = 0.06
            std_dev = 0.12
        else:  # Aggressive
            mean_return = 0.075
            std_dev = 0.16

        # --- Inflation Adjustment ---
        real_desired_income = desired_income * \
            ((1 + inflation_rate) ** years_to_retirement)

        # --- Monte Carlo Simulation ---
        final_balances = []
        for _ in range(n_simulations):
            balance = 0
            for _ in range(years_to_retirement):
                annual_return = np.random.normal(mean_return, std_dev)
                balance = (balance + contribution) * (1 + annual_return)
            for _ in range(retirement_duration):
                annual_return = np.random.normal(mean_return, std_dev)
                balance = (balance - real_desired_income) * (1 + annual_return)
                if balance < 0:
                    break
            final_balances.append(balance)

        final_balances = np.array(final_balances)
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

        # --- Monte Carlo Histogram ---
        fig_mc = go.Figure()
        fig_mc.add_trace(go.Histogram(x=final_balances,
                         nbinsx=40, marker_color='teal'))
        fig_mc.update_layout(title="Distribution of Final Retirement Balances (Age 90)",
                             xaxis_title="Final Balance (£)", yaxis_title="Frequency", bargap=0.05)
        st.plotly_chart(fig_mc, use_container_width=True)

        # --- Savings Growth Over Time ---
        st.subheader("📈 Savings Growth Until Retirement")
        years = list(range(current_age, retirement_age + 1))
        balance = 0
        growth_path = []
        for _ in years:
            annual_return = np.random.normal(mean_return, std_dev)
            balance = (balance + contribution) * (1 + annual_return)
            growth_path.append(balance)

        fig_growth = go.Figure()
        fig_growth.add_trace(go.Scatter(x=years, y=growth_path, mode='lines+markers',
                             name='Projected Balance', line=dict(color='green')))
        fig_growth.update_layout(title="Projected Savings Growth Until Retirement",
                                 xaxis_title="Age", yaxis_title="Balance (£)")
        st.plotly_chart(fig_growth, use_container_width=True)

        # --- Glide Path Allocation ---
        st.subheader("📊 Glide Path Allocation Over Time")
        glide_years = list(range(current_age, retirement_age + 1))
        equity_alloc = np.linspace(0.6, 0.4, len(glide_years))
        bond_alloc = 1 - equity_alloc

        fig_glide = go.Figure()
        fig_glide.add_trace(go.Scatter(x=glide_years, y=equity_alloc,
                            mode='lines', name='Equity Allocation', line=dict(color='blue')))
        fig_glide.add_trace(go.Scatter(x=glide_years, y=bond_alloc,
                            mode='lines', name='Bond Allocation', line=dict(color='orange')))
        fig_glide.update_layout(title="Glide Path Allocation Over Time",
                                xaxis_title="Age", yaxis_title="Allocation %")
        st.plotly_chart(fig_glide, use_container_width=True)

        # --- Retirement Drawdown Simulation ---
        st.subheader("📉 Retirement Drawdown Projection")
        drawdown_years = list(range(retirement_age, 91))
        balance = growth_path[-1]
        drawdown_path = []
        for _ in drawdown_years:
            annual_return = np.random.normal(mean_return, std_dev)
            balance = (balance - real_desired_income) * (1 + annual_return)
            drawdown_path.append(balance)

        fig_drawdown = go.Figure()
        fig_drawdown.add_trace(go.Scatter(x=drawdown_years, y=drawdown_path,
                               mode='lines+markers', name='Retirement Balance', line=dict(color='red')))
        fig_drawdown.update_layout(
            title="Retirement Drawdown Projection", xaxis_title="Age", yaxis_title="Balance (£)")
        st.plotly_chart(fig_drawdown, use_container_width=True)

        # --- Planner’s Notes ---
        st.subheader("🧠 Planner’s Notes")

        notes = []

        if success_rate >= 85:
            notes.append(
                "Sarah’s retirement plan appears robust, with a high probability of sustaining her desired income until age 90.")
        elif success_rate >= 70:
            notes.append(
                "Sarah’s plan is moderately strong, but she may want to consider increasing contributions or delaying retirement by 2–3 years to improve confidence.")
        else:
            notes.append(
                "Sarah’s retirement outlook is at risk. A lower success rate suggests she should reassess her retirement age, contribution level, or spending expectations.")

        if p10 < 50000:
            notes.append(
                "The 10th percentile outcome is quite low, indicating vulnerability to poor market conditions or unexpected expenses.")
        if median_balance < real_desired_income * 2:
            notes.append(
                "The median final balance may not provide much cushion beyond basic retirement needs.")

        notes.append(
            "Consider modeling additional goals such as university savings or mortgage payoff to create a more holistic plan.")

        for note in notes:
            st.markdown(f"- {note}")

    except Exception as e:
        st.error(f"Error processing file: {e}")
else:
    st.warning(
        "Please upload a CSV file or load Sarah Elwood’s case to begin the simulation.")

# before merge
# import streamlit as st
# import pandas as pd
# import numpy as np
# import plotly.graph_objects as go

# # --- Page Config ---
# st.set_page_config(page_title="Retirement Planning Simulator", layout="wide")

# # --- Title ---
# st.title("🏖️ Retirement Planning Simulator")
# st.markdown("Simulate retirement outcomes using glide path allocation, inflation-adjusted income, and Monte Carlo analysis.")

# # --- Sidebar Inputs ---
# st.sidebar.header("Client Profile")

# retirement_age = st.sidebar.slider("Retirement Age", 55, 70, 65)
# current_age = st.sidebar.slider("Current Age", 25, retirement_age - 1, 40)
# annual_contribution = st.sidebar.number_input(
#     "Annual Contribution ($)", 0, 100_000, 15_000, step=500)
# desired_income = st.sidebar.number_input(
#     "Desired Annual Retirement Income ($)", 10_000, 200_000, 50_000, step=1000)
# starting_balance = st.sidebar.number_input(
#     "Current Portfolio Balance ($)", 0, 5_000_000, 100_000, step=10_000)
# inflation_rate = st.sidebar.slider(
#     "Inflation Rate (%)", 0.0, 5.0, 2.5, step=0.1)
# n_simulations = st.sidebar.slider(
#     "Number of Simulations", 100, 5000, 1000, step=100)

# # --- Load CSV or Use Defaults ---
# st.sidebar.header("Load Case Study")
# uploaded_file = st.sidebar.file_uploader("Upload CSV", type=["csv"])
# if st.sidebar.button("Load Sarah's Case"):
#     uploaded_file = "sarah_case.csv"  # Replace with actual path if needed

# # --- Main Logic ---
# if uploaded_file:
#     try:
#         df = pd.read_csv(uploaded_file)
#         st.success("✅ Case study loaded successfully.")

#         # --- Glide Path Allocation ---
#         def get_glide_path(years):
#             equity_allocation = np.linspace(0.8, 0.4, years)
#             bond_allocation = 1 - equity_allocation
#             return equity_allocation, bond_allocation

#         # --- Monte Carlo Simulation ---
#         def run_simulation():
#             years_to_retirement = retirement_age - current_age
#             years_in_retirement = 90 - retirement_age
#             total_years = years_to_retirement + years_in_retirement

#             equity_returns = np.random.normal(
#                 0.07, 0.15, (n_simulations, total_years))
#             bond_returns = np.random.normal(
#                 0.03, 0.05, (n_simulations, total_years))
#             equity_alloc, bond_alloc = get_glide_path(total_years)

#             balances = np.full(
#                 (n_simulations, total_years + 1), starting_balance)

#             for year in range(total_years):
#                 is_retired = year >= years_to_retirement
#                 for sim in range(n_simulations):
#                     growth = (
#                         equity_returns[sim, year] * equity_alloc[year] +
#                         bond_returns[sim, year] * bond_alloc[year]
#                     )
#                     balances[sim, year + 1] = balances[sim, year] * \
#                         (1 + growth)

#                     if not is_retired:
#                         balances[sim, year + 1] += annual_contribution
#                     else:
#                         real_income = desired_income * \
#                             ((1 + inflation_rate / 100) ** year)
#                         balances[sim, year + 1] -= real_income

#             final_balances = balances[:, -1]
#             success_rate = np.mean(final_balances > 0) * 100
#             return balances, final_balances, success_rate

#         # --- Run Simulation ---
#         balances, final_balances, success_rate = run_simulation()

#         # --- Plot Results ---
#         st.subheader("📊 Simulation Results")

#         median = np.median(final_balances)
#         p10 = np.percentile(final_balances, 10)
#         p90 = np.percentile(final_balances, 90)

#         fig = go.Figure()
#         fig.add_trace(
#             go.Box(y=final_balances, name="Final Balances", boxmean=True))
#         fig.update_layout(
#             title="Distribution of Final Retirement Balances", yaxis_title="Balance ($)")
#         st.plotly_chart(fig, use_container_width=True)

#         st.metric(label="Success Rate", value=f"{success_rate:.1f}%")
#         st.metric(label="Median Final Balance", value=f"${median:,.0f}")
#         st.metric(label="10th Percentile", value=f"${p10:,.0f}")
#         st.metric(label="90th Percentile", value=f"${p90:,.0f}")

#         # --- Planner's Notes ---
#         st.subheader("🧠 Planner's Notes")

#         notes = []

#         if success_rate >= 85:
#             notes.append(
#                 "Sarah's retirement plan appears robust, with a high probability of sustaining her desired income until age 90.")
#         elif success_rate >= 70:
#             notes.append(
#                 "Sarah's plan is moderately strong, but she may want to consider increasing contributions or delaying retirement by 2–3 years to improve confidence.")
#         else:
#             notes.append(
#                 "Sarah's retirement outlook is at risk. A lower success rate suggests she should reassess her retirement age, contribution level, or spending expectations.")

#         if p10 < 50000:
#             notes.append(
#                 "The 10th percentile outcome is quite low, indicating vulnerability to poor market conditions or unexpected expenses.")
#         if median < desired_income * 2:
#             notes.append(
#                 "The median final balance may not provide much cushion beyond basic retirement needs.")

#         notes.append(
#             "Consider modeling additional goals such as university savings or mortgage payoff to create a more holistic plan.")

#         for note in notes:
#             st.markdown(f"- {note}")

#     except Exception as e:
#         st.error(f"Error processing file: {e}")
# else:
#     st.warning("Please upload a CSV file or load Sarah's case to begin.")

# # --- Footer ---
# st.markdown("---")
# st.caption("Built by Mohamed • Planner-grade simulation powered by Streamlit")

# ==================================================

# before Planner's Notes
# Enhanced Visualizations
# import streamlit as st
# import pandas as pd
# import numpy as np
# import requests
# import io
# import plotly.graph_objects as go

# st.set_page_config(
#     page_title="Retirement Planning Simulator", layout="centered")
# st.title("📈 Retirement Planning Simulator")

# st.markdown("""
# Upload a client case file or auto-load Sarah Elwood's profile to simulate retirement outcomes.
# """)

# # --- Sidebar for CSV Upload ---
# st.sidebar.header("📁 Upload Client Case")
# uploaded_file = st.sidebar.file_uploader("Upload CSV", type=["csv"])

# # --- Auto-load Sarah's Case from GitHub ---
# default_url = "data/sarah_elwood_case.csv"
# if st.sidebar.button("🔄 Load Sarah Elwood Case"):
#     try:
#         response = requests.get(default_url)
#         uploaded_file = io.StringIO(response.text)
#         st.sidebar.success("Sarah's case loaded successfully.")
#     except:
#         st.sidebar.error("Failed to load Sarah's case. Check the URL.")

# # --- Parse CSV ---
# if uploaded_file:
#     try:
#         df = pd.read_csv(uploaded_file)
#         client = df.iloc[0]

#         # Extract values
#         name = client["Name"]
#         age = int(client["Age"])
#         income = float(client["Annual_Income"])
#         contribution = float(client["Annual_Contribution"])
#         retirement_age = int(client["Retirement_Age"])
#         desired_income = float(client["Desired_Retirement_Income"])
#         risk = client["Risk_Tolerance"]

#         st.subheader(f"👤 Client Profile: {name}")
#         st.markdown(f"""
#         - **Age:** {age}
#         - **Annual Income:** £{income:,.0f}
#         - **Annual Contribution:** £{contribution:,.0f}
#         - **Retirement Goal:** Age {retirement_age}
#         - **Desired Retirement Income:** £{desired_income:,.0f}
#         - **Risk Tolerance:** {risk}
#         """)

#         st.divider()
#         st.subheader("🔧 Adjust Inputs (Optional)")

#         # Optional overrides
#         age = st.number_input("Age", value=age)
#         income = st.number_input("Annual Income (£)", value=income)
#         contribution = st.number_input(
#             "Annual Contribution (£)", value=contribution)
#         retirement_age = st.number_input(
#             "Retirement Age Goal", value=retirement_age)
#         desired_income = st.number_input(
#             "Desired Retirement Income (£)", value=desired_income)
#         risk = st.selectbox("Risk Tolerance", options=["Conservative", "Moderate", "Aggressive"], index=[
#                             "Conservative", "Moderate", "Aggressive"].index(risk))

#         st.divider()
#         st.subheader("📊 Simulation Results")

#         # --- Simulation Parameters ---
#         current_age = age
#         years_to_retirement = retirement_age - current_age
#         retirement_duration = 90 - retirement_age
#         inflation_rate = 0.025
#         n_simulations = 500

#         # --- Glide Path Risk Settings ---
#         if risk == "Conservative":
#             mean_return = 0.045
#             std_dev = 0.08
#         elif risk == "Moderate":
#             mean_return = 0.06
#             std_dev = 0.12
#         else:  # Aggressive
#             mean_return = 0.075
#             std_dev = 0.16

#         # --- Inflation Adjustment ---
#         real_desired_income = desired_income * \
#             ((1 + inflation_rate) ** years_to_retirement)

#         # --- Monte Carlo Simulation ---
#         final_balances = []
#         for _ in range(n_simulations):
#             balance = 0
#             for _ in range(years_to_retirement):
#                 annual_return = np.random.normal(mean_return, std_dev)
#                 balance = (balance + contribution) * (1 + annual_return)
#             for _ in range(retirement_duration):
#                 annual_return = np.random.normal(mean_return, std_dev)
#                 balance = (balance - real_desired_income) * (1 + annual_return)
#                 if balance < 0:
#                     break
#             final_balances.append(balance)

#         final_balances = np.array(final_balances)
#         success_rate = np.mean(final_balances > 0) * 100
#         median_balance = np.median(final_balances)
#         p10 = np.percentile(final_balances, 10)
#         p90 = np.percentile(final_balances, 90)

#         st.markdown(f"""
#         - ✅ **Success Rate:** {success_rate:.1f}%
#         - 📊 **Median Final Balance (Age 90):** £{median_balance:,.0f}
#         - 🔻 **10th Percentile:** £{p10:,.0f}
#         - 🔺 **90th Percentile:** £{p90:,.0f}
#         """)

#         # --- Monte Carlo Histogram ---
#         fig_mc = go.Figure()
#         fig_mc.add_trace(go.Histogram(x=final_balances,
#                          nbinsx=40, marker_color='teal'))
#         fig_mc.update_layout(title="Distribution of Final Retirement Balances (Age 90)",
#                              xaxis_title="Final Balance (£)", yaxis_title="Frequency", bargap=0.05)
#         st.plotly_chart(fig_mc, use_container_width=True)

#         # --- Savings Growth Over Time ---
#         st.subheader("📈 Savings Growth Until Retirement")
#         years = list(range(current_age, retirement_age + 1))
#         balance = 0
#         growth_path = []
#         for _ in years:
#             annual_return = np.random.normal(mean_return, std_dev)
#             balance = (balance + contribution) * (1 + annual_return)
#             growth_path.append(balance)

#         fig_growth = go.Figure()
#         fig_growth.add_trace(go.Scatter(x=years, y=growth_path, mode='lines+markers',
#                              name='Projected Balance', line=dict(color='green')))
#         fig_growth.update_layout(title="Projected Savings Growth Until Retirement",
#                                  xaxis_title="Age", yaxis_title="Balance (£)")
#         st.plotly_chart(fig_growth, use_container_width=True)

#         # --- Glide Path Allocation ---
#         st.subheader("📊 Glide Path Allocation Over Time")
#         glide_years = list(range(current_age, retirement_age + 1))
#         equity_alloc = np.linspace(0.6, 0.4, len(glide_years))
#         bond_alloc = 1 - equity_alloc

#         fig_glide = go.Figure()
#         fig_glide.add_trace(go.Scatter(x=glide_years, y=equity_alloc,
#                             mode='lines', name='Equity Allocation', line=dict(color='blue')))
#         fig_glide.add_trace(go.Scatter(x=glide_years, y=bond_alloc,
#                             mode='lines', name='Bond Allocation', line=dict(color='orange')))
#         fig_glide.update_layout(title="Glide Path Allocation Over Time",
#                                 xaxis_title="Age", yaxis_title="Allocation %")
#         st.plotly_chart(fig_glide, use_container_width=True)

#         # --- Retirement Drawdown Simulation ---
#         st.subheader("📉 Retirement Drawdown Projection")
#         drawdown_years = list(range(retirement_age, 91))
#         balance = growth_path[-1]
#         drawdown_path = []
#         for _ in drawdown_years:
#             annual_return = np.random.normal(mean_return, std_dev)
#             balance = (balance - real_desired_income) * (1 + annual_return)
#             drawdown_path.append(balance)

#         fig_drawdown = go.Figure()
#         fig_drawdown.add_trace(go.Scatter(x=drawdown_years, y=drawdown_path,
#                                mode='lines+markers', name='Retirement Balance', line=dict(color='red')))
#         fig_drawdown.update_layout(
#             title="Retirement Drawdown Projection", xaxis_title="Age", yaxis_title="Balance (£)")
#         st.plotly_chart(fig_drawdown, use_container_width=True)

#     except Exception as e:
#         st.error(f"Error processing file: {e}")
# else:
#     st.warning("Please upload a CSV file or load Sarah's case to begin.")

# # --- Footer ---
# st.markdown("---")
# st.caption("Built by Mohamed • Planner-grade simulation powered by Streamlit")

# ========================================================================

# Full Retirement Simulator
# import streamlit as st
# import pandas as pd
# import numpy as np
# import requests
# import io
# import plotly.graph_objects as go

# st.set_page_config(
#     page_title="Retirement Planning Simulator", layout="centered")
# st.title("📈 Retirement Planning Simulator")

# st.markdown("""
# Upload a client case file or auto-load Sarah Elwood's profile to simulate retirement outcomes.
# """)

# # --- Sidebar for CSV Upload ---
# st.sidebar.header("📁 Upload Client Case")
# uploaded_file = st.sidebar.file_uploader("Upload CSV", type=["csv"])

# # --- Auto-load Sarah's Case from GitHub ---
# default_url = "https://raw.githubusercontent.com/yourusername/yourrepo/main/sarah_elwood_case.csv"
# if st.sidebar.button("🔄 Load Sarah Elwood Case"):
#     try:
#         response = requests.get(default_url)
#         uploaded_file = io.StringIO(response.text)
#         st.sidebar.success("Sarah's case loaded successfully.")
#     except:
#         st.sidebar.error("Failed to load Sarah's case. Check the URL.")

# # --- Parse CSV ---
# if uploaded_file:
#     try:
#         df = pd.read_csv(uploaded_file)
#         client = df.iloc[0]

#         # Extract values
#         name = client["Name"]
#         age = int(client["Age"])
#         income = float(client["Annual_Income"])
#         contribution = float(client["Annual_Contribution"])
#         retirement_age = int(client["Retirement_Age"])
#         desired_income = float(client["Desired_Retirement_Income"])
#         risk = client["Risk_Tolerance"]

#         st.subheader(f"👤 Client Profile: {name}")
#         st.markdown(f"""
#         - **Age:** {age}
#         - **Annual Income:** £{income:,.0f}
#         - **Annual Contribution:** £{contribution:,.0f}
#         - **Retirement Goal:** Age {retirement_age}
#         - **Desired Retirement Income:** £{desired_income:,.0f}
#         - **Risk Tolerance:** {risk}
#         """)

#         st.divider()
#         st.subheader("🔧 Adjust Inputs (Optional)")

#         # Optional overrides
#         age = st.number_input("Age", value=age)
#         income = st.number_input("Annual Income (£)", value=income)
#         contribution = st.number_input(
#             "Annual Contribution (£)", value=contribution)
#         retirement_age = st.number_input(
#             "Retirement Age Goal", value=retirement_age)
#         desired_income = st.number_input(
#             "Desired Retirement Income (£)", value=desired_income)
#         risk = st.selectbox("Risk Tolerance", options=["Conservative", "Moderate", "Aggressive"], index=[
#                             "Conservative", "Moderate", "Aggressive"].index(risk))

#         st.divider()
#         st.subheader("📊 Simulation Results")

#         # --- Simulation Parameters ---
#         current_age = age
#         years_to_retirement = retirement_age - current_age
#         retirement_duration = 90 - retirement_age
#         inflation_rate = 0.025
#         n_simulations = 500

#         # --- Glide Path Allocation ---
#         if risk == "Conservative":
#             mean_return = 0.045
#             std_dev = 0.08
#         elif risk == "Moderate":
#             mean_return = 0.06
#             std_dev = 0.12
#         else:  # Aggressive
#             mean_return = 0.075
#             std_dev = 0.16

#         # --- Inflation Adjustment ---
#         real_desired_income = desired_income * \
#             ((1 + inflation_rate) ** years_to_retirement)

#         # --- Monte Carlo Simulation ---
#         final_balances = []
#         for _ in range(n_simulations):
#             balance = 0
#             # Accumulation phase
#             for _ in range(years_to_retirement):
#                 annual_return = np.random.normal(mean_return, std_dev)
#                 balance = (balance + contribution) * (1 + annual_return)
#             # Withdrawal phase
#             success = True
#             for _ in range(retirement_duration):
#                 annual_return = np.random.normal(mean_return, std_dev)
#                 balance = (balance - real_desired_income) * (1 + annual_return)
#                 if balance < 0:
#                     success = False
#                     break
#             final_balances.append(balance)

#         final_balances = np.array(final_balances)
#         success_rate = np.mean(final_balances > 0) * 100
#         median_balance = np.median(final_balances)
#         p10 = np.percentile(final_balances, 10)
#         p90 = np.percentile(final_balances, 90)

#         # --- Display Results ---
#         st.markdown(f"""
#         - ✅ **Success Rate:** {success_rate:.1f}%
#         - 📊 **Median Final Balance (Age 90):** £{median_balance:,.0f}
#         - 🔻 **10th Percentile:** £{p10:,.0f}
#         - 🔺 **90th Percentile:** £{p90:,.0f}
#         """)

#         # --- Plotly Visual ---
#         fig = go.Figure()
#         fig.add_trace(go.Histogram(x=final_balances,
#                       nbinsx=40, marker_color='teal'))
#         fig.update_layout(
#             title="Distribution of Final Retirement Balances (Age 90)",
#             xaxis_title="Final Balance (£)",
#             yaxis_title="Frequency",
#             bargap=0.05
#         )
#         st.plotly_chart(fig, use_container_width=True)

#     except Exception as e:
#         st.error(f"Error processing file: {e}")
# else:
#     st.warning("Please upload a CSV file or load Sarah's case to begin.")

# # --- Footer ---
# st.markdown("---")
# st.caption("Built by Mohamed • Planner-grade simulation powered by Streamlit")
# ---------------------------------------------
# # Retirement Planning Simulator with Preloaded CSV
# import streamlit as st
# import pandas as pd
# import requests
# import io

# st.set_page_config(
#     page_title="Retirement Planning Simulator", layout="centered")
# st.title("📈 Retirement Planning Simulator")

# st.markdown("""
# Upload a client case file or auto-load Sarah Elwood's profile to simulate retirement outcomes.
# """)

# # --- Sidebar for CSV Upload ---
# st.sidebar.header("📁 Upload Client Case")
# uploaded_file = st.sidebar.file_uploader("Upload CSV", type=["csv"])

# # --- Auto-load Sarah's Case from GitHub ---
# # "https://raw.githubusercontent.com/yourusername/yourrepo/main/sarah_elwood_case.csv"
# default_url = "data/sarah_elwood_case.csv"
# if st.sidebar.button("🔄 Load Sarah Elwood Case"):
#     try:
#         response = requests.get(default_url)
#         uploaded_file = io.StringIO(response.text)
#         st.sidebar.success("Sarah's case loaded successfully.")
#     except:
#         st.sidebar.error("Failed to load Sarah's case. Check the URL.")

# # --- Parse CSV ---
# if uploaded_file:
#     try:
#         df = pd.read_csv(uploaded_file)
#         client = df.iloc[0]

#         # Extract values
#         name = client["Name"]
#         age = int(client["Age"])
#         income = float(client["Annual_Income"])
#         contribution = float(client["Annual_Contribution"])
#         retirement_age = int(client["Retirement_Age"])
#         desired_income = float(client["Desired_Retirement_Income"])
#         risk = client["Risk_Tolerance"]

#         st.subheader(f"👤 Client Profile: {name}")
#         st.markdown(f"""
#         - **Age:** {age}
#         - **Annual Income:** £{income:,.0f}
#         - **Annual Contribution:** £{contribution:,.0f}
#         - **Retirement Goal:** Age {retirement_age}
#         - **Desired Retirement Income:** £{desired_income:,.0f}
#         - **Risk Tolerance:** {risk}
#         """)

#         st.divider()
#         st.subheader("🔧 Adjust Inputs (Optional)")

#         # Optional overrides
#         age = st.number_input("Age", value=age)
#         income = st.number_input("Annual Income (£)", value=income)
#         contribution = st.number_input(
#             "Annual Contribution (£)", value=contribution)
#         retirement_age = st.number_input(
#             "Retirement Age Goal", value=retirement_age)
#         desired_income = st.number_input(
#             "Desired Retirement Income (£)", value=desired_income)
#         risk = st.selectbox("Risk Tolerance", options=["Conservative", "Moderate", "Aggressive"], index=[
#                             "Conservative", "Moderate", "Aggressive"].index(risk))

#         st.divider()
#         st.subheader("📊 Simulation Results")

#         # --- Your Retirement Simulator Logic Goes Here ---
#         st.info("🔧 This is where your retirement projection, inflation adjustment, and Monte Carlo simulation will run.")
#         st.markdown(
#             "You can use Plotly to visualize savings growth, glide path allocation, and success probability.")

#         # Example placeholder
#         st.write(
#             "✅ Simulation complete. Sarah has a 78% chance of sustaining £40,000/year until age 90.")

#     except Exception as e:
#         st.error(f"Error processing file: {e}")
# else:
#     st.warning("Please upload a CSV file or load Sarah's case to begin.")

# # --- Footer ---
# st.markdown("---")
# st.caption("Built by Mohamed • Planner-grade simulation powered by Streamlit")
