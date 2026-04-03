from dash import dcc, html
from config import COLORS

def get_layout():
    return html.Div(style={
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
                            {'label': ' Daily Spread', 'value': 'spread'},
                            {'label': ' 2024 Actual Spot Prices', 'value': 'actual_2024'},
                            {'label': ' 2025 Actual Spot Prices (YTD)', 'value': 'actual_2025'}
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
                    ])
                ]),
                
                html.Div(id='cycles-container', style={'display': 'none'}, children=[
                    html.Div(style={'marginBottom': '10px'}, children=[
                        html.Label("Cycles per Day", style={'display': 'block', 'fontSize': '14px', 'marginBottom': '8px', 'color': COLORS['text_muted']}),
                        dcc.Input(id='input-cycles', type='number', value=1.0, step=0.1, min=0, style={
                            'width': '100%', 'padding': '8px 12px', 'minHeight': '42px', 'backgroundColor': '#0b0d12', 
                            'color': COLORS['text'], 'border': f'1px solid {COLORS["border"]}', 
                            'borderRadius': '6px', 'boxSizing': 'border-box', 'fontSize': '16px'
                        })
                    ])
                ]),

                html.Div(style={'marginBottom': '20px', 'paddingTop': '20px', 'borderTop': f'1px solid {COLORS["border"]}'}, children=[
                    html.Label("Degradation Model", style={'display': 'block', 'fontSize': '14px', 'marginBottom': '8px', 'color': COLORS['text_muted']}),
                    dcc.Dropdown(
                        id='input-deg-model',
                        options=[
                            {'label': 'None', 'value': 'none'},
                            {'label': 'Energy-Throughput', 'value': 'et'}
                        ],
                        value='none',
                        clearable=False,
                        style={
                            'width': '100%', 'backgroundColor': '#0E1117', 
                            'color': '#000', 'borderRadius': '6px', 'fontSize': '16px'
                        }
                    )
                ]),
                
                html.Div(id='deg-params-container', style={'display': 'none'}, children=[
                    html.Div(style={'marginBottom': '10px', 'display': 'flex', 'gap': '15px'}, children=[
                        html.Div(style={'flex': 1}, children=[
                            html.Label("Fade Factor (1e-5)", style={'display': 'block', 'fontSize': '14px', 'marginBottom': '8px', 'color': COLORS['text_muted']}),
                            dcc.Input(id='input-fet', type='number', value=2.71, step=0.01, min=0, style={
                                'width': '100%', 'padding': '8px 12px', 'minHeight': '42px', 'backgroundColor': '#0b0d12', 
                                'color': COLORS['text'], 'border': f'1px solid {COLORS["border"]}', 
                                'borderRadius': '6px', 'boxSizing': 'border-box', 'fontSize': '16px'
                            })
                        ]),
                        html.Div(style={'flex': 1}, children=[
                            html.Label("End-of-Life (%)", style={'display': 'block', 'fontSize': '14px', 'marginBottom': '8px', 'color': COLORS['text_muted']}),
                            dcc.Input(id='input-eol', type='number', value=80, step=1, min=1, max=99, style={
                                'width': '100%', 'padding': '8px 12px', 'minHeight': '42px', 'backgroundColor': '#0b0d12', 
                                'color': COLORS['text'], 'border': f'1px solid {COLORS["border"]}', 
                                'borderRadius': '6px', 'boxSizing': 'border-box', 'fontSize': '16px'
                            })
                        ]),
                        html.Div(style={'flex': 1}, children=[
                            html.Label("Yearly Degradation", style={'display': 'block', 'fontSize': '14px', 'marginBottom': '8px', 'color': COLORS['text_muted']}),
                            html.Div(id='output-yearly-deg', style={
                                'width': '100%', 'padding': '8px 12px', 'minHeight': '42px', 'backgroundColor': '#0b0d12', 
                                'color': COLORS['accent'], 'border': f'1px solid {COLORS["border"]}', 
                                'borderRadius': '6px', 'boxSizing': 'border-box', 'fontSize': '16px',
                                'display': 'flex', 'alignItems': 'center', 'fontWeight': '600'
                            })
                        ])
                    ])
                ])
            ]),
            
            # Main Content - Metrics and Chart
            html.Div(style={'flex': '3', 'minWidth': '500px', 'display': 'flex', 'flexDirection': 'column', 'gap': '30px'}, children=[
                dcc.Tabs(id="dashboard-tabs", value='tab-financials', children=[
                    dcc.Tab(label='Financial Overview', value='tab-financials', 
                        style={'backgroundColor': COLORS['panel'], 'color': COLORS['text_muted'], 'border': f'1px solid {COLORS["border"]}', 'borderBottom': 'none'}, 
                        selected_style={'backgroundColor': '#0b0d12', 'color': COLORS['accent'], 'border': f'1px solid {COLORS["border"]}', 'borderBottom': 'none'}, 
                        children=[
                            html.Div(style={'paddingTop': '25px', 'display': 'flex', 'flexDirection': 'column', 'gap': '30px'}, children=[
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
                                    'backgroundColor': COLORS['panel'], 'padding': '25px', 
                                    'borderRadius': '12px', 'border': f'1px solid {COLORS["border"]}'
                                }, children=[
                                    html.H3("10-Year Cumulative Cash Flow", style={'margin': '0 0 20px 0', 'color': COLORS['text'], 'fontSize': '18px'}),
                                    dcc.Graph(id='profit-chart', config={'displayModeBar': False})
                                ])
                            ])
                        ]
                    ),
                    
                    dcc.Tab(label='Daily Operations Simulation', value='tab-operations',
                        style={'backgroundColor': COLORS['panel'], 'color': COLORS['text_muted'], 'border': f'1px solid {COLORS["border"]}', 'borderBottom': 'none'}, 
                        selected_style={'backgroundColor': '#0b0d12', 'color': COLORS['accent'], 'border': f'1px solid {COLORS["border"]}', 'borderBottom': 'none'}, 
                        children=[
                            html.Div(id='daily-ops-unsupported', style={'display': 'none'}, children=[
                                html.Div(style={'padding': '40px', 'textAlign': 'center', 'color': COLORS['text_muted']}, children=[
                                    html.H3("Hourly simulation requires Actual Spot Data mode."),
                                    html.P("Please select 2024 or 2025 Actual Spot Prices in the Revenue Input Mode on the left sidebar.")
                                ])
                            ]),
                            html.Div(id='daily-ops-supported', style={'paddingTop': '25px', 'display': 'flex', 'flexDirection': 'column', 'gap': '20px'}, children=[
                                html.Div(style={
                                    'backgroundColor': COLORS['panel'], 'padding': '20px', 
                                    'borderRadius': '12px', 'border': f'1px solid {COLORS["border"]}'
                                }, children=[
                                    html.Label("Select Simulation Date:", style={'display': 'block', 'fontSize': '14px', 'marginBottom': '10px', 'color': COLORS['text_muted']}),
                                    dcc.DatePickerSingle(
                                        id='date-picker',
                                        date='2024-01-05',
                                        display_format='YYYY-MM-DD',
                                        style={'backgroundColor': '#0b0d12'}
                                    )
                                ]),
                                html.Div(style={
                                    'backgroundColor': COLORS['panel'], 'padding': '25px', 
                                    'borderRadius': '12px', 'border': f'1px solid {COLORS["border"]}'
                                }, children=[
                                    html.H3("24-Hour BESS Operational Sschedule", style={'margin': '0 0 20px 0', 'color': COLORS['text'], 'fontSize': '18px'}),
                                    html.P("This chart displays exactly when the BESS is charging (green negative bars) and discharging (blue positive bars) against the spot price (line).", style={'fontSize': '14px', 'color': COLORS['text_muted'], 'marginBottom': '15px'}),
                                    dcc.Graph(id='hourly-chart', config={'displayModeBar': False})
                                ])
                            ])
                        ]
                    )
                ])
            ])
        ])
    ])
