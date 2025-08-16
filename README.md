# 📈 Retirement Planning Simulator

A planner-grade, interactive retirement simulation app built with **Streamlit**, designed to showcase financial modeling, Monte Carlo simulation, and user-friendly visualization. Ideal for financial planning professionals and educational use.

Designed and deployed a planner-grade Retirement Planning Simulator using Streamlit and Plotly, featuring CSV/manual input, glide path allocation, inflation-adjusted projections, and Monte Carlo simulation; integrated realistic client profiles and dynamic Planner’s Notes to showcase analytical depth and user-centric design.
---

## 🚀 Features

- **📁 CSV Upload or Preloaded Case**: Simulate outcomes for real or sample clients
- **📊 Monte Carlo Simulation**: 500-run stochastic modeling with success rate and percentile analysis
- **📈 Growth & Drawdown Charts**: Visualize savings accumulation and retirement drawdown
- **📉 Glide Path Allocation**: Dynamic equity/bond allocation over time
- **🧠 Planner’s Notes**: Auto-generated insights based on simulation results
- **🔧 Adjustable Inputs**: Modify client parameters directly in-app

---

## 🧩 Modular Architecture

This project is structured for clarity, scalability, and professional polish:

| Module         | Purpose                                                                 |
|----------------|-------------------------------------------------------------------------|
| `app.py`       | Main Streamlit app tying all modules together                           |
| `simulator.py` | Core financial logic: Monte Carlo, growth, drawdown, glide path         |
| `visuals.py`   | Plotly-powered charts for all simulation outputs                        |
| `notes.py`     | Generates dynamic Planner’s Notes based on simulation outcomes          |

Each module is independently testable and designed for easy extension (e.g., adding new client cases or simulation types).

---

## 🛠️ Tech Stack
* Python 3.13.7
* Streamlit
* Plotly
* NumPy / Pandas

## 📂 Sample Client Case

The app includes a preloaded case for **Sarah Elwood**, a 45-year-old moderate-risk investor targeting retirement at age 65.

```csv
Name,Age,Annual_Income,Annual_Contribution,Retirement_Age,Desired_Retirement_Income,Risk_Tolerance
Sarah Elwood,45,85000,12000,65,40000,Moderate
```

## 📂 How to Run Locally
```
git clone https://github.com/yourusername/retirement-simulator.git
cd retirement-simulator
pip install -r requirements.txt
streamlit run app.py
```

![Retirement Planning Simulator Banner](./banner/RETIREMENT_PLANNING_SIMULATOR.png)