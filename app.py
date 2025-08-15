import streamlit as st
import pandas as pd
import requests
import io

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
# "https://raw.githubusercontent.com/yourusername/yourrepo/main/sarah_elwood_case.csv"
default_url = "data/sarah_elwood_case.csv"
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

        # --- Your Retirement Simulator Logic Goes Here ---
        st.info("🔧 This is where your retirement projection, inflation adjustment, and Monte Carlo simulation will run.")
        st.markdown(
            "You can use Plotly to visualize savings growth, glide path allocation, and success probability.")

        # Example placeholder
        st.write(
            "✅ Simulation complete. Sarah has a 78% chance of sustaining £40,000/year until age 90.")

    except Exception as e:
        st.error(f"Error processing file: {e}")
else:
    st.warning("Please upload a CSV file or load Sarah's case to begin.")

# --- Footer ---
st.markdown("---")
st.caption("Built by Mohamed • Planner-grade simulation powered by Streamlit")
