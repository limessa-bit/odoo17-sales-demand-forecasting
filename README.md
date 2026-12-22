# MTIE Odoo 17 Sales and Inventory Replenishment Planner

This project connects Odoo Sales and Inventory to help a planner decide what stock to replenish. It uses delivered sales history to compare three demand estimates, backtests each method, calculates a safety-stock target, and shows a suggested replenishment quantity in Odoo.

## Assignment deliverables

- `bpmn/order_to_stock_replenishment.bpmn` — a BPMN 2.0 collaboration with Sales and Inventory Planning processes, stock decisions, and request/response message flows.
- `sales_replenishment/` — an Odoo 17 Community add-on that depends on Sales and Inventory and exposes the planner in the Sales Reporting menu.
- `scripts/seed_replenishment_history.py` — a repeatable setup script for three products, two customers, and six delivered monthly orders.
- `assignment_demo_script.md` — a timed 7–8 minute voiceover walkthrough.

## What the module calculates

The planner aggregates delivered quantities from the six most recently completed months, converts every quantity to the product's default unit, and compares:

```text
SMA = mean of the latest three complete months
WMA = 20% oldest + 30% middle + 50% latest
SES = exponential smoothing with alpha 0.40
```

Each method is tested on the same rolling one-month-ahead targets. The UI shows MAE, RMSE, and WAPE. The planner selects a method, then calculates:

```text
safety stock = 1.65 × standard deviation of monthly demand × sqrt(lead time / 30)
target stock = selected monthly forecast × (lead time + review period) / 30 + safety stock
suggested replenishment = max(0, target stock − projected stock)
```

The suggested quantity is for planner review. The module does not create purchase or manufacturing orders.

## Install on Odoo 17 Community

1. Install PostgreSQL, Odoo 17 Community, and the Sales and Inventory applications.
2. Copy the `sales_replenishment` directory into an Odoo add-ons path.
3. Add that directory to `addons_path` and restart Odoo. Use `odoo.conf.example` as a local template; keep real credentials in a local configuration file.
4. Update the Apps list and install **MTIE Sales and Inventory Replenishment Planner**.
5. Open **Sales → Reporting → Replenishment Planner**.
6. Use the seed script from an Odoo shell in a dedicated demo database, then click **Recompute** in the planner.

The verified local demo database is `mtie_replenishment_demo_20261222` on `http://localhost:8070`. It was created separately, so the earlier Odoo database was left in place.

The demo data is fictional. Do not run the seed script against a production database.

## Seeded example

The script creates six monthly confirmed and delivered orders from two synthetic customers. Each order contains all three demo products, so each product has six positive monthly sales quantities.

| Product | Six monthly quantities | Closing stock | WMA forecast | WMA WAPE |
| --- | --- | ---: | ---: | ---: |
| Pump Cartridge | 12, 14, 13, 17, 18, 20 | 6 | 18.80 | 18.2% |
| Filter Pack | 20, 18, 22, 19, 23, 25 | 10 | 23.20 | 12.1% |
| Valve Kit | 6, 8, 10, 9, 12, 14 | 4 | 12.40 | 18.9% |

For Pump Cartridge, the WMA is `0.20 × 17 + 0.30 × 18 + 0.50 × 20 = 18.80`. The three backtest targets are 17, 18, and 20; their WMA absolute errors total 10, so WAPE is `10 / 55 × 100 = 18.2%`. With a 15-day lead time and 30-day review period, target stock is about 31.55 units and suggested replenishment is about 25.55 units after 6 units of projected stock.

## Demo recording

Record a 5–10 minute video with voiceover. `assignment_demo_script.md` covers the BPMN, the Odoo module, the seeded history, the model comparison, and a numeric check. Keep the demo database and synthetic records visible, and keep account details off screen.

