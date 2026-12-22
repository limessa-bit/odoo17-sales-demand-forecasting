# 7–8 Minute Assignment Walkthrough

Use this as a speaking guide while recording Odoo and the BPMN model. Start with the BPMN file open, then show the running Odoo database. Keep the recording between five and ten minutes.

## 0:00–0:45 — State the goal

“This project integrates Odoo 17 Sales and Inventory to help a planner respond to demand and stock shortages. The custom module reads completed sales deliveries, compares three demand forecasting methods, measures their historical error, and calculates a replenishment recommendation. The recommendation remains subject to planner review.”

## 0:45–2:15 — Explain the BPMN collaboration

“The BPMN collaboration has two participants. The first is Sales and Order Fulfilment. A customer order is registered and confirmed, then Odoo Inventory is checked. The first exclusive gateway asks whether there is enough stock. If there is, the order is picked, packed, and delivered. If not, Sales sends a demand review request to the Inventory Replenishment Planning process.

“The second participant reads delivered sales history and current stock, calculates SMA, WMA, and SES forecasts, backtests them on shared target months, and calculates safety stock and the replenishment gap. A second gateway decides whether the gap is positive. The response crosses back to Sales in either case. A planner then approves replenishment or agrees on a backorder, substitute, or revised date. These message flows show how Sales and Inventory exchange the product, requested quantity, forecast, accuracy, and stock advice.”

## 2:15–3:00 — Show the Odoo integration

“Now I’m in Odoo 17 Community. The module depends on the standard Sales and Inventory apps. It appears under Sales, Reporting, Replenishment Planner. The screen reads confirmed sales orders with completed deliveries and uses Odoo’s product and stock records. I’ll recompute the report so it reflects the current database.”

Show the module menu, the filter settings, then the product summary list. Point to selected model, next-month demand, WAPE, projected stock, target stock, and suggested replenishment.

## 3:00–4:15 — Show seed history and compare models

“This demo uses three fictional stockable products, two fictional customers, and six delivered monthly sales orders. The seeded quantities are visible on each product detail. The module compares Simple Moving Average, Weighted Moving Average, and Simple Exponential Smoothing using the same three rolling one-month-ahead test periods. MAE is mean absolute error, RMSE penalizes larger errors more strongly, and WAPE expresses total absolute error relative to actual demand.”

Open one product row. Show **Six-Month Sales History**, then **Model Comparison**. Point to the three forecasts, their WAPE values, and the selected model’s MAE, RMSE, and WAPE.

## 4:15–5:45 — Verify one result aloud

“For the Pump Cartridge, the six monthly quantities are 12, 14, 13, 17, 18, and 20 units. The WMA uses the latest three months with weights of 20, 30, and 50 percent. So the next-month estimate is 0.20 times 17, plus 0.30 times 18, plus 0.50 times 20, which equals 18.80 units.

“The same model is backtested on three targets: actual demand of 17, 18, and 20. Its absolute errors are 3.90, 2.80, and 3.30 units. That gives an MAE of about 3.33 and a WAPE of 10 divided by 55, or 18.2 percent. The row also shows RMSE, which is about 3.36 units.”

Show **Stock Decision**. “With 15 days of lead time, a 30-day review period, six projected units, and a 95 percent service factor, safety stock is about 3.35 units. The target stock is about 31.55, so the suggested replenishment is about 25.55 units. This is a recommendation for a person to review; the module does not automatically create a purchase order.”

## 5:45–6:30 — Close with the integration outcome

“The assignment connects Sales demand with Inventory stock, exposes the calculation in the Odoo interface, and documents the request and response in BPMN. The model comparison makes the forecast accuracy visible, while the stock decision gives the planner a quantity to review. I’ve shown the process, source data, calculations, and result in the live Odoo screen.”

## Recording checklist

- Show the BPMN model, both participants, both gateways, and both message-flow directions.
- Show the Sales Reporting menu and the Replenishment Planner inside Odoo.
- Show six monthly demand values, all three model forecasts, and the accuracy metrics.
- Show the stock decision and explain that the replenishment quantity is a human-reviewed recommendation.
- Use the demo database only; keep credentials and private account details off screen.

