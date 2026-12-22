# Phase 1 — Initial BPMN Process Design

**Project:** Odoo 17 Intelligent Sales & Demand Forecasting  
**Status:** Initial design proposal; BPMN 2.0 diagrams still need to be created and validated.

## Process A — Main operational process: Sales and Inventory

1. Customer places an order.
2. Sales user creates a quotation in Odoo Sales.
3. Quotation is confirmed as a sales order.
4. Odoo Inventory checks available stock for the ordered products.
5. **Gateway: Is available stock sufficient?**
   - **Yes:** reserve/prepare the products, deliver the order, and record the completed transaction.
   - **No:** communicate the product and quantity requirement to the forecasting/decision process; use the replenishment recommendation to support purchasing or replenishment planning.
6. Complete the order workflow when delivery/replenishment permits.

## Process B — Supporting decision process: Demand Forecasting

1. Retrieve historical sales quantities from Odoo Sales.
2. Retrieve current stock information from Odoo Inventory.
3. Aggregate quantities by product and month.
4. Calculate forecasts using Moving Average (MA), Weighted Moving Average (WMA), and Exponential Smoothing (ES).
5. Evaluate forecast errors using MAE and MAPE on historical periods.
6. Identify the best-performing method using the chosen validation procedure.
7. Generate next-month demand forecasts.
8. Compare predicted demand with current stock and calculate a replenishment recommendation.
9. Return the forecast and recommendation to the operational process for planning.

## Data exchanged between processes

**From Process A to Process B**
- Product identifier
- Historical sales quantities / time series
- Current stock quantity
- Product and planning context

**From Process B to Process A**
- Forecast period
- Predicted demand by product
- Forecasting method selected
- MAE and MAPE validation metrics
- Stock gap / replenishment recommendation

## Modeling notes

- Model the two processes as BPMN 2.0 collaborations or clearly linked processes with message/data flows.
- Include pools/lanes for Customer, Sales, Inventory/Warehouse, and Forecasting module/Planner as appropriate.
- Use a BPMN exclusive gateway for the stock-sufficiency decision in Process A.
- The return of forecasting results should be represented as an explicit message/data exchange.
- Do not model forecasting output as an automatic purchase order unless that behavior is implemented and validated in Odoo. At this stage it is a decision-support recommendation.
- The small beverage manufacturer and Orange Juice 1L, Apple Juice 1L, and Lemon Juice 1L are proposed illustrative examples, not real company data.

## Next action

Create and export valid BPMN 2.0 XML files for the operational process and forecasting process, then validate their connections and gateway logic.
