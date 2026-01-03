from odoo import models, fields

class MarkOneMembershipType(models.Model):
    _name = 'membership.type'
    _description = 'Mark One Membership Type'
    _rec_name = 'name'

    name = fields.Char(string='Membership Type', required=True)
    registration_fee = fields.Float(string='Registration Fee', required=True)
    monthly_subscription = fields.Float(string='Monthly Subscription', required=True)
    active = fields.Boolean(default=True)
