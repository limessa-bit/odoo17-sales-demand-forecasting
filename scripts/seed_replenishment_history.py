r"""Seed six monthly Sales orders and completed deliveries for the demo database.

Run from an Odoo shell in the dedicated assignment database:
    exec(open(r"C:/path/to/odoo17-sales-demand-forecasting/scripts/seed_replenishment_history.py", encoding="utf-8").read())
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
    ("MTIE RPL Pump Cartridge", 220.0, (12, 14, 13, 17, 18, 20), 6.0),
    ("MTIE RPL Filter Pack", 180.0, (20, 18, 22, 19, 23, 25), 10.0),
    ("MTIE RPL Valve Kit", 95.0, (6, 8, 10, 9, 12, 14), 4.0),
)

references = [
    "MTIE-REPLENISH-%s" % (first_month + relativedelta(months=index)).strftime("%Y-%m")
    for index in range(6)
]
existing = env["sale.order"].search(
    [("company_id", "=", company.id), ("client_order_ref", "in", references)]
)
if existing:
    completed = len(existing) == 6 and all(
        order.state in ("sale", "done")
        and bool(
            order.picking_ids.filtered(
                lambda picking: picking.picking_type_id.code == "outgoing"
            )
        )
        and all(
            picking.state == "done"
            for picking in order.picking_ids.filtered(
                lambda picking: picking.picking_type_id.code == "outgoing"
            )
        )
        for order in existing
    )
    if not completed:
        raise RuntimeError(
            "A partial replenishment sample already exists. Finish its deliveries or use a fresh demo database."
        )
    print("The six replenishment sample orders are already seeded and delivered.")
else:
    partner_names = ("MTIE RPL Customer North", "MTIE RPL Customer South")
    partners = []
    for name in partner_names:
        partner = env["res.partner"].search(
            [("name", "=", name), ("company_id", "in", (False, company.id))],
            limit=1,
        )
        if not partner:
            partner = env["res.partner"].create(
                {"name": name, "company_type": "company", "customer_rank": 1}
            )
        partners.append(partner)

    products = []
    for name, price, _monthly, _closing in product_specs:
        product = env["product.template"].search(
            [("name", "=", name), ("company_id", "in", (False, company.id))],
            limit=1,
        )
        values = {
            "name": name,
            "detailed_type": "product",
            "sale_ok": True,
            "purchase_ok": True,
            "list_price": price,
            "uom_id": unit.id,
            "uom_po_id": unit.id,
        }
        if product:
            product.write(values)
        else:
            product = env["product.template"].create(values)
        products.append(product.product_variant_id)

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

    created = 0
    for month_index in range(6):
        month_start = first_month + relativedelta(months=month_index)
        local_time = timezone.localize(
            datetime.combine(month_start.replace(day=10), time(hour=10)),
            is_dst=False,
        )
        order_time = local_time.astimezone(pytz.UTC).replace(tzinfo=None)
        partner = partners[month_index % len(partners)]
        order = env["sale.order"].create(
            {
                "partner_id": partner.id,
                "company_id": company.id,
                "pricelist_id": partner.with_company(company).property_product_pricelist.id,
                "date_order": fields.Datetime.to_string(order_time),
                "client_order_ref": references[month_index],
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
        order.write({"date_order": fields.Datetime.to_string(order_time)})
        outgoing = order.picking_ids.filtered(
            lambda picking: picking.picking_type_id.code == "outgoing"
            and picking.state not in ("done", "cancel")
        )
        if not outgoing:
            raise RuntimeError("No outgoing delivery was created for %s." % order.name)
        for picking in outgoing:
            picking.action_assign()
            result = picking.button_validate()
            if isinstance(result, dict) and result.get("res_model") == "stock.immediate.transfer":
                wizard = env[result["res_model"]].with_context(
                    result.get("context", {})
                ).create({"pick_ids": [Command.set(picking.ids)]})
                wizard.process()
            if picking.state != "done":
                raise RuntimeError("Sample delivery %s did not complete." % picking.name)
        created += 1

    env.cr.commit()
    print(
        "Created %s delivered monthly orders for three stockable products and two customers."
        % created
    )

