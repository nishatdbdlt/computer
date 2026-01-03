from odoo import models, fields, api

class ServiceWarranty(models.Model):
    _name = 'service.warranty'

    ticket_id = fields.Many2one('service.ticket')
    product_id = fields.Many2one('product.product')
    serial_number = fields.Char()

    warranty_period = fields.Selection([
        ('7', '7 Days'),
        ('30', '1 Month'),
        ('90', '3 Months')
    ])

    warranty_end = fields.Date(compute='_compute_end')

    @api.depends('warranty_period')
    def _compute_end(self):
        for rec in self:
            rec.warranty_end = fields.Date.today()
