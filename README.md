# MTIE Odoo 17 Sales & Inventory Replenishment Planner

An Odoo 17 Community add-on that combines sales history, demand forecasting, and inventory information to support stock-replenishment decisions.

The planner analyses delivered quantities from confirmed sales orders, compares three forecasting methods, evaluates their historical accuracy, and calculates a suggested replenishment quantity for planner review.

## Project overview

**Objective:** support inventory planning by connecting Odoo Sales data with demand estimates and projected stock.

**Platform:** Odoo 17 Community  
**Applications:** Sales and Inventory  
**Custom module:** `sales_replenishment`  
**Process model:** BPMN 2.0

### Main capabilities

- Extracts positive delivered quantities from confirmed sales-order lines.
- Groups demand by sales-order month and converts quantities to the product's default unit of measure.
- Compares Simple Moving Average (SMA), Weighted Moving Average (WMA), and Simple Exponential Smoothing (SES).
- Backtests the forecasting methods using rolling one-month-ahead targets.
- Reports forecast accuracy using MAE, RMSE, and WAPE.
- Calculates safety stock, target stock, and a suggested replenishment quantity.
- Displays the results in an Odoo planner interface.
- Leaves the final replenishment decision to the user; it does not automatically create purchase or manufacturing orders.

## Process overview

1. **Sales data:** retrieve confirmed sales-order lines with positive delivered quantities.
2. **Demand preparation:** aggregate delivered quantities by sales-order month over the six most recently completed months.
3. **Forecasting:** calculate SMA, WMA, and SES demand estimates.
4. **Evaluation:** compare each method against the same rolling one-month-ahead targets using MAE, RMSE, and WAPE.
5. **Inventory planning:** calculate safety stock and target stock, then compare the target with projected stock.
6. **Planner review:** display the suggested replenishment quantity in Odoo for a human decision.

## Forecasting and replenishment logic

The planner uses the following methods:

```text
SMA = mean of the latest three complete months
WMA = 20% oldest + 30% middle + 50% latest
SES = exponential smoothing with alpha = 0.40
```

The interface reports three evaluation metrics:

- **MAE:** Mean Absolute Error.
- **RMSE:** Root Mean Squared Error.
- **WAPE:** Weighted Absolute Percentage Error.

The replenishment policy is:

```text
safety stock = 1.65 × standard deviation of monthly demand
               × sqrt(lead time / 30)

target stock = selected monthly forecast
               × (lead time + review period) / 30
               + safety stock

suggested replenishment = max(0, target stock − projected stock)
```

WMA is the default method, but the forecasting method is user-selectable. The module does not automatically select the method with the lowest backtest error.

## Repository contents

| Path | Description |
| --- | --- |
| `sales_replenishment/` | Odoo 17 Community add-on, including models, views, security rules, and module metadata. |
| `bpmn/order_to_stock_replenishment.bpmn` | BPMN collaboration describing Sales and Inventory Planning processes, decisions, and message flows. |
| `scripts/seed_replenishment_history.py` | Script to create fictional demonstration products, customers, and sales history. |
| `scripts/validate_bpmn.py` | XML and structural checks for the BPMN file. |
| `tests/` | Framework-independent tests for forecasting and replenishment calculations. |
| `assignment_demo_script.md` | Suggested 10-minute walkthrough for four presenters. |
| `odoo.conf.example` | Example local Odoo configuration. |

## Installation

### Requirements

- Odoo 17 Community
- PostgreSQL
- Odoo Sales application
- Odoo Inventory application
- Python environment compatible with the Odoo 17 installation

### Install the add-on

1. Install and configure PostgreSQL and Odoo 17 Community.
2. Copy the `sales_replenishment` directory into an Odoo add-ons directory.
3. Add that directory to the Odoo `addons_path` configuration.
4. Restart the Odoo server.
5. Open the Apps menu and update the Apps list.
6. Search for **MTIE Sales and Inventory Replenishment Planner** and install it.
7. Open **Sales → Reporting → Replenishment Planner**.

Use `odoo.conf.example` as a local configuration reference. Keep database passwords and other credentials in a private local configuration file; do not commit them to the repository.

### Load demonstration data

The seed script creates fictional data for three products, two customers, and six monthly confirmed orders with completed deliveries.

Run it from an Odoo shell connected to a dedicated demonstration database:

```python
exec(open(
    r"C:/path/to/odoo17-sales-demand-forecasting/scripts/seed_replenishment_history.py",
    encoding="utf-8"
).read())
```

Then open the Replenishment Planner and select **Recompute**.

**Important:** the seed script creates demonstration records. Do not run it against a production database.

## Demonstration dataset

The example dataset contains six monthly delivered quantities for each product:

| Product | Monthly quantities | Closing stock | WMA forecast | WMA WAPE |
| --- | --- | ---: | ---: | ---: |
| Pump Cartridge | 12, 14, 13, 17, 18, 20 | 6 | 18.80 | 18.2% |
| Filter Pack | 20, 18, 22, 19, 23, 25 | 10 | 23.20 | 12.1% |
| Valve Kit | 6, 8, 10, 9, 12, 14 | 4 | 12.40 | 18.9% |

For Pump Cartridge:

```text
WMA = (0.20 × 17) + (0.30 × 18) + (0.50 × 20)
    = 18.80
```

The three WMA backtest targets are 17, 18, and 20. Their absolute errors total 10, giving:

```text
WAPE = (10 / 55) × 100 = 18.2%
```

With a 15-day lead time and a 30-day review period, the recorded example gives a target stock of approximately 31.55 units. After subtracting 6 units of projected stock, the suggested replenishment is approximately 25.55 units.

These values describe the seeded example and depend on the demonstration database and its configuration.

## Validation

Run the checks that do not require an Odoo server from the repository root:

```powershell
python -B -m unittest discover -s tests -v
python -B scripts/validate_bpmn.py
```

The tests cover the pure forecasting and replenishment-policy calculations, example values derived from the seed data, and BPMN XML/structural references.

**Validation limits:**

- The framework-independent tests do not prove that the add-on installs or runs correctly in Odoo.
- The BPMN script checks XML structure and selected references; it is not a formal BPMN 2.0 schema validator.
- Open `bpmn/order_to_stock_replenishment.bpmn` in a BPMN-compliant editor to inspect the rendered process and validate the diagram.

## Assumptions and limitations

- Demand is grouped by `sale.order.date_order`, not by stock-transfer completion date. A partially delivered line contributes its delivered quantity to its sales-order month.
- The analysis uses the six most recently completed order months and excludes the current partial month.
- SMA and WMA use the latest three months. SES uses alpha `0.40` and is initialized from the first observation.
- All forecasting methods are evaluated against the same rolling one-month-ahead target months.
- Safety stock uses a fixed factor of `1.65` and population standard deviation over the selected monthly demand window. This is a planning heuristic, not a calibrated service-level model.
- The current approach does not explicitly model seasonality, supplier lead-time variability, correlated demand, returns, or credit notes.
- Short histories or changing demand patterns may reduce forecast reliability.
- The suggested replenishment quantity is advisory. Purchase and manufacturing orders are not created automatically.

## Presentation

The `assignment_demo_script.md` provides a suggested 10-minute, four-presenter walkthrough covering the BPMN process, Odoo add-on, demonstration data, forecast comparison, and a numerical replenishment example.

Before recording, verify the module in the demonstration database, use the values displayed by the live Odoo instance, and keep credentials and other private account information off screen.
