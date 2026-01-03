from odoo import models, fields, api

class ServiceDiagnosis(models.Model):
    _name = 'service.diagnosis'
    _description = 'Service Diagnosis'

    ticket_id = fields.Many2one('service.ticket', ondelete='cascade')

    diagnosis_note = fields.Text(required=True)

    service_charge = fields.Monetary()
    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id
    )

    product_line_ids = fields.One2many(
        'service.diagnosis.line', 'diagnosis_id'
    )
