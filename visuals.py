import plotly.graph_objects as go


def plot_monte_carlo(final_balances):
    fig = go.Figure()
    fig.add_trace(go.Histogram(x=final_balances,
                  nbinsx=40, marker_color='teal'))
    fig.update_layout(title="Distribution of Final Retirement Balances (Age 90)",
                      xaxis_title="Final Balance (£)", yaxis_title="Frequency", bargap=0.05)
    return fig


def plot_growth(years, growth_path):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=years, y=growth_path, mode='lines+markers',
                             name='Projected Balance', line=dict(color='green')))
    fig.update_layout(title="Projected Savings Growth Until Retirement",
                      xaxis_title="Age", yaxis_title="Balance (£)")
    return fig


def plot_drawdown(drawdown_years, drawdown_path):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=drawdown_years, y=drawdown_path, mode='lines+markers',
                             name='Retirement Balance', line=dict(color='red')))
    fig.update_layout(title="Retirement Drawdown Projection",
                      xaxis_title="Age", yaxis_title="Balance (£)")
    return fig


def plot_glide_path(years, equity_alloc, bond_alloc):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=years, y=equity_alloc, mode='lines',
                             name='Equity Allocation', line=dict(color='blue')))
    fig.add_trace(go.Scatter(x=years, y=bond_alloc, mode='lines',
                             name='Bond Allocation', line=dict(color='orange')))
    fig.update_layout(title="Glide Path Allocation Over Time",
                      xaxis_title="Age", yaxis_title="Allocation %")
    return fig
