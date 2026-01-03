from odoo import models, fields, api


class ServiceDeviceComponent(models.Model):
    _name = 'service.device.component'
    _description = 'Device Components at Receive Time'

    ticket_id = fields.Many2one('service.ticket', ondelete='cascade')
    component_type = fields.Selection([
        ('ram', 'RAM'),
        ('ssd', 'SSD'),
        ('hdd', 'HDD'),
        ('battery', 'Battery'),
        ('adapter', 'Adapter')
    ], required=True)

    brand = fields.Char()
    capacity = fields.Char()
    serial_number = fields.Char()
    condition_note = fields.Text()
