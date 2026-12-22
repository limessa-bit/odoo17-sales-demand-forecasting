# Phase 1 — BPMN 2.0 Process Design

**Project:** Odoo 17 Intelligent Sales & Demand Forecasting  
**BPMN file:** `bpmn/integrated_sales_forecasting.bpmn`  
**Status:** Initial integrated BPMN collaboration created; review and validation in a BPMN modeler remain part of Phase 1.

## Process A — Main operational process: Sales and Inventory

1. Customer order is received.
2. Sales user creates a quotation in Odoo Sales.
3. Quotation is confirmed as a sales order.
4. Odoo Inventory checks available stock.
5. **Exclusive gateway: Is available stock sufficient?**
   - **Yes:** reserve and prepare products, deliver the order, and record the transaction.
   - **No:** send a forecast request to the supporting forecasting process.
6. Receive the forecast and stock recommendation.
7. Review the recommendation and plan replenishment.
8. Complete the order when stock becomes available.

## Process B — Supporting decision process: Demand Forecasting

1. Receive a forecast request.
2. Retrieve historical sales quantities from Odoo Sales.
3. Retrieve current stock information from Odoo Inventory.
4. Aggregate sales quantities by product and month.
5. Calculate forecasts using Moving Average (MA), Weighted Moving Average (WMA), and Exponential Smoothing (ES).
6. Evaluate model errors using MAE and MAPE.
7. Select the best-performing forecasting method.
8. Compare predicted demand with available stock.
9. Prepare a replenishment recommendation.
10. Return the forecast and recommendation to the operational process.

## Data exchanged between processes

**From Process A to Process B**
- Product identifier and requested quantity
- Planning context for the order
- Reference to current stock information and sales history used by the forecasting process

**From Process B to Process A**
- Forecast period
- Predicted demand by product
- Selected forecasting method
- MAE and MAPE validation metrics
- Stock gap and replenishment recommendation

The BPMN collaboration represents these exchanges with two message flows: a forecast request and a forecast/replenishment response.

## Gateway and decision logic

The main operational process includes an exclusive gateway:

**Is available stock sufficient?**

- Yes → proceed to reserve, prepare, and deliver.
- No → request forecast and replenishment advice.

The forecasting process supports planning; it does not automatically create a purchase order. Any purchase or replenishment action remains subject to review and later Odoo configuration.

## Diagram contents

The integrated BPMN 2.0 XML contains two participant pools and their internal sequence flows:
- Main Process: Sales and Inventory Operations
- Supporting Process: Demand Forecasting

The file includes BPMN diagram interchange coordinates so compatible BPMN modelers can display the collaboration visually.

## Validation checklist

- [ ] Open `bpmn/integrated_sales_forecasting.bpmn` in a BPMN 2.0 modeler.
- [ ] Confirm both participant pools and all sequence flows render.
- [ ] Confirm the stock-sufficiency exclusive gateway and Yes/No branches.
- [ ] Confirm both message flows connect the operational and forecasting processes.
- [ ] Review task wording against the final Odoo configuration before recording the demonstration.

## Business scenario

The small beverage manufacturer and Orange Juice 1L, Apple Juice 1L, and Lemon Juice 1L are proposed illustrative examples, not real company data. Partners and historical transactions will be created during Phase 2.
