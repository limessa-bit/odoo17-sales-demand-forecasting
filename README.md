# Odoo 17 – Intelligent Sales & Demand Forecasting

**Industrial Engineering ERP Integration Mini-Project**

## Project objective

Develop and integrate a custom Python module into Odoo 17 Community Edition to forecast next-month product demand from historical sales and support inventory replenishment decisions.

The planned integration connects:

- **Sales:** historical confirmed sales orders and product quantities.
- **Inventory:** current stock levels and product availability.
- **Custom forecasting module:** demand forecasts, model evaluation, and replenishment recommendations.

## Proposed forecasting approach

Compare three methods for each product:

1. Moving Average (MA)
2. Weighted Moving Average (WMA)
3. Exponential Smoothing (ES)

Evaluate forecast performance using MAE and MAPE, then identify the best-performing method based on historical validation. Present forecast demand alongside available stock to support replenishment decisions.

> The algorithms and model-selection logic are proposed project scope. They are not implemented yet.

## Example business scenario

A small beverage manufacturer with these illustrative products:

- Orange Juice 1L
- Apple Juice 1L
- Lemon Juice 1L

The planned seed dataset includes two customers, one supplier, and six months of sales history per product. These are proposed examples and will be configured in Odoo during Phase 2.

## Project workflow

### Phase 1 — Business Process Modeling (BPMN 2.0)

The initial BPMN 2.0 collaboration is saved in `bpmn/integrated_sales_forecasting.bpmn`. It contains two interconnected pools:

- **Main operational process:** customer order, sales quotation, order confirmation, stock check, delivery or request for forecasting advice; when stock is insufficient, it includes replenishment execution/receipt and a stock update/recheck before completing the order.
- **Supporting decision process:** sales and stock data retrieval, monthly aggregation, MA/WMA/ES forecasting, MAE/MAPE evaluation, model selection, stock comparison, and replenishment recommendation.

The pools exchange a forecast request and a forecast/replenishment response through BPMN message flows. The operational process includes an exclusive gateway for stock sufficiency.

Open the BPMN file with a BPMN 2.0 modeler such as Camunda Modeler or a compatible BPMN viewer to inspect the diagram. The XML includes BPMN diagram interchange coordinates.

### Phase 2 — Odoo Configuration & Seed Data

Install Odoo 17 Community Edition on Windows. Activate Sales and Inventory (mandatory). Configure relevant products and partners, and enter 5–10 realistic historical records as required by the assignment.

### Phase 3 — Custom Python Module Development

Develop the custom Odoo add-on with a manifest, initialization files, Python models, access rights, and XML views/menus. Implement the forecasting logic and expose results in the Odoo interface.

### Phase 4 — Integration & Validation

Install the module, run forecasts from the Odoo interface, compare forecasts with historical actuals, and validate forecasting and inventory KPIs.

## Repository structure

```text
odoo17-sales-demand-forecasting/
├── README.md
├── bpmn/
│   └── integrated_sales_forecasting.bpmn
├── docs/
│   └── phase-1-process-design.md
└── sales_demand_forecast/       # custom add-on to be developed
    ├── __init__.py
    ├── __manifest__.py
    ├── models/
    ├── security/
    └── views/
```

## Required final deliverables

1. **GitHub repository:** complete custom module source code, BPMN 2.0 diagram file, and concise setup README.
2. **Video demonstration (5–10 minutes):** BPMN walkthrough, Odoo configuration, custom code walkthrough, live execution in Odoo 17, and validation results.

The assignment specifies that a separate PDF report or screenshot submission is not required.

## Current status

- [x] Project topic selected.
- [x] Initial business scenario and product examples proposed.
- [x] Initial two-process workflow outlined.
- [x] Initial integrated BPMN 2.0 collaboration created.
- [x] Refine the BPMN in Just Flow It with replenishment execution and stock recheck tasks.\n- [ ] Final review of BPMN semantics, labels and process assumptions.
- [ ] Install and configure Odoo 17.
- [ ] Prepare seed data.
- [ ] Develop and integrate the custom module.
- [ ] Validate forecasts and inventory recommendations.
- [ ] Record the 5–10 minute demonstration.

## Reference

The project follows the provided **Odoo 17 ERP Integration & Custom Module Development** assignment and its accompanying Windows installation and sales-prediction starter-module manual.
