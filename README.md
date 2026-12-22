# Odoo 17 — Intelligent Sales & Demand Forecasting

**Industrial Engineering ERP Integration Project**

## Project objective

Develop an Odoo 17 Community add-on that uses historical sales to forecast next-month product demand and supports inventory replenishment decisions.

The intended integration connects:

- **Sales:** confirmed sales orders and historical product quantities.
- **Inventory:** current on-hand/forecast stock and replenishment information.
- **Custom forecasting add-on:** demand forecasts, historical accuracy indicators, and stock-gap recommendations.

## Current implementation baseline

The starter add-on is in `sales_prediction/`.

- Reads positive quantities from confirmed/completed sales orders (`sale` / `done`).
- Uses the six most recent completed calendar months, excluding the current incomplete month.
- Converts order-line quantities to the product's default unit of measure.
- Calculates a next-month Weighted Moving Average (WMA) from the latest three complete months:

```text
Forecast = 0.20 × oldest month
         + 0.30 × middle month
         + 0.50 × latest month
```

- Calculates rolling one-month-ahead WAPE over the available history.
- Displays results through **Sales → Reporting → Demand Forecast**.

**Important scope note:** the imported baseline currently implements WMA and WAPE. Comparing Moving Average (MA), WMA, and Exponential Smoothing (ES), and reading actual stock quantities from Odoo Inventory, are planned enhancements. They must be implemented and tested before the final video claims them as completed.

## Illustrative business scenario

A small beverage manufacturer with synthetic demonstration products:

- Orange Juice 1L
- Apple Juice 1L
- Lemon Juice 1L

The seed script creates two demo customers and six monthly confirmed sales orders, each containing all three products. The quantities and prices are fictional test data, not real company information.

## Repository structure

```text
odoo17-sales-demand-forecasting/
├── README.md
├── bpmn/
│   └── integrated_sales_forecasting.bpmn
├── docs/
│   ├── phase-1-process-design.md
│   └── starter-code-review.md
├── sales_prediction/
│   ├── __init__.py
│   ├── __manifest__.py
│   ├── models/
│   ├── security/
│   └── views/
├── scripts/
│   └── seed_sales_history.py
├── assignment_demo_script.md
├── odoo.conf.example
└── .gitignore
```

## Phase 1 — Business Process Modeling

The BPMN 2.0 collaboration in `bpmn/integrated_sales_forecasting.bpmn` contains two connected pools:

1. Main process: Sales and Inventory Operations.
2. Supporting process: Demand Forecasting.

The main process checks stock and follows either the delivery path or the forecast/replenishment path. The supporting process reads sales history and stock context, calculates and evaluates forecasts, then returns a recommendation. The BPMN is a target process design; its activities must be aligned with the final implemented behavior.

## Phase 2 — Odoo configuration

1. Install Odoo 17 Community and PostgreSQL.
2. Create the assignment database.
3. Install the Sales and Inventory applications.
4. Add the custom add-ons directory to Odoo's `addons_path`.
5. Install the `sales_prediction` add-on from Apps.
6. Create the synthetic products, customers, and historical sales orders.

See `odoo.conf.example` for a Windows configuration template. Keep real passwords in the local `odoo.conf`; do not commit credentials.

The example configuration uses port **8070** to allow a separate assignment instance. Use the port configured on your own machine when opening Odoo.

## Phase 3 — Custom Python module development

The next development tasks are:

- Integrate Inventory data (for example, read stock quantities from Odoo's stock models).
- Calculate stock gap and replenishment recommendation.
- Add MA and ES methods alongside WMA.
- Compare methods using a consistent backtesting period and suitable error metrics.
- Present forecast, stock, selected method, and accuracy in the Odoo interface.

## Phase 4 — Integration and validation

- Install the add-on in the assignment database.
- Validate the forecast formula with a manually calculated example.
- Validate the results against sample confirmed sales.
- Check inventory quantities and replenishment recommendations after Inventory integration.
- Record the required 5–10 minute demonstration.

## Final deliverables

1. GitHub repository containing the custom add-on, BPMN 2.0 file, and installation README.
2. Video demonstration (5–10 minutes) covering BPMN, Odoo configuration, code, live execution, and validation.

## Progress tracker

- [x] Project topic and business scenario selected.
- [x] Initial BPMN 2.0 collaboration created and refined.
- [x] Starter Odoo add-on imported into this repository.
- [x] Synthetic seed-data script added.
- [ ] Create the Odoo assignment database and install Sales/Inventory.
- [ ] Install and test the starter add-on locally.
- [ ] Add actual Inventory integration and stock-gap logic.
- [ ] Implement and compare MA, WMA, and ES.
- [ ] Validate results and finalize the video demonstration.
