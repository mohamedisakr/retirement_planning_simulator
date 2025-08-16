import numpy as np


def get_simulation_params(risk):
    if risk == "Conservative":
        return 0.045, 0.08
    elif risk == "Moderate":
        return 0.06, 0.12
    else:  # Aggressive
        return 0.075, 0.16


def inflation_adjusted_income(desired_income, years_to_retirement, inflation_rate=0.025):
    return desired_income * ((1 + inflation_rate) ** years_to_retirement)


def simulate_monte_carlo(contribution, real_income, years_to_retirement, retirement_duration, mean_return, std_dev, n_simulations=500):
    final_balances = []
    for _ in range(n_simulations):
        balance = 0
        for _ in range(years_to_retirement):
            balance = (balance + contribution) * \
                (1 + np.random.normal(mean_return, std_dev))
        for _ in range(retirement_duration):
            balance = (balance - real_income) * \
                (1 + np.random.normal(mean_return, std_dev))
            if balance < 0:
                break
        final_balances.append(balance)
    return np.array(final_balances)


def simulate_growth(contribution, current_age, retirement_age, mean_return, std_dev):
    years = list(range(current_age, retirement_age + 1))
    balance = 0
    growth_path = []
    for _ in years:
        balance = (balance + contribution) * \
            (1 + np.random.normal(mean_return, std_dev))
        growth_path.append(balance)
    return years, growth_path


def simulate_drawdown(start_balance, retirement_age, mean_return, std_dev, real_income):
    drawdown_years = list(range(retirement_age, 91))
    balance = start_balance
    drawdown_path = []
    for _ in drawdown_years:
        balance = (balance - real_income) * \
            (1 + np.random.normal(mean_return, std_dev))
        drawdown_path.append(balance)
    return drawdown_years, drawdown_path


def generate_glide_path(current_age, retirement_age):
    years = list(range(current_age, retirement_age + 1))
    equity_alloc = np.linspace(0.6, 0.4, len(years))
    bond_alloc = 1 - equity_alloc
    return years, equity_alloc, bond_alloc
