r"""Seed a small, repeatable beverage sales and inventory history.

Run from an Odoo shell in the dedicated assignment database only:
    exec(open(r'C:\odoo-custom-addons\scripts\seed_sales_history.py').read())

The script creates six confirmed and delivered monthly orders. Opening stock is
set to the historical demand plus a small closing balance, so the forecasting
wizard can show a real replenishment gap without leaving old deliveries open.
"""

from datetime import datetime, time

import pytz
from dateutil.relativedelta import relativedelta

from odoo import Command, fields


company = env.company
warehouse = env["stock.warehouse"].search([("company_id", "=", company.id)], limit=1)
if not warehouse or not warehouse.lot_stock_id:
    raise RuntimeError("Install Odoo Inventory and configure a warehouse first.")

unit = env.ref("uom.product_uom_unit")
timezone = pytz.timezone(env.user.tz or "UTC")
today = fields.Date.context_today(env.user)
current_month = today.replace(day=1)
first_month = current_month - relativedelta(months=6)

product_specs = (
    ("MTIE Demo Orange Juice 1L", 150.0, (10, 12, 14, 16, 18, 20), 10.0),
    ("MTIE Demo Apple Juice 1L", 130.0, (18, 16, 17, 19, 20, 22), 8.0),
    ("MTIE Demo Lemon Juice 1L", 110.0, (8, 9, 10, 10, 12, 13), 8.0),
)

sale_order_model = env["sale.order"]
client_references = [
    "MTIE-DEMAND-FORECAST-%s" % (first_month + relativedelta(months=i)).strftime("%Y-%m")
    for i in range(6)
]
existing_orders = sale_order_model.search(
    [
        ("company_id", "=", company.id),
        ("client_order_ref", "in", client_references),
    ]
)

if existing_orders:
    completed_sample = len(existing_orders) == 6 and all(
        order.state in ("sale", "done")
        and all(
            picking.state == "done"
            for picking in order.picking_ids.filtered(
                lambda record: record.picking_type_id.code == "outgoing"
            )
        )
        and bool(
            order.picking_ids.filtered(
                lambda record: record.picking_type_id.code == "outgoing"
            )
        )
        for order in existing_orders
    )
    if not completed_sample:
        raise RuntimeError(
            "A partial sample already exists. Use a fresh assignment database or "
            "finish the existing sample deliveries before seeding again."
        )
    print("The six sample orders are already seeded and delivered for %s." % company.display_name)
else:
    partner_model = env["res.partner"]
    partners = []
    for partner_name in (
        "MTIE Beverage Demo Customer A",
        "MTIE Beverage Demo Customer B",
    ):
        partner = partner_model.search(
            [("name", "=", partner_name), ("company_id", "in", (False, company.id))],
            limit=1,
        )
        if not partner:
            partner = partner_model.create(
                {
                    "name": partner_name,
                    "company_type": "company",
                    "customer_rank": 1,
                }
            )
        partners.append(partner)

    product_model = env["product.template"]
    products = []
    for product_name, list_price, _quantities, _closing_stock in product_specs:
        product = product_model.search(
            [("name", "=", product_name), ("company_id", "in", (False, company.id))],
            limit=1,
        )
        values = {
            "name": product_name,
            "detailed_type": "product",
            "sale_ok": True,
            "purchase_ok": True,
            "list_price": list_price,
            "uom_id": unit.id,
            "uom_po_id": unit.id,
        }
        if product:
            product.write(values)
        else:
            product = product_model.create(values)
        products.append(product.product_variant_id)

    # Add enough opening stock to complete the historical orders and leave a
    # low closing balance that demonstrates the forecast gap in the wizard.
    quant_model = env["stock.quant"].with_context(inventory_mode=True)
    for product, spec in zip(products, product_specs):
        _name, _price, monthly_quantities, closing_stock = spec
        opening_stock = sum(monthly_quantities) + closing_stock
        quant = quant_model.search(
            [
                ("product_id", "=", product.id),
                ("location_id", "=", warehouse.lot_stock_id.id),
                ("lot_id", "=", False),
                ("package_id", "=", False),
                ("owner_id", "=", False),
            ],
            limit=1,
        )
        if quant:
            quant.write({"inventory_quantity": opening_stock})
        else:
            quant = quant_model.create(
                {
                    "product_id": product.id,
                    "location_id": warehouse.lot_stock_id.id,
                    "inventory_quantity": opening_stock,
                }
            )
        quant.action_apply_inventory()

    orders_created = 0
    for month_index in range(6):
        month_start = first_month + relativedelta(months=month_index)
        local_order_time = timezone.localize(
            datetime.combine(month_start.replace(day=10), time(hour=10)),
            is_dst=False,
        )
        order_time_utc = local_order_time.astimezone(pytz.UTC).replace(tzinfo=None)
        partner = partners[month_index % len(partners)]
        pricelist = partner.with_company(company).property_product_pricelist
        client_reference = client_references[month_index]
        order = sale_order_model.create(
            {
                "partner_id": partner.id,
                "company_id": company.id,
                "pricelist_id": pricelist.id,
                "date_order": fields.Datetime.to_string(order_time_utc),
                "client_order_ref": client_reference,
                "order_line": [
                    Command.create(
                        {
                            "product_id": products[product_index].id,
                            "product_uom": unit.id,
                            "product_uom_qty": monthly_quantities[month_index],
                            "price_unit": product_specs[product_index][1],
                        }
                    )
                    for product_index, (_name, _price, monthly_quantities, _closing) in enumerate(product_specs)
                ],
            }
        )
        order.action_confirm()
        order.write({"date_order": fields.Datetime.to_string(order_time_utc)})

        outgoing_pickings = order.picking_ids.filtered(
            lambda picking: picking.picking_type_id.code == "outgoing"
            and picking.state not in ("done", "cancel")
        )
        for picking in outgoing_pickings:
            picking.action_assign()
            result = picking.button_validate()
            if isinstance(result, dict) and result.get("res_model") == "stock.immediate.transfer":
                wizard = env[result["res_model"]].with_context(
                    result.get("context", {})
                ).create({"pick_ids": [Command.set(picking.ids)]})
                wizard.process()
            if picking.state != "done":
                raise RuntimeError(
                    "Sample delivery %s did not complete. Check stock reservations before continuing."
                    % picking.name
                )
        if not outgoing_pickings:
            raise RuntimeError("No outgoing delivery was created for %s." % order.name)
        orders_created += 1

    env.cr.commit()
    print(
        "Created and delivered %s historical sales orders for %s, with three products and two customers."
        % (orders_created, company.display_name)
    )

