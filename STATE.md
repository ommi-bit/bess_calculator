# Project State: BESS Arbitrage Calculator

**Date:** March 2026  
**Phase:** Core logic modularization & Degradation capability implementation

## Overview
The BESS Arbitrage Calculator is a professional, dark-mode financial terminal application built using Python and Dash. It allows users to simulate the economic viability of a Battery Energy Storage System (BESS) based on NREL CAPEX costs, market electricity rates, and projected battery degradation.

## Current Architecture
The application has been recently refactored from a monolithic script into a clean, modular structure:

- **`config.py`**: Contains static configuration dictionaries such as the UI `COLORS` palette and the `NREL_CAPEX` cost estimates (in $/kW) for different battery durations, along with the USD-to-EUR exchange rate.
- **`calculations.py`**: The pure-Python core logic module. It calculates standard capacity, system cost, daily/annual profits, and the 10-year cumulative cash flow projections. This file performs all Plotly charting (`px.bar`) entirely decoupled from the Dash UI.
- **`layout.py`**: Responsible for rendering the `html.Div` tree, capturing all the visual structure, layout styling, input fields, and dynamic containers for the dashboard.
- **`app.py`**: The lightweight application edge. It spins up the `dash.Dash` app, attaches the external layout, captures all UI interactions via `@app.callback` decorators, delegates the logic heavily to `calculations.py`, and starts the server.

## Implemented Features
1. **Financial Metrics Calculation**:
   - Computes **Daily Profit** and **Annual Profit** based on system scale (Power/Duration) and Round-Trip Efficiency (RTE).
   - Generates a **Breakeven Point** (in years).
   - Visualizes a **10-Year Cumulative Cash Flow** using a dynamically colored Plotly bar chart indicating negative/positive asset balance.
2. **Revenue Modes**:
   - **Peak & Off-Peak Prices**: Calculates profit based on specific low/high rates, assuming 1 full cycle per day.
   - **Daily Spread**: Calculates profit purely off a margin spread and user-defined cycles per day.
3. **Dynamic System Pricing**:
   - Automatically maps duration (2, 4, 6, 8, or 10 hours) to 2024 NREL ATB CAPEX Data to establish the Day 0 system cost in Euros.
4. **Energy-Throughput Degradation Modeling**:
   - Based on scholarly research metrics.
   - Users can toggle degradation modeling on or off.
   - Computes yearly capacity fade from cycles-per-day using a designated Fade Factor (default $2.71 \times 10^{-5}$).
   - Prorates operational penalties against the Total System Cost based on the operational threshold defined by the End-of-Life (%) parameter.
   - Live updates a "Yearly Degradation" percentage on the dashboard.

## Next Steps / Pending Capabilities
- Implementing the non-linear **Cycle-Based (rainflow)** degradation model alongside the Energy-Throughput method.
- Integrating real-time or historical 15-min ERCOT (or localized) wholesale pricing data instead of static user inputs.
- Setting up a remote Git repository or automated deployment pipeline.
