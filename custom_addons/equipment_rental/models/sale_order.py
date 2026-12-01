from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class SaleOrder(models.Model):
    _inherit = "sale.order"

    rental_ids = fields.One2many(
        comodel_name="equipment.rental",
        inverse_name="sale_order_id",
        string="Equipment Rentals",
    )
    rental_count = fields.Integer(
        string="Rental Count",
        compute="_compute_rental_count",
    )

    @api.depends("rental_ids")
    def _compute_rental_count(self):
        for order in self:
            order.rental_count = len(order.rental_ids)

    @api.constrains("partner_id", "company_id")
    def _check_linked_rental_consistency(self):
        for order in self:
            inconsistent_rentals = order.sudo().rental_ids.filtered(
                lambda rental: (
                    rental.customer_id != order.partner_id
                    or rental.company_id != order.company_id
                )
            )
            if inconsistent_rentals:
                raise ValidationError(
                    _(
                        "You cannot change the quotation customer or company "
                        "while it has rentals linked to the previous values."
                    )
                )

    def action_view_rentals(self):
        self.ensure_one()
        action = self.env.ref(
            "equipment_rental.action_equipment_rental"
        ).read()[0]
        action["domain"] = [("sale_order_id", "=", self.id)]
        action["context"] = {
            "default_sale_order_id": self.id,
            "default_customer_id": self.partner_id.id,
            "default_company_id": self.company_id.id,
        }
        return action
