import dash
from dash import Input, Output
from layout import get_layout
from calculations import calculate_arbitrage_financials, generate_daily_profile_chart

# Initialize the Dash app
app = dash.Dash(__name__)

# Assign the decoupled layout
app.layout = get_layout()

@app.callback(
    Output('deg-params-container', 'style'),
    [Input('input-deg-model', 'value')]
)
def toggle_deg_params(mode):
    if mode == 'et':
        return {'display': 'block'}
    return {'display': 'none'}

@app.callback(
    [Output('prices-container', 'style'),
     Output('spread-container', 'style'),
     Output('cycles-container', 'style')],
    [Input('input-mode', 'value')]
)
def toggle_input_mode(mode):
    if mode == 'prices':
        return {'display': 'block'}, {'display': 'none'}, {'display': 'none'}
    elif mode == 'spread':
        return {'display': 'none'}, {'display': 'block'}, {'display': 'block'}
    else:
        # Show cycles for actual spot prices
        return {'display': 'none'}, {'display': 'none'}, {'display': 'block'}

@app.callback(
    [Output('daily-ops-unsupported', 'style'),
     Output('daily-ops-supported', 'style'),
     Output('date-picker', 'min_date_allowed'),
     Output('date-picker', 'max_date_allowed'),
     Output('date-picker', 'initial_visible_month')],
    [Input('input-mode', 'value')]
)
def toggle_daily_ops_tab(mode):
    if not mode.startswith('actual_'):
        return {'display': 'block'}, {'display': 'none'}, dash.no_update, dash.no_update, dash.no_update
    
    year = mode.split('_')[1]
    min_date = f"{year}-01-01"
    max_date = f"{year}-12-31"
    return {'display': 'none'}, {'paddingTop': '25px', 'display': 'flex', 'flexDirection': 'column', 'gap': '20px'}, min_date, max_date, min_date

@app.callback(
    Output('hourly-chart', 'figure'),
    [Input('input-mode', 'value'),
     Input('date-picker', 'date'),
     Input('input-power', 'value'),
     Input('input-duration', 'value'),
     Input('input-cycles', 'value'),
     Input('input-rte', 'value')]
)
def update_daily_ops_chart(mode, date, power, duration, cycles, rte):
    return generate_daily_profile_chart(mode, date, power, duration, cycles, rte)

@app.callback(
    [Output('output-daily', 'children'),
     Output('output-annual', 'children'),
     Output('output-breakeven', 'children'),
     Output('profit-chart', 'figure'),
     Output('output-cost', 'children'),
     Output('output-yearly-deg', 'children')],
    [Input('input-mode', 'value'),
     Input('input-power', 'value'),
     Input('input-duration', 'value'),
     Input('input-rte', 'value'),
     Input('input-offpeak', 'value'),
     Input('input-peak', 'value'),
     Input('input-spread', 'value'),
     Input('input-cycles', 'value'),
     Input('input-deg-model', 'value'),
     Input('input-fet', 'value'),
     Input('input-eol', 'value')]
)
def calculate_arbitrage(mode, power, duration, rte, offpeak, peak, spread, cycles, deg_model, fet, eol):
    return calculate_arbitrage_financials(
        mode, power, duration, rte, offpeak, peak, spread, cycles, deg_model, fet, eol
    )

if __name__ == '__main__':
    # Running on local server
    app.run(debug=True, port=8050)
