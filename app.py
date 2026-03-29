import dash
from dash import dcc, html, Input, Output
import plotly.express as px
import pandas as pd

# Initialize the Dash app
app = dash.Dash(__name__)

# Dark mode financial terminal aesthetics
COLORS = {
    'background': '#0E1117',
    'panel': '#161A25',
    'border': '#2D3748',
    'text': '#E2E8F0',
    'text_muted': '#A0AEC0',
    'accent': '#00FFA3', # Crypto/Financial terminal green
    'red': '#FF4B4B'
}

# 2024 NREL ATB CAPEX Data (Moderate Scenario, $/kW)
EXCHANGE_RATE_USD_TO_EUR = 0.92  # Approximate USD to EUR translation

NREL_CAPEX = {
    2: 1200.70,
    4: 1938.20,
    6: 2675.71,
    8: 3413.22,
    10: 4150.72
}

app.layout = html.Div(style={
    'backgroundColor': COLORS['background'], 
    'color': COLORS['text'], 
    'fontFamily': 'system-ui, -apple-system, sans-serif', 
    'minHeight': '100vh',
    'padding': '30px'
}, children=[
    
    # Header
    html.Div(style={'borderBottom': f'1px solid {COLORS["border"]}', 'paddingBottom': '20px', 'marginBottom': '30px'}, children=[
        html.H1("BESS Arbitrage Dashboard", style={'margin': '0', 'fontWeight': '600', 'color': COLORS['text']}),
        html.P("Battery Energy Storage System Profitability Calculator", style={'margin': '5px 0 0 0', 'color': COLORS['text_muted']})
    ]),
    
    html.Div(style={'display': 'flex', 'gap': '30px', 'flexWrap': 'wrap'}, children=[
        
        # Sidebar - Input Parameters
        html.Div(style={
            'flex': '1', 
            'minWidth': '300px', 
            'maxWidth': '400px',
            'backgroundColor': COLORS['panel'], 
            'padding': '25px', 
            'borderRadius': '12px', 
            'border': f'1px solid {COLORS["border"]}',
            'boxShadow': '0 10px 15px -3px rgba(0, 0, 0, 0.5)'
        }, children=[
            html.H3("System Parameters", style={'marginTop': '0', 'marginBottom': '25px', 'color': COLORS['accent'], 'fontSize': '18px'}),
            
            html.Div(style={'marginBottom': '20px', 'display': 'flex', 'gap': '15px'}, children=[
                html.Div(style={'flex': 1}, children=[
                    html.Label("Power (MW)", style={'display': 'block', 'fontSize': '14px', 'marginBottom': '8px', 'color': COLORS['text_muted']}),
                    dcc.Input(id='input-power', type='number', value=1.0, step=0.1, min=0, style={
                        'width': '100%', 'padding': '8px 12px', 'minHeight': '42px', 'backgroundColor': '#0b0d12', 
                        'color': COLORS['text'], 'border': f'1px solid {COLORS["border"]}', 
                        'borderRadius': '6px', 'boxSizing': 'border-box', 'fontSize': '16px'
                    })
                ]),
                html.Div(style={'flex': 1}, children=[
                    html.Label("Duration (Hrs)", style={'display': 'block', 'fontSize': '14px', 'marginBottom': '8px', 'color': COLORS['text_muted']}),
                    dcc.Dropdown(
                        id='input-duration',
                        options=[{'label': f'{d} Hours', 'value': d} for d in [2, 4, 6, 8, 10]],
                        value=4,
                        clearable=False,
                        style={
                            'width': '100%', 'backgroundColor': '#0E1117', 
                            'color': '#000', 'borderRadius': '6px', 'fontSize': '16px'
                        }
                    )
                ])
            ]),

            html.Div(style={'marginBottom': '20px'}, children=[
                html.Label("Round-Trip Efficiency (%)", style={'display': 'block', 'fontSize': '14px', 'marginBottom': '8px', 'color': COLORS['text_muted']}),
                dcc.Input(id='input-rte', type='number', value=85.0, step=1.0, min=0, max=100, style={
                    'width': '100%', 'padding': '8px 12px', 'minHeight': '42px', 'backgroundColor': '#0b0d12', 
                    'color': COLORS['text'], 'border': f'1px solid {COLORS["border"]}', 
                    'borderRadius': '6px', 'boxSizing': 'border-box', 'fontSize': '16px'
                })
            ]),
            
            html.Div(style={'marginBottom': '20px'}, children=[
                html.Label("Total System Cost (€) - NREL Est.", style={'display': 'block', 'fontSize': '14px', 'marginBottom': '8px', 'color': COLORS['text_muted']}),
                html.Div(id='output-cost', style={
                    'width': '100%', 'padding': '8px 12px', 'minHeight': '42px', 'backgroundColor': '#0b0d12', 
                    'color': COLORS['accent'], 'border': f'1px solid {COLORS["border"]}', 
                    'borderRadius': '6px', 'boxSizing': 'border-box', 'fontSize': '16px',
                    'display': 'flex', 'alignItems': 'center', 'fontWeight': '600'
                })
            ]),

            html.Div(style={'marginBottom': '20px'}, children=[
                html.Label("Revenue Input Mode", style={'display': 'block', 'fontSize': '14px', 'marginBottom': '8px', 'color': COLORS['text_muted']}),
                dcc.RadioItems(
                    id='input-mode',
                    options=[
                        {'label': ' Peak & Off-Peak Prices', 'value': 'prices'},
                        {'label': ' Daily Spread', 'value': 'spread'}
                    ],
                    value='prices',
                    style={'color': COLORS['text'], 'display': 'flex', 'flexDirection': 'column', 'gap': '10px', 'fontSize': '14px'}
                )
            ]),
            
            html.Div(id='prices-container', style={'display': 'block'}, children=[
                html.Div(style={'marginBottom': '20px'}, children=[
                    html.Label("Off-Peak Electricity Rate (€/MWh)", style={'display': 'block', 'fontSize': '14px', 'marginBottom': '8px', 'color': COLORS['text_muted']}),
                    dcc.Input(id='input-offpeak', type='number', value=50, step=1, min=0, style={
                        'width': '100%', 'padding': '8px 12px', 'minHeight': '42px', 'backgroundColor': '#0b0d12', 
                        'color': COLORS['text'], 'border': f'1px solid {COLORS["border"]}', 
                        'borderRadius': '6px', 'boxSizing': 'border-box', 'fontSize': '16px'
                    })
                ]),
                
                html.Div(style={'marginBottom': '10px'}, children=[
                    html.Label("Peak Electricity Rate (€/MWh)", style={'display': 'block', 'fontSize': '14px', 'marginBottom': '8px', 'color': COLORS['text_muted']}),
                    dcc.Input(id='input-peak', type='number', value=200, step=1, min=0, style={
                        'width': '100%', 'padding': '8px 12px', 'minHeight': '42px', 'backgroundColor': '#0b0d12', 
                        'color': COLORS['text'], 'border': f'1px solid {COLORS["border"]}', 
                        'borderRadius': '6px', 'boxSizing': 'border-box', 'fontSize': '16px'
                    })
                ])
            ]),

            html.Div(id='spread-container', style={'display': 'none'}, children=[
                html.Div(style={'marginBottom': '20px'}, children=[
                    html.Label("Daily Price Spread (€/MWh)", style={'display': 'block', 'fontSize': '14px', 'marginBottom': '8px', 'color': COLORS['text_muted']}),
                    dcc.Input(id='input-spread', type='number', value=150, step=1, min=0, style={
                        'width': '100%', 'padding': '8px 12px', 'minHeight': '42px', 'backgroundColor': '#0b0d12', 
                        'color': COLORS['text'], 'border': f'1px solid {COLORS["border"]}', 
                        'borderRadius': '6px', 'boxSizing': 'border-box', 'fontSize': '16px'
                    })
                ]),

                html.Div(style={'marginBottom': '10px'}, children=[
                    html.Label("Cycles per Day", style={'display': 'block', 'fontSize': '14px', 'marginBottom': '8px', 'color': COLORS['text_muted']}),
                    dcc.Input(id='input-cycles', type='number', value=1.0, step=0.1, min=0, style={
                        'width': '100%', 'padding': '8px 12px', 'minHeight': '42px', 'backgroundColor': '#0b0d12', 
                        'color': COLORS['text'], 'border': f'1px solid {COLORS["border"]}', 
                        'borderRadius': '6px', 'boxSizing': 'border-box', 'fontSize': '16px'
                    })
                ])
            ])
        ]),
        
        # Main Content - Metrics and Chart
        html.Div(style={'flex': '3', 'minWidth': '500px', 'display': 'flex', 'flexDirection': 'column', 'gap': '30px'}, children=[
            
            # Key Performance Indicators (KPIs)
            html.Div(style={'display': 'flex', 'gap': '20px'}, children=[
                html.Div(style={
                    'flex': '1', 'backgroundColor': COLORS['panel'], 'padding': '20px', 
                    'borderRadius': '12px', 'border': f'1px solid {COLORS["border"]}'
                }, children=[
                    html.H4("Daily Profit", style={'margin': '0 0 10px 0', 'color': COLORS['text_muted'], 'fontWeight': '500', 'fontSize': '14px'}),
                    html.H2(id='output-daily', style={'margin': '0', 'color': COLORS['accent'], 'fontSize': '32px'})
                ]),
                html.Div(style={
                    'flex': '1', 'backgroundColor': COLORS['panel'], 'padding': '20px', 
                    'borderRadius': '12px', 'border': f'1px solid {COLORS["border"]}'
                }, children=[
                    html.H4("Annual Profit", style={'margin': '0 0 10px 0', 'color': COLORS['text_muted'], 'fontWeight': '500', 'fontSize': '14px'}),
                    html.H2(id='output-annual', style={'margin': '0', 'color': COLORS['accent'], 'fontSize': '32px'})
                ]),
                html.Div(style={
                    'flex': '1', 'backgroundColor': COLORS['panel'], 'padding': '20px', 
                    'borderRadius': '12px', 'border': f'1px solid {COLORS["border"]}'
                }, children=[
                    html.H4("Breakeven Point", style={'margin': '0 0 10px 0', 'color': COLORS['text_muted'], 'fontWeight': '500', 'fontSize': '14px'}),
                    html.H2(id='output-breakeven', style={'margin': '0', 'color': COLORS['text'], 'fontSize': '32px'})
                ]),
            ]),
            
            # Chart
            html.Div(style={
                'flex': '1', 'backgroundColor': COLORS['panel'], 'padding': '25px', 
                'borderRadius': '12px', 'border': f'1px solid {COLORS["border"]}'
            }, children=[
                html.H3("10-Year Cumulative Cash Flow", style={'margin': '0 0 20px 0', 'color': COLORS['text'], 'fontSize': '18px'}),
                dcc.Graph(id='profit-chart', config={'displayModeBar': False})
            ])
        ])
    ])
])

