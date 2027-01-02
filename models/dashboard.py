from odoo import models, fields, api
from datetime import date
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

    def _get_model(self, candidates):
        for name in candidates:
            if name in self.env.registry.models:
                return self.env[name]
        return None

    def _get_field(self, model, candidates):
        if not model:
            return None

        for name in candidates:
            if name in model._fields:
                return name
        return None

    def _count_records(self, model, domain=None):
        if not model:
            return 0
        try:
            return model.search_count(domain or [])
        except Exception:
            return 0

    @api.depends()
    def _compute_dashboard(self):
        today = date.today()
        month_start = today.replace(day=1)
        month_end = today.replace(
            day=monthrange(today.year, today.month)[1]
        )

        for record in self:

            # TOTAL PETS
            pet_model = self._get_model([
                'pashumitra.pet',
            ])

            record.total_pets = self._count_records(pet_model)

            # TODAY'S APPOINTMENTS
            appointment_model = self._get_model([
                'pashumitra.appointment',
            ])

            appointment_date = self._get_field(
                appointment_model,
                ['appointment_date', 'date', 'appointment_datetime']
            )

            if appointment_model and appointment_date:
                record.today_appointments = self._count_records(
                    appointment_model,
                    [
                        (appointment_date, '>=', fields.Date.to_string(today)),
                        (appointment_date, '<', fields.Date.to_string(
                            date.fromordinal(today.toordinal() + 1)
                        ))
                    ]
                )
            else:
                record.today_appointments = 0

            # UPCOMING VACCINATIONS
            vaccination_model = self._get_model([
                'pashumitra.vaccination',
            ])

            vaccine_date = self._get_field(
                vaccination_model,
                ['next_due_date', 'due_date', 'vaccination_date', 'date']
            )

            if vaccination_model and vaccine_date:
                record.upcoming_vaccinations = self._count_records(
                    vaccination_model,
                    [
                        (vaccine_date, '>=', fields.Date.to_string(today))
                    ]
                )
            else:
                record.upcoming_vaccinations = 0

            # ACTIVE BOARDING
            boarding_model = self._get_model([
                'pashumitra.boarding',
            ])

            boarding_state = self._get_field(
                boarding_model,
                ['state', 'status']
            )

            if boarding_model and boarding_state:
                record.active_boarding = self._count_records(
                    boarding_model,
                    [
                        (boarding_state, 'in', ['active', 'confirmed', 'ongoing'])
                    ]
                )
            else:
                record.active_boarding = 0

            # MONTHLY REVENUE - POSTED CUSTOMER INVOICES
            invoice_model = self.env['account.move']

            invoices = invoice_model.search([
                ('move_type', 'in', ['out_invoice', 'out_receipt']),
                ('state', '=', 'posted'),
                ('invoice_date', '>=', fields.Date.to_string(month_start)),
                ('invoice_date', '<=', fields.Date.to_string(month_end)),
            ])

            record.monthly_revenue = sum(
                invoices.mapped('amount_total')
            )

            # LOW STOCK PRODUCTS
            product_model = self.env['product.product']

            domain = [('qty_available', '<=', 5)]

            if 'type' in product_model._fields:
                domain.append(('type', '!=', 'service'))

            record.low_stock = self._count_records(
                product_model,
                domain
            )

    def action_refresh(self):
        self._compute_dashboard()
        return {
            'type': 'ir.actions.act_window',
            'name': 'PashuMitra Dashboard',
            'res_model': 'pashumitra.dashboard',
            'view_mode': 'form',
            'res_id': self.id,
            'target': 'current',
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