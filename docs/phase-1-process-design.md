# Phase 1 — Integrated BPMN 2.0 Design

**Final diagram:** `bpmn/integrated_sales_forecasting.bpmn`  
**Scenario:** Odoo 17 Sales and Inventory with demand-forecast decision support

## Main process: Sales and Inventory Operations

1. Receive a customer order and confirm it in Odoo Sales.
2. Check available product stock in Odoo Inventory.
3. Use an exclusive gateway to check whether available stock covers the requested quantity.
   - **Yes:** reserve, prepare, and deliver the products.
   - **No:** send a forecast request and wait for the supporting process response.
4. Review the forecast and projected-stock gap, then decide whether to replenish.
5. If replenishment is approved, arrange and receive stock manually, recheck inventory, and fulfil the order. Otherwise, record an alternative fulfilment plan.

## Supporting process: Demand Forecasting

1. Receive the request.
2. Read six complete months of confirmed sales and current Inventory quantities.
3. Aggregate sales by product and month and convert quantities to each product's default unit.
4. Calculate Moving Average (MA), Weighted Moving Average (WMA), and Simple Exponential Smoothing (SES).
5. Backtest each method on the same one-month-ahead target periods using MAE and MAPE.
6. Let the planner select the method and review its accuracy.
7. Compare the selected forecast with projected stock and calculate the positive replenishment gap.
8. Return the forecast and inventory recommendation.

## Message exchanges

- **Request:** product, requested quantity, and planning context.
- **Response:** forecast month and quantity, selected method, MAE, MAPE, available stock, projected stock, and replenishment gap.

The two BPMN participants are connected by a request message flow and a forecast-response message flow. Sequence flows stay inside their own process. The stock-sufficiency gateway is the main operational decision point.

## Alignment with the add-on

The add-on implements the six-month sales and stock reads, three forecast calculations, shared rolling backtest, selected-method forecast, and stock-gap calculation. The planner selection is manual. The add-on does not create purchase or manufacturing orders; the BPMN shows those as manual steps outside the add-on.

