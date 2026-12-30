# MTIE Odoo 17 Sales and Inventory Replenishment Planner

This project connects Odoo Sales and Inventory to help a planner decide what stock to replenish. It reads confirmed `sale.order` lines with a positive delivered quantity, groups those quantities by sales-order month, compares three demand estimates, backtests each method, and shows a suggested replenishment quantity in Odoo.

## Ownership and AI assistance

Repository maintainer: [limessa-bit](https://github.com/limessa-bit). AI assistance was used during development and documentation; the repository's commit co-author records are retained. The team should verify the work and follow the course's disclosure requirements before submission.

## Assignment deliverables

- `bpmn/order_to_stock_replenishment.bpmn` — a BPMN 2.0 collaboration with Sales and Inventory Planning processes, stock decisions, and request/response message flows.
- `sales_replenishment/` — an Odoo 17 Community add-on that depends on Sales and Inventory and exposes the planner in the Sales Reporting menu.
- `scripts/seed_replenishment_history.py` — a repeatable setup script for three products, two customers, and six monthly confirmed orders with completed deliveries.
- `tests/` and `scripts/validate_bpmn.py` — framework-independent forecast checks and BPMN XML/structure checks.
- `assignment_demo_script.md` — a timed 10-minute, four-presenter walkthrough.

## What the module calculates

The planner sums positive `qty_delivered` values from confirmed sale-order lines in the six most recently completed order months. It converts every quantity to the product's default unit, excludes the current partial month, and compares:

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

The selected model is user-controlled; WMA is the default, and the planner does not automatically choose the lowest-error method. The suggested quantity is for planner review. The module does not create purchase or manufacturing orders.

### Assumptions and limits

- Demand is bucketed by `sale.order.date_order`, not by the stock transfer completion date. A partially delivered line contributes its delivered quantity to its order month.
- SMA and WMA use the latest three months. SES uses alpha `0.40`, initialized from the first observation. Backtesting uses the same rolling one-month-ahead target months for all methods.
- Safety stock uses a fixed `1.65` service factor and population standard deviation over the selected monthly window. This is a simple planning heuristic; it does not model seasonality, supplier variability, correlated demand, or a calibrated service-level distribution.
- Returns and credit notes are not netted against delivered quantities. Short histories and changing demand patterns can make the forecast less reliable.

## Install on Odoo 17 Community

1. Install PostgreSQL, Odoo 17 Community, and the Sales and Inventory applications.
2. Copy the `sales_replenishment` directory into an Odoo add-ons path.
3. Add that directory to `addons_path` and restart Odoo. Use `odoo.conf.example` as a local template; keep real credentials in a local configuration file.
4. Update the Apps list and install **MTIE Sales and Inventory Replenishment Planner**.
5. Open **Sales → Reporting → Replenishment Planner**.
6. In an Odoo shell connected to a dedicated demo database, run `exec(open(r"C:/path/to/odoo17-sales-demand-forecasting/scripts/seed_replenishment_history.py", encoding="utf-8").read())`, then click **Recompute** in the planner.

The repository records a local run in the dedicated database `mtie_replenishment_demo_20261222` on `http://localhost:8070`. This review did not independently open or rerun that database, so the values below are repository-recorded results rather than results reproduced in this review.

An earlier session separately reported an Odoo 17 Community run (build `17.0.20261124`) of the earlier forecast-only add-on in isolated database `assignment_validation`: AX-17 forecast 2.50 Units / MAE 0.83; CX-200 6.17 / 1.00; VX-45 3.17 / 0.92. Those results were not independently reproduced here and belong to the earlier add-on/data set; they do not validate this rebuilt replenishment planner.

The demo data is fictional. Do not run the seed script against a production database.

## Seeded example

The script creates six monthly confirmed and delivered orders from two synthetic customers. Each order contains all three demo products, so each product has six positive monthly sales quantities.

| Product | Six monthly quantities | Closing stock | WMA forecast | WMA WAPE |
| --- | --- | ---: | ---: | ---: |
| Pump Cartridge | 12, 14, 13, 17, 18, 20 | 6 | 18.80 | 18.2% |
| Filter Pack | 20, 18, 22, 19, 23, 25 | 10 | 23.20 | 12.1% |
| Valve Kit | 6, 8, 10, 9, 12, 14 | 4 | 12.40 | 18.9% |

For Pump Cartridge, the WMA is `0.20 × 17 + 0.30 × 18 + 0.50 × 20 = 18.80`. The three backtest targets are 17, 18, and 20; their WMA absolute errors total 10, so WAPE is `10 / 55 × 100 = 18.2%`. With a 15-day lead time and 30-day review period, target stock is about 31.55 units and suggested replenishment is about 25.55 units after 6 units of projected stock.

## Checks and demo recording

Run the checks that do not require an Odoo server from the repository root:

```powershell
python -B -m unittest discover -s tests -v
python -B scripts/validate_bpmn.py
```

The tests cover the pure forecast and replenishment-policy calculations, values derived from the seed data, and BPMN XML/structural references. They do not prove that the add-on installs or runs in Odoo. The BPMN check is not a BPMN 2.0 schema validator and does not replace opening the file in a BPMN editor.

Record a 5–10 minute video with voiceover. `assignment_demo_script.md` covers the BPMN, the Odoo module, the seeded history, the model comparison, and a numeric check. Keep the demo database and synthetic records visible, and keep account details off screen.

