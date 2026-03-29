import plotly.express as px
import pandas as pd
from config import COLORS, NREL_CAPEX, EXCHANGE_RATE_USD_TO_EUR

def calculate_arbitrage_financials(mode, power, duration, rte, offpeak, peak, spread, cycles, deg_model, fet, eol):
    # Calculate System Cost using NREL CAPEX
    if power and duration and power > 0 and duration > 0:
        # Convert NREL $/kW to €/kW
        capex_eur = NREL_CAPEX.get(duration, 0) * EXCHANGE_RATE_USD_TO_EUR
        cost = power * 1000 * capex_eur
        cost_str = f"€{cost:,.0f}"
    else:
        cost = 0
        cost_str = "€0"

    capacity = power * duration if power and duration else 0
        
    rte_factor = (rte / 100.0) if rte else 0.85

    # Economics Logic
    yearly_deg_str = "N/A"
    if mode == 'prices':
        if None in (power, duration, offpeak, peak, rte) or capacity <= 0:
            return "€0.00", "€0.00", "N/A", px.bar(template='plotly_dark'), cost_str, yearly_deg_str
        # Cost to charge full capacity = capacity / RTE * offpeak. Revenue = capacity * peak.
        daily_profit = capacity * (peak - (offpeak / rte_factor))
    else:
        if None in (power, duration, spread, cycles, rte) or capacity <= 0:
            return "€0.00", "€0.00", "N/A", px.bar(template='plotly_dark'), cost_str, yearly_deg_str
        # Applying RTE as a flat reduction to the spread margin since base price is unknown
        daily_profit = capacity * spread * cycles * rte_factor
        
    annual_profit = daily_profit * 365
    degradation_cost = 0
    
    if deg_model == 'et' and cost > 0:
        cycles_per_day = cycles if mode == 'spread' else 1
        safe_fet = fet if fet else 2.71
        safe_eol = eol if eol else 80.0
        
        yearly_fade = cycles_per_day * 365 * (safe_fet * 1e-5)
        degradation_cost = (yearly_fade / (1.0 - (safe_eol / 100.0))) * cost
        yearly_deg_str = f"{yearly_fade * 100:.2f}%"

    net_annual_profit = annual_profit - degradation_cost
    
    if net_annual_profit > 0 and cost > 0:
        breakeven_years = cost / net_annual_profit
        breakeven_text = f"{breakeven_years:.1f} Yrs"
    else:
        breakeven_years = float('inf')
        breakeven_text = "Never"
        
    # Generate data for the 10-year outlook Chart
    years = list(range(11)) # Year 0 to 10
    # Year 0 starts at -cost, subsequent years add the net annual profit
    cumulative_profits = [-cost + (net_annual_profit * y) for y in years]
    
    df = pd.DataFrame({'Year': years, 'Cumulative Balance (€)': cumulative_profits})
    
    # Render Bar Chart
    fig = px.bar(df, x='Year', y='Cumulative Balance (€)', template='plotly_dark')
    
    # Theme configuration
    fig.update_layout(
         plot_bgcolor='rgba(0,0,0,0)',
         paper_bgcolor='rgba(0,0,0,0)',
         font_color=COLORS['text_muted'],
         margin=dict(l=20, r=20, t=10, b=20),
         xaxis=dict(showgrid=False, title="Year", tickmode='linear'),
         yaxis=dict(showgrid=True, gridcolor=COLORS['border'], title="Balance (€)")
    )
    
    # Conditional coloring: Red for negative balance, Accent Green for positive
    colors = [COLORS['red'] if val < 0 else COLORS['accent'] for val in cumulative_profits]
    fig.update_traces(marker_color=colors, width=0.6)
    
    # Horizontal line to indicate 0 (breakeven crossing)
    fig.add_hline(y=0, line_color=COLORS['text_muted'], line_dash='dash', line_width=1)

    # Format numbers for display
    daily_str = f"€{daily_profit:,.2f}"
    annual_str = f"€{net_annual_profit:,.2f}"
    if daily_profit <= 0:
        daily_str = daily_str.replace("€-", "-€")
    if net_annual_profit <= 0:
        annual_str = annual_str.replace("€-", "-€")

    return daily_str, annual_str, breakeven_text, fig, cost_str, yearly_deg_str
