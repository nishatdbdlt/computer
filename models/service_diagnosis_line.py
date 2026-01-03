from odoo import models, fields

class ServiceDiagnosisLine(models.Model):
    _name = 'service.diagnosis.line'
    _description = 'Service Diagnosis Line'

    diagnosis_id = fields.Many2one(
        'service.diagnosis',
        string='Diagnosis',
        ondelete='cascade',
        required=True
    )

    product_id = fields.Many2one(
        'product.product',
        string='Product',
        required=True
    )

    quantity = fields.Float(
        string='Quantity',
        default=1
    )
