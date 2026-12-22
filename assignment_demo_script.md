# Odoo 17 Sales Demand Forecast — Demo Script

Target length: 7–8 minutes. Record the Odoo assignment database, the BPMN model in Just Flow It or another BPMN 2.0 modeler, and the relevant source files. Keep account and machine details off screen.

## 0:00–0:40 — Introduction

“This project adds a sales demand forecasting workflow to Odoo 17 Community. I’ll show the BPMN process, the forecast addon, and a live forecast produced from confirmed sample orders.”

Show the repository name and the assignment deliverables without exposing credentials.

## 0:40–2:00 — BPMN collaboration

Open `bpmn/integrated_sales_forecasting.bpmn` in Just Flow It or a BPMN 2.0 modeler. Explain the two participants: Sales and fulfillment, and the Forecasting module.

“The sales process confirms an order and checks stock. Available stock continues to picking, packing, and delivery. If stock is unavailable, the sales process sends a forecast request to the analytics participant. The analytics participant reads six completed months of confirmed sales, calculates a next-month forecast, and backtests it with WAPE. It sends the forecast result back. Positive demand creates replenishment advice; zero demand goes to planner review.”

Point out the stock gateway, the forecast-positive gateway, the two message exchanges, and the Odoo sales history data store.

## 2:00–3:00 — Addon structure and method

Show `sales_prediction/__manifest__.py`, then `sales_prediction/models/prediction.py` and the Sales Reporting menu/action XML.

“The wizard reads confirmed and completed sales order lines for one company. It excludes the current incomplete month, converts quantities to the product’s default unit, and uses the latest three complete months for the forecast. The weights are 20 percent, 30 percent, and 50 percent from oldest to newest.”

Show the formula:

```text
forecast = 0.20 × oldest month + 0.30 × middle month + 0.50 × latest month
```

“WAPE is calculated from rolling one-month-ahead backtests over the available six-month history. A lower WAPE means a closer fit on those historical forecasts, but it is not a guarantee of future accuracy.”

## 3:00–4:00 — Odoo setup and sample history

Open the local Odoo `test` database on port 8070. Navigate to Sales and show the confirmed sample orders for the six completed months. Avoid showing login credentials or unrelated customer details.

“The sample data contains two demo customers, three beverage products, and six confirmed monthly orders. Each order has a line for each product, so the forecast uses 18 product lines. Draft quotations are not included.”

## 4:00–5:40 — Live forecast

Navigate to **Sales → Reporting → Demand Forecast**. Point out the six-month history range, next forecast month, latest-three-month quantities, forecast quantity, WAPE, and backtest period count.

Use Orange Juice 1L to verify the formula:

```text
Six completed months of orange juice demand: 10, 12, 14, 16, 18, 20
Forecast: 0.20 × 16 + 0.30 × 18 + 0.50 × 20 = 18.6 units
Backtest WAPE: 18.9%
```

Show the other results briefly: Apple Juice 1L forecasts 20.8 units with approximately 11.8% WAPE; Lemon Juice 1L forecasts 12.1 units with approximately 14.0% WAPE. Refresh the wizard and explain that new confirmed orders are picked up after refresh.

## 5:40–6:30 — Access and validation

Show the addon access file and the Sales Reporting menu. State that the addon is installed in the local Odoo `test` database, and that the forecast wizard returned all three products from the sample history.

Show one database or UI confirmation only if it is already prepared; do not expose database passwords, service credentials, or configuration secrets.

## 6:30–7:20 — Repository and closing

Show the GitHub repository and its main deliverables: addon, BPMN model, seed script, configuration example, and README.

“The assignment delivers a working Odoo 17 forecasting addon, a two-participant BPMN collaboration, repeatable sample data, and a GitHub repository. The forecast is a planning aid based on historical sales; users should review the demand and WAPE before making replenishment decisions.”

End with the live forecast screen visible.
