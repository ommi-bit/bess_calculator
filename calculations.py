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
        annual_profit = daily_profit * 365
    elif mode == 'spread':
        if None in (power, duration, spread, cycles, rte) or capacity <= 0:
            return "€0.00", "€0.00", "N/A", px.bar(template='plotly_dark'), cost_str, yearly_deg_str
        # Applying RTE as a flat reduction to the spread margin since base price is unknown
        daily_profit = capacity * spread * cycles * rte_factor
        annual_profit = daily_profit * 365
    elif mode.startswith('actual_'):
        year = mode.split('_')[1]
        try:
            import json
            import os
            
            # Load the pre-fetched historical data
            path = os.path.join(os.path.dirname(__file__), f"data/sahkotin_{year}.json")
            with open(path, 'r') as f:
                data = json.load(f)
            df = pd.DataFrame(data['prices'])
            
            # Convert timestamp to local Helsinki time
            df['date'] = pd.to_datetime(df['date']).dt.tz_convert('Europe/Helsinki')
            df['local_date'] = df['date'].dt.date
            
            daily_profits = []
            
            target_cycles = float(cycles) if cycles else 1.0
            N = int(duration * target_cycles) if duration else int(4 * target_cycles)
            
            for date_val, group in df.groupby('local_date'):
                actual_N = min(N, len(group) // 2)
                if actual_N == 0:
                    continue  # Skip if not enough hours
                
                sorted_prices = group['value'].sort_values()
                
                # Prices are in c/kWh. Convert to EUR/MWh by multiplying by 10.
                charge_prices = sorted_prices.head(actual_N) * 10
                discharge_prices = sorted_prices.tail(actual_N) * 10
                
                revenue = power * discharge_prices.sum()
                cost = (power / rte_factor) * charge_prices.sum()
                
                daily_profit_eur = revenue - cost
                daily_profits.append(daily_profit_eur)
                
            if daily_profits:
                daily_profit = sum(daily_profits) / len(daily_profits)
                annual_profit = daily_profit * 365  # Annualized
            else:
                daily_profit = 0
                annual_profit = 0
        except Exception as e:
            print(f"Error loading actual data: {e}")
            daily_profit = 0
            annual_profit = 0
    else:
        daily_profit = 0
        annual_profit = 0
    degradation_cost = 0
    
    if deg_model == 'et' and cost > 0:
        if mode == 'spread' or mode.startswith('actual_'):
            cycles_per_day = float(cycles) if cycles else 1.0
        else:
            cycles_per_day = 1.0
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

import plotly.graph_objects as go

def generate_daily_profile_chart(mode, date_string, power, duration, cycles, rte):
    if not mode or not mode.startswith('actual_') or not date_string:
        return go.Figure()

    year = mode.split('_')[1]
    try:
        import json
        import os
        path = os.path.join(os.path.dirname(__file__), f"data/sahkotin_{year}.json")
        with open(path, 'r') as f:
            data = json.load(f)
        df = pd.DataFrame(data['prices'])
        
        df['date'] = pd.to_datetime(df['date']).dt.tz_convert('Europe/Helsinki')
        df['local_date'] = df['date'].dt.date.astype(str)
        
        # Filter for the specific date
        day_df = df[df['local_date'] == date_string].copy()
        
        if day_df.empty:
            return go.Figure()
            
        target_cycles = float(cycles) if cycles else 1.0
        N = int(duration * target_cycles) if duration else int(4 * target_cycles)
        actual_N = min(N, len(day_df) // 2)
        
        rte_factor = (float(rte) / 100.0) if rte else 0.85
        daily_profit_eur = 0.0
        spread_eur_mwh = 0.0
        
        # Determine charge/discharge hours
        day_df['action'] = 'Idle'
        day_df['bess_power'] = 0.0
        
        if actual_N > 0:
            prices = day_df['value'].sort_values()
            charge_idx = prices.head(actual_N).index
            discharge_idx = prices.tail(actual_N).index
            
            day_df.loc[charge_idx, 'action'] = 'Charge'
            day_df.loc[charge_idx, 'bess_power'] = -float(power)
            
            day_df.loc[discharge_idx, 'action'] = 'Discharge'
            day_df.loc[discharge_idx, 'bess_power'] = float(power)
            
            # Calcs for title
            charge_prices = prices.head(actual_N) * 10
            discharge_prices = prices.tail(actual_N) * 10
            revenue = float(power) * discharge_prices.sum()
            cost = (float(power) / rte_factor) * charge_prices.sum()
            daily_profit_eur = revenue - cost
            
            avg_discharge = discharge_prices.mean()
            avg_charge = charge_prices.mean()
            spread_eur_mwh = avg_discharge - avg_charge
            
        # Plotting
        fig = go.Figure()
        
        # Bar chart for BESS Power
        # Charge is green (accent), Discharge is red (red), Idle is transparent
        colors = {'Charge': COLORS['accent'], 'Discharge': COLORS['red'], 'Idle': 'rgba(0,0,0,0)'}
        day_df['color'] = day_df['action'].map(colors)
        
        fig.add_trace(go.Bar(
            x=day_df['date'],
            y=day_df['bess_power'],
            name='BESS Power (MW)',
            marker_color=day_df['color'],
            opacity=0.8,
            yaxis='y2'
        ))
        
        # Line chart for Spot Price
        fig.add_trace(go.Scatter(
            x=day_df['date'],
            y=day_df['value'],
            mode='lines+markers',
            name='Spot Price (c/kWh)',
            line=dict(color=COLORS['text_muted'], width=2),
            marker=dict(size=6, color=COLORS['text_muted'])
        ))
        
        title_text = f"Simulated Daily Profit: €{daily_profit_eur:,.2f}  |  Avg Active Price Spread: €{spread_eur_mwh:,.2f}/MWh" if actual_N > 0 else "Insufficient Data for Daily Cycle"
        
        fig.update_layout(
            title=dict(text=title_text, font=dict(color=COLORS['accent'], size=15), x=0.01),
            template='plotly_dark',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color=COLORS['text'],
            margin=dict(l=20, r=20, t=20, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            xaxis=dict(showgrid=False, title='Time (Helsinki)'),
            yaxis=dict(title='Spot Price (c/kWh)', showgrid=True, gridcolor=COLORS['border']),
            yaxis2=dict(title='BESS Power (MW)', overlaying='y', side='right', showgrid=False, zeroline=True, zerolinecolor=COLORS['border'])
        )
        
        return fig
    except Exception as e:
        print(f"Error generating daily chart: {e}")
        return go.Figure()
