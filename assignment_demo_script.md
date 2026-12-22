# Odoo 17 Sales and Demand Forecasting — Demo Script

Target length: 7–8 minutes. Record the Odoo 17 interface, one BPMN 2.0 modeler, and the source files. Use the dedicated assignment database. Keep account details and unrelated customer information off screen.

## 0:00–0:35 — Introduction

“This mini-project integrates Odoo Sales and Inventory with a custom demand-forecasting add-on. I’ll show the connected BPMN processes, the Python implementation, and a live forecast validated against six months of synthetic orders.”

Show the repository `limessa-bit/odoo17-sales-demand-forecasting` and the three assignment deliverables in the README.

## 0:35–1:45 — BPMN collaboration

Open `bpmn/integrated_sales_forecasting.bpmn`. Show the two participant pools:

- **Main Process: Sales and Inventory Operations**
- **Supporting Process: Demand Forecasting**

“The operational process confirms the sales order and checks available stock. The exclusive gateway splits the flow: sufficient stock goes to delivery; a shortage sends a forecast request to the supporting process. That process reads confirmed Sales history and Inventory stock, calculates and backtests three models, then returns the forecast, metrics, and replenishment gap. The operational process reviews the recommendation before arranging any replenishment.”

Point to the stock decision gateway and the two message flows. Name the request data (product, requested quantity, planning context) and response data (forecast month, selected method, MAE, MAPE, projected stock, replenishment gap).

## 1:45–2:35 — Odoo configuration and sample data

Show that Odoo 17 Community has the Sales and Inventory applications installed. Show the sample order list filtered to the six `MTIE-DEMAND-FORECAST` references and the three demo products.

“The seed data has two synthetic customers, three stockable beverage products, and six monthly confirmed, delivered orders. Because each order has all three products, the backtest has three one-month-ahead periods per product. The starter data is fictional.”

## 2:35–4:00 — Add-on code

Open `sales_prediction/__manifest__.py`. Point out the `sale` and `stock` dependencies. Open `sales_prediction/models/prediction.py` and show the six-month aggregation, unit conversion, MA, WMA, SES, and `_backtest_metrics` logic.

“MA averages the latest three complete months. WMA weights the oldest, middle, and latest values 20, 30, and 50 percent. SES uses alpha 0.50. The methods are scored on the same rolling one-month-ahead targets with MAE and MAPE. MAPE ignores zero actuals and shows N/A when every backtest actual is zero.”

Show the stock reads for `free_qty` and `virtual_available`. Explain that the selected forecast is compared with projected stock; the add-on displays a replenishment quantity for planner review and does not create an order.

Open `sales_prediction/views/sale_dashboard.xml` and point out the **Sales → Reporting → Demand Forecast** action and the Forecast and stock, Model comparison, and Six-month history tabs.

## 4:00–5:00 — Numeric validation

Use Orange Juice 1L as the check. Show the six chronological sales quantities: `10, 12, 14, 16, 18, 20`.

```text
WMA forecast = 0.20 × 16 + 0.30 × 18 + 0.50 × 20 = 18.60 units
WMA MAE      = (3.40 + 3.40 + 3.40) / 3 = 3.40 units
WMA MAPE     = mean(3.40/16, 3.40/18, 3.40/20) × 100 = 19.0%
Closing projected stock = 10 units
Recommended replenishment = max(0, 18.60 − 10) = 8.60 units
```

Explain that model accuracy describes the available backtest history and is not a guarantee of future demand.

## 5:00–6:30 — Live forecast in Odoo

Navigate to **Sales → Reporting → Demand Forecast**. Show the six-month window and next forecast month. In the default WMA view, point out selected forecast, selected MAE and MAPE, available stock, projected stock, and recommended replenishment.

Open **Model comparison** and show MA, WMA, and SES values and error metrics. Change the method dropdown to MA, then SES, and explain that the selected forecast and gap update together. Open **Six-month history** to show the values used by the calculations. Click **Refresh Forecast** and show the live calculation completing again.

For the seeded sample under WMA, the forecast and replenishment values are:

| Product | WMA forecast | Projected stock | Suggested gap |
| --- | ---: | ---: | ---: |
| Orange Juice 1L | 18.60 | 10 | 8.60 |
| Apple Juice 1L | 20.80 | 8 | 12.80 |
| Lemon Juice 1L | 12.10 | 8 | 4.10 |

## 6:30–7:20 — Close

Show the module source, the integrated BPMN, and the README setup instructions.

“The repository contains the installable Odoo 17 add-on, a two-process BPMN collaboration with explicit request and response exchanges, and reproducible validation data. Sales and Inventory provide the source records; the planner remains responsible for the final replenishment decision.”

End on the live forecast screen. The final recording should be 5–10 minutes and include voiceover.

