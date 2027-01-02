from odoo import models, fields, api
from datetime import date, timedelta
from calendar import monthrange


class PashuMitraDashboard(models.TransientModel):
    _name = 'pashumitra.dashboard'
    _description = 'PashuMitra Dashboard'

    total_pets = fields.Integer(
        string="Total Pets",
        compute="_compute_dashboard"
    )

    today_appointments = fields.Integer(
        string="Today's Appointments",
        compute="_compute_dashboard"
    )

    upcoming_vaccinations = fields.Integer(
        string="Upcoming Vaccinations",
        compute="_compute_dashboard"
    )

    active_boarding = fields.Integer(
        string="Active Boarding",
        compute="_compute_dashboard"
    )

    monthly_revenue = fields.Monetary(
        string="Monthly Revenue",
        currency_field="currency_id",
        compute="_compute_dashboard"
    )

    low_stock = fields.Integer(
        string="Low Stock Products",
        compute="_compute_dashboard"
    )

    currency_id = fields.Many2one(
        'res.currency',
        default=lambda self: self.env.company.currency_id
    )

    @api.depends()
    def _compute_dashboard(self):
        today = fields.Date.context_today(self)
        tomorrow = today + timedelta(days=1)

        month_start = today.replace(day=1)
        month_end = today.replace(
            day=monthrange(today.year, today.month)[1]
        )

        for record in self:

            # Total Pets
            record.total_pets = self.env[
                'pashumitra.pet'
            ].search_count([])

            # Today's Appointments
            appointment_model = self.env[
                'pashumitra.appointment'
            ]

            appointment_date = next(
                (f for f in [
                    'appointment_date',
                    'date',
                    'appointment_datetime'
                ] if f in appointment_model._fields),
                False
            )

            if appointment_date:
                record.today_appointments = appointment_model.search_count([
                    (appointment_date, '>=', today),
                    (appointment_date, '<', tomorrow)
                ])
            else:
                record.today_appointments = 0

            # Upcoming Vaccinations
            vaccination_model = self.env[
                'pashumitra.vaccination'
            ]

            vaccine_date = next(
                (f for f in [
                    'next_due_date',
                    'due_date',
                    'vaccination_date',
                    'date'
                ] if f in vaccination_model._fields),
                False
            )

            if vaccine_date:
                record.upcoming_vaccinations = vaccination_model.search_count([
                    (vaccine_date, '>=', today)
                ])
            else:
                record.upcoming_vaccinations = 0

            # Active Boarding
            boarding_model = self.env[
                'pashumitra.boarding'
            ]

            boarding_state = next(
                (f for f in ['state', 'status']
                 if f in boarding_model._fields),
                False
            )

            if boarding_state:
                record.active_boarding = boarding_model.search_count([
                    (boarding_state, 'in', [
                        'active',
                        'confirmed',
                        'ongoing'
                    ])
                ])
            else:
                record.active_boarding = 0

            # Monthly Revenue
            invoices = self.env['account.move'].search([
                ('move_type', '=', 'out_invoice'),
                ('state', '=', 'posted'),
                ('invoice_date', '>=', month_start),
                ('invoice_date', '<=', month_end)
            ])

            record.monthly_revenue = sum(
                invoices.mapped('amount_total')
            )

            # Low Stock Products
            products = self.env['product.product'].search([
                ('qty_available', '<=', 5),
                ('type', '!=', 'service')
            ])

            record.low_stock = len(products)

    def action_refresh(self):
        self.invalidate_recordset()
        return {
            'type': 'ir.actions.client',
            'tag': 'reload',
        }

    def action_open_dashboard(self):
        dashboard = self.create({})
        return {
            'type': 'ir.actions.act_window',
            'name': 'PashuMitra Dashboard',
            'res_model': 'pashumitra.dashboard',
            'view_mode': 'form',
            'res_id': dashboard.id,
            'target': 'current',
        }
