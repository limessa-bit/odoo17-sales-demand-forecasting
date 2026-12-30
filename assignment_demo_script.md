# 10-Minute Assignment Walkthrough — Four Presenters

Use the four speaker roles below and replace them with your team members' names. Rehearse handoffs and keep the recording between 9 and 10 minutes. Show only the dedicated demo database; do not show credentials or claim results that are not visible in the recording.

## Presenter 1 — Business process and BPMN (0:00–2:30)

### 0:00–0:35 — Introduce the project

“Our project integrates Odoo 17 Sales and Inventory to help a planner respond to demand and stock shortages. The custom add-on compares three demand estimates, measures their past errors, and presents a stock replenishment recommendation for a person to review.”

### 0:35–2:30 — Explain the BPMN collaboration

Show `bpmn/order_to_stock_replenishment.bpmn` at a readable zoom. Point to both participants, both gateways, and the cross-process message flows.

“The Sales and Order Fulfilment process registers and confirms a customer order, checks stock, and asks whether there is enough stock to fulfil it. If yes, the order is picked, packed, and delivered. If not, Sales sends a demand-review request to Inventory Replenishment Planning.

“Planning reads sales history and current inventory, calculates SMA, WMA, and SES forecasts, backtests them, and calculates target stock. The positive-gap gateway leads to one of two responses: replenishment advice or advice that no replenishment is needed. Sales then reviews the result and either arranges stock or offers a backorder, substitute, or revised date. The diagram shows one request flow and two alternative response flows; planner approval is manual.”

Handoff: “Presenter 2 will show how the Odoo add-on implements the planning side.”

## Presenter 2 — Odoo integration and implementation (2:30–5:00)

### 2:30–3:10 — Show the Odoo module setup

In VS Code, show `sales_replenishment/__manifest__.py`, then show the installed **Sales** and **Inventory** apps in Odoo if available.

“The add-on declares dependencies on Sales, Stock, and their integration. It adds the Replenishment Planner under Sales Reporting. Our example data is fictional and belongs in a dedicated demo database.”

### 3:10–4:20 — Explain the data path

Show `sales_replenishment/models/replenishment.py`.

“The planner reads confirmed sales-order lines with positive delivered quantities, limits the analysis to completed calendar months, groups demand by the sales-order date, and converts quantities to the product’s default unit. It also reads projected stock. The current partial month is excluded.”

### 4:20–5:00 — Explain the interface and safety boundary

Show `sales_replenishment/views/replenishment_views.xml` and `sales_replenishment/forecasting.py`.

“The interface exposes the method choice, history window, forecast comparison, backtest metrics, and stock recommendation. The suggested quantity is advisory: this module does not automatically create purchase or manufacturing orders.”

Handoff: “Presenter 3 will run the planner and explain a live product result.”

## Presenter 3 — Seeded data and live forecast (5:00–7:30)

### 5:00–5:40 — Show the demonstration data

In Odoo, show the three fictional products and their six monthly confirmed orders with completed deliveries. Open the planner and show the history-month and model settings.

“This repeatable example contains three stockable products, two fictional customers, and six months of delivered quantities. The planner uses the same rolling one-month-ahead periods to compare all three methods.”

### 5:40–6:20 — Recompute and show the results

Click **Recompute**. Show all product rows, then open Pump Cartridge’s **Six-Month Sales History** and **Model Comparison**.

“The planner displays the selected model’s next-month forecast, MAE, RMSE, and WAPE. The detail view also lets us compare all three forecasts and their WAPE values.”

### 6:20–7:30 — Check the forecast arithmetic

Use the values visible in the current Odoo screen. If they match the seeded example, say:

“For Pump Cartridge, the six monthly quantities are 12, 14, 13, 17, 18, and 20. WMA uses the latest three: 20 percent of 17, plus 30 percent of 18, plus 50 percent of 20, which gives 18.80 units. Its three backtest actuals are 17, 18, and 20; the total absolute error is 10, so WAPE is 10 divided by 55, or about 18.2 percent.”

If the live database shows different values, explain those values instead of reading the example.

Handoff: “Presenter 4 will explain the stock recommendation, validation, and limitations.”

## Presenter 4 — Stock decision, validation, and conclusion (7:30–10:00)

### 7:30–8:20 — Explain the replenishment recommendation

Show Pump Cartridge’s **Stock Decision** page and point to projected stock, safety stock, target stock, and suggested replenishment.

“The planner combines the selected forecast, lead time, review period, and demand variability to estimate safety stock and target stock. In the seeded example, 15 days of lead time, a 30-day review period, and 6 projected units produce a suggested replenishment of about 25.55 units. This remains a planner-reviewed recommendation, not an automatically created order.”

### 8:20–9:15 — Show checks that were actually run

At the repository root, run and show the real output:

```powershell
python -B -m unittest discover -s tests -v
python -B scripts/validate_bpmn.py
```

“The nine framework-independent tests cover forecast and backtest calculations, seeded product values, and replenishment arithmetic. The BPMN checker verifies XML parsing and selected structural references. It is not a BPMN 2.0 schema validator, and it does not replace opening the diagram in a BPMN editor. These checks also do not replace demonstrating the Odoo add-on running live.”

### 9:15–10:00 — State limitations and close

“This is a small planning example, not a production forecasting guarantee. It uses six months of history and three rolling test periods; it does not model seasonality, supplier variability, or returns. The planner keeps the recommendation visible for human review. Together, we have shown the BPMN process, the Sales and Inventory integration, the forecast, and the replenishment decision.”

## Recording checklist

- Give each team member a speaking role and rehearse the handoffs.
- Show both BPMN participants, the decision gateways, and all three message flows.
- Show the actual Odoo 17 planner, the seed records, and a freshly recomputed result.
- Keep the live forecast visible during the numeric explanation; use the example numbers only if they match.
- Show real test and validator output. Do not fabricate screenshots, database results, or successful checks.
- Keep account details and credentials off screen.