@app.callback(
    [Output('prices-container', 'style'),
     Output('spread-container', 'style')],
    [Input('input-mode', 'value')]
)
def toggle_input_mode(mode):
    if mode == 'prices':
        return {'display': 'block'}, {'display': 'none'}
    else:
        return {'display': 'none'}, {'display': 'block'}

@app.callback(
    [Output('output-daily', 'children'),
     Output('output-annual', 'children'),
     Output('output-breakeven', 'children'),
     Output('profit-chart', 'figure'),
     Output('output-cost', 'children')],
    [Input('input-mode', 'value'),
     Input('input-power', 'value'),
     Input('input-duration', 'value'),
     Input('input-rte', 'value'),
     Input('input-offpeak', 'value'),
     Input('input-peak', 'value'),
     Input('input-spread', 'value'),
     Input('input-cycles', 'value')]
)
def calculate_arbitrage(mode, power, duration, rte, offpeak, peak, spread, cycles):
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
    if mode == 'prices':
        if None in (power, duration, offpeak, peak, rte) or capacity <= 0:
            return "€0.00", "€0.00", "N/A", px.bar(template='plotly_dark'), cost_str
        # Cost to charge full capacity = capacity / RTE * offpeak. Revenue = capacity * peak.
        daily_profit = capacity * (peak - (offpeak / rte_factor))
    else:
        if None in (power, duration, spread, cycles, rte) or capacity <= 0:
            return "€0.00", "€0.00", "N/A", px.bar(template='plotly_dark'), cost_str
        # Applying RTE as a flat reduction to the spread margin since base price is unknown
        daily_profit = capacity * spread * cycles * rte_factor
        
    annual_profit = daily_profit * 365
    
    if annual_profit > 0 and cost > 0:
        breakeven_years = cost / annual_profit
        breakeven_text = f"{breakeven_years:.1f} Yrs"
    else:
        breakeven_years = float('inf')
        breakeven_text = "Never"
        
    # Generate data for the 10-year outlook Chart
    years = list(range(11)) # Year 0 to 10
    # Year 0 starts at -cost, subsequent years add the annual profit
    cumulative_profits = [-cost + (annual_profit * y) for y in years]
    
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
    annual_str = f"€{annual_profit:,.2f}"
    if daily_profit <= 0:
        daily_str = daily_str.replace("€-", "-€")
        annual_str = annual_str.replace("€-", "-€")

    return daily_str, annual_str, breakeven_text, fig, cost_str

if __name__ == '__main__':
    # Running on local server
    app.run(debug=True, port=8050)
