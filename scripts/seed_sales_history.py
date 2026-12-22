"""Create six months of synthetic beverage sales in a dedicated Odoo assignment database.

Run this file from an Odoo shell only after selecting the intended database:
    exec(open(r'C:\odoo-custom-addons\scripts\seed_sales_history.py').read())
"""

from datetime import datetime, time

import pytz
from dateutil.relativedelta import relativedelta

from odoo import Command, fields


company = env.company
unit = env.ref("uom.product_uom_unit")
timezone = pytz.timezone(env.user.tz or "UTC")
today = fields.Date.context_today(env.user)
current_month = today.replace(day=1)
first_month = current_month - relativedelta(months=6)

partner_model = env["res.partner"]
partners = []
for partner_name in ("MTIE Forecast Demo Customer A", "MTIE Forecast Demo Customer B"):
    partner = partner_model.search([("name", "=", partner_name)], limit=1)
    if not partner:
        partner = partner_model.create(
            {
                "name": partner_name,
                "company_type": "company",
                "customer_rank": 1,
            }
        )
    partners.append(partner)

product_specs = (
    ("MTIE Demo Orange Juice 1L", 150.0, (10, 12, 14, 16, 18, 20)),
    ("MTIE Demo Apple Juice 1L", 130.0, (18, 16, 17, 19, 20, 22)),
    ("MTIE Demo Lemon Juice 1L", 110.0, (8, 9, 10, 10, 12, 13)),
)
product_model = env["product.template"]
products = []
for product_name, list_price, _quantities in product_specs:
    product = product_model.search(
        [("name", "=", product_name), ("company_id", "in", (False, company.id))],
        limit=1,
    )
    if not product:
        product = product_model.create(
            {
                "name": product_name,
                "detailed_type": "product",
                "sale_ok": True,
                "purchase_ok": True,
                "list_price": list_price,
                "uom_id": unit.id,
                "uom_po_id": unit.id,
            }
        )
    products.append(product.product_variant_id)

orders_created = 0
orders_updated = 0
sale_order_model = env["sale.order"]
for month_index in range(6):
    month_start = first_month + relativedelta(months=month_index)
    local_order_time = timezone.localize(
        datetime.combine(month_start.replace(day=10), time(hour=10)),
        is_dst=False,
    )
    order_time_utc = local_order_time.astimezone(pytz.UTC).replace(tzinfo=None)
    client_reference = "MTIE-FORECAST-DEMO-%s" % month_start.strftime("%Y-%m")
    existing_order = sale_order_model.search(
        [
            ("company_id", "=", company.id),
            ("client_order_ref", "=", client_reference),
        ],
        limit=1,
    )
    if existing_order:
        if existing_order.state not in ("sale", "done"):
            existing_order.action_confirm()
        existing_order.write({"date_order": fields.Datetime.to_string(order_time_utc)})
        orders_updated += 1
        continue

    partner = partners[month_index % len(partners)]
    pricelist = partner.with_company(company).property_product_pricelist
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
                        "product_uom_qty": quantities[month_index],
                        "price_unit": product_specs[product_index][1],
                    }
                )
                for product_index, (_name, _price, quantities) in enumerate(product_specs)
            ],
        }
    )
    order.action_confirm()
    order.write({"date_order": fields.Datetime.to_string(order_time_utc)})
    orders_created += 1

env.cr.commit()
print(
    "Created %s and updated %s confirmed sample orders for %s."
    % (orders_created, orders_updated, company.display_name)
)
