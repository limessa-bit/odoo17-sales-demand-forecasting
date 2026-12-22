# Add-on Implementation and Validation Scope

The `sales_prediction` add-on integrates Odoo 17 Sales and Inventory. It depends on both modules and adds **Sales → Reporting → Demand Forecast**.

## Implemented behavior

- Reads positive product quantities from confirmed and completed sales orders for the selected company.
- Uses the six most recent completed calendar months and excludes the current incomplete month.
- Converts sales quantities to each product's default unit of measure.
- Calculates MA, WMA, and SES next-month demand estimates.
- Calculates MAE and MAPE from shared rolling one-month-ahead backtest periods.
- Reads current available stock and projected stock from Odoo Inventory.
- Lets a planner select the forecast method and see the resulting demand and positive replenishment gap.
- Keeps purchasing or manufacturing decisions manual.

## Demo data

`scripts/seed_sales_history.py` is designed for a dedicated assignment database. It creates two synthetic customers, three stockable beverage products, and six monthly confirmed, delivered sales orders. It sets opening quantities to historical demand plus a small closing stock balance. A completed six-order sample is detected on rerun; a partial sample causes a clear error.

## Validation evidence to show in the video

Use Orange Juice 1L with chronological quantities `10, 12, 14, 16, 18, 20`:

- WMA forecast: `18.60` units.
- Three rolling WMA absolute errors: `3.40, 3.40, 3.40`; MAE: `3.40` units.
- WMA MAPE: `19.0%`.
- Seeded projected stock: `10` units; WMA replenishment gap: `8.60` units.

These are demonstration-data calculations. Record the live Odoo wizard and refresh action in the final 5–10 minute video to show the installed configuration, actual UI result, and validation.

