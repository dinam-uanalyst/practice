from odoo import api, fields, models
from odoo.exceptions import AccessError, UserError

class LabOrder(models.Model):
    _name = 'lab.sale.order'
    _description = 'Lab Sales Order'
    _check_company_auto = True
    name = fields.Char(required=True)
    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company)
    user_id = fields.Many2one('res.users', required=True, default=lambda self: self.env.user)
    team = fields.Selection([('a', 'Team A'), ('b', 'Team B'), ('c', 'Team C')], required=True, default='a')
    manager_id = fields.Many2one('res.users', string='Team Manager')
    customer_name = fields.Char(string='Customer', required=True)
    amount_total = fields.Float()
    cost_price = fields.Float(groups='sales_security_lab.group_lab_manager')
    profit_margin = fields.Float(compute='_compute_margin', groups='sales_security_lab.group_lab_manager')
    is_confidential = fields.Boolean()
    state = fields.Selection([('draft','Draft'),('submitted','Submitted'),('approved','Approved')], default='draft', required=True)

    @api.depends('amount_total','cost_price')
    def _compute_margin(self):
        for rec in self:
            rec.profit_margin = rec.amount_total - rec.cost_price

    def action_submit(self):
        if any(r.state != 'draft' for r in self):
            raise UserError('Only draft orders can be submitted.')
        self.write({'state':'submitted'})

    def action_approve(self):
        if not self.env.user.has_group('sales_security_lab.group_lab_manager'):
            raise AccessError('Only managers can approve.')
        if any(r.state != 'submitted' for r in self):
            raise UserError('Only submitted orders can be approved.')
        self.write({'state':'approved'})


