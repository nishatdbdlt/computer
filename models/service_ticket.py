from odoo import models, fields, api, _
from odoo.exceptions import UserError


class ServiceTicket(models.Model):
    _name = 'service.ticket'
    _description = 'Computer Service Ticket'
    _inherit = ['mail.thread', 'mail.activity.mixin']


    name = fields.Char(
        string='Ticket No',
        default='New',
        copy=False,
        readonly=True
    )

    customer_id = fields.Many2one(
        'res.partner',
        string='Customer',
        required=True
    )
    customer_Phone = fields.Char(
        string='Customer_phone',
        required=True
    )
    customer_Email = fields.Char(
        string='Customer_email',
        required=True
    )

    device_type = fields.Selection([
        ('laptop', 'Laptop'),
        ('desktop', 'Desktop')
    ], required=True)

    device_serial = fields.Char(string='Device Serial')

    state = fields.Selection([
        ('draft', 'New'),
        ('received', 'Received'),
        ('diagnosed', 'Diagnosed'),
        ('in_progress', 'In Progress'),
        ('done', 'Completed'),
        ('closed', 'Closed'),
    ], default='draft', tracking=True)

    # ✔ CORRECT RELATION
    diagnosis_ids = fields.One2many(
        'service.diagnosis',
        'ticket_id',
        string='Diagnosis'
    )

    invoice_id = fields.Many2one(
        'account.move',
        string='Invoice'
    )

    @api.model
    def create(self, vals):
        if vals.get('name', _('New')) == _('New'):
            vals['name'] = self.env['ir.sequence'].next_by_code('service.ticket') or _('New')
        return super(ServiceTicket, self).create(vals)


    def action_stock_and_purchase(self):
        PurchaseOrder = self.env['purchase.order']

        diagnosis = self.diagnosis_ids.sorted('id', reverse=True)[:1]
        if not diagnosis:
            raise UserError(_("Please do diagnosis first."))

        for line in diagnosis.product_line_ids:
            product = line.product_id

            if product.type != 'product':
                continue

            if product.qty_available < line.quantity:
                po = PurchaseOrder.create({
                    'partner_id': self.env.ref('base.res_partner_1').id,
                    'origin': self.name,
                    'order_line': [(0, 0, {
                        'product_id': product.id,
                        'product_qty': line.quantity,
                        'price_unit': product.standard_price,
                        'date_planned': fields.Datetime.now(),
                    })]
                })

                return {
                    'type': 'ir.actions.act_window',
                    'res_model': 'purchase.order',
                    'res_id': po.id,
                    'view_mode': 'form'
                }

        self.state = 'in_progress'


    def action_create_invoice(self):
        if self.invoice_id:
            raise UserError(_("Invoice already created."))

        diagnosis = self.diagnosis_ids.sorted('id', reverse=True)[:1]
        if not diagnosis:
            raise UserError(_("Please do diagnosis first."))

        invoice_lines = []

        # Service charge
        if diagnosis.service_charge:
            invoice_lines.append((0, 0, {
                'name': 'Service Charge',
                'quantity': 1,
                'price_unit': diagnosis.service_charge,
            }))

        # Parts
        for line in diagnosis.product_line_ids:
            invoice_lines.append((0, 0, {
                'product_id': line.product_id.id,
                'quantity': line.quantity,
                'price_unit': line.product_id.lst_price,
            }))

        invoice = self.env['account.move'].create({
            'move_type': 'out_invoice',
            'partner_id': self.customer_id.id,
            'invoice_line_ids': invoice_lines,
        })

        self.invoice_id = invoice.id

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'res_id': invoice.id,
            'view_mode': 'form'
        }


    def action_close_ticket(self):
        if not self.invoice_id:
            raise UserError(_("Please create invoice before closing ticket."))

        if self.invoice_id.payment_state != 'paid':
            raise UserError(_("Invoice is not paid."))

        self.state = 'closed'
