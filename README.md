# Odoo 17 Intelligent Sales and Demand Forecasting

An Odoo 17 Community add-on that compares product-demand forecasts from confirmed sales, reads inventory quantities, and gives planners a replenishment gap to review.

## Assignment deliverables

- `sales_prediction/` — Odoo add-on with forecast wizard, Sales Reporting menu, model comparison, backtesting, and inventory recommendation.
- `bpmn/integrated_sales_forecasting.bpmn` — one BPMN 2.0 collaboration containing the Sales and Inventory operational process and its connected forecasting process. It includes a stock decision gateway and request/response message flows.
- `assignment_demo_script.md` — a timed 7–8 minute voiceover and screen walkthrough for the required live demo video.

## What the add-on does

The wizard reads positive product quantities on confirmed or completed sales orders for the selected company. It uses the six most recent completed calendar months, excludes the current incomplete month, and converts sales quantities to each product's default unit of measure.

It shows three next-month forecasts:

```text
MA  = average of the latest three complete months
WMA = 0.20 × oldest + 0.30 × middle + 0.50 × latest
SES = exponential smoothing with alpha = 0.50
```

All methods are evaluated on the same rolling one-month-ahead backtest periods using MAE and MAPE. MAPE excludes zero actuals and displays `N/A` if every backtest actual is zero. The planner chooses the method used for the selected forecast.

The add-on also reads current available stock and projected stock from Odoo Inventory. It calculates:

```text
recommended replenishment = max(0, selected forecast − projected stock)
```

This value is decision support. The module does not create purchase or manufacturing orders automatically.

## Windows setup

1. Install Odoo 17 Community and PostgreSQL, then create a dedicated assignment database.
2. Install the **Sales** and **Inventory** applications. The add-on declares both as dependencies.
3. Copy the `sales_prediction` directory into `C:\odoo-custom-addons\sales_prediction`.
4. Add `C:\odoo-custom-addons` to `addons_path` in the local Odoo configuration. Use `odoo.conf.example` as a template and set credentials locally; do not commit `odoo.conf`.
5. Restart the Odoo server, update the Apps list, then install or upgrade **Sales Demand Forecast**.
6. Open **Sales → Reporting → Demand Forecast**. Select a forecast method and use **Refresh Forecast** after changing the company or confirming new orders.

The example configuration uses port `8070`; open the port configured on your machine.

## Seed data for the live demo

Run `scripts/seed_sales_history.py` from an Odoo shell in a dedicated, disposable assignment database. The script creates two synthetic customers, three stockable beverage products, and six monthly sales orders. It applies opening stock, confirms and delivers each historical order, and leaves a small closing balance so the forecast can show replenishment advice. It is idempotent after all six sample deliveries are complete; it refuses to continue after a partial run.

Use the exact file path configured on your machine, for example:

```python
exec(open(r'C:\odoo-custom-addons\scripts\seed_sales_history.py').read())
```

The products, customers, prices, and quantities are fictional demonstration data. Do not run the seed script in a personal or production database.

## Verify the demo results

With the seeded history, Orange Juice 1L has monthly quantities `10, 12, 14, 16, 18, 20`. Its WMA is:

```text
0.20 × 16 + 0.30 × 18 + 0.50 × 20 = 18.60 units
```

The three shared one-month-ahead backtest actuals for that product are `16, 18, 20`. WMA MAE is `3.40` units and MAPE is `19.0%`. The seed script leaves 10 units in stock, so the WMA replenishment gap is `8.60` units.

Record a 5–10 minute video using `assignment_demo_script.md`. It covers the BPMN collaboration, Sales and Inventory setup, the add-on code, the live forecast, and a numeric validation against the seeded history.

