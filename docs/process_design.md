# BPMN Process Design

## Main process — Sales and Order Fulfilment

1. Register and confirm a customer order in Odoo Sales.
2. Check available and projected stock in Odoo Inventory.
3. Use the exclusive gateway **Enough stock to fulfil?**.
4. If yes, reserve, pick, pack, and deliver the order.
5. If no, send a product demand review request to Inventory Replenishment Planning and wait for its response.
6. Review the forecast, backtest accuracy, and stock recommendation. If replenishment is approved, arrange and receive stock before fulfilling. Otherwise, offer a backorder, substitute, or revised date.

## Supporting process — Inventory Replenishment Planning

1. Receive the planning request.
2. Read six completed months of delivered Sales quantities and current Inventory quantities.
3. Calculate SMA, WMA, and SES forecasts.
4. Backtest each model on the same one-month-ahead target months using MAE, RMSE, and WAPE.
5. Calculate safety stock, target stock, and suggested replenishment.
6. Return the forecast and inventory advice, including when no replenishment is needed.

## Message exchange

- **Request:** product, requested quantity, and planning period.
- **Response:** forecast method and quantity, model accuracy, projected stock, target stock, safety stock, and suggested replenishment.

Sequence flows remain inside their own BPMN process. The collaboration has three concrete message flows: one request and two alternative responses (replenishment required or not required). The BPMN names the two message types and shows explicit stock and replenishment decisions. Planner approval is manual; the add-on does not automatically place a purchase or manufacturing order.

