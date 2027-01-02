from odoo import api, fields, models
from odoo.exceptions import ValidationError

class PashuMitraAppointment(models.Model):
    _name = "pashumitra.appointment"
    _description = "Clinic Appointment"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "start_datetime desc"

    name = fields.Char(default="New", required=True, copy=False, readonly=True)
    pet_id = fields.Many2one("pashumitra.pet", required=True, tracking=True)
    owner_id = fields.Many2one(related="pet_id.owner_id", store=True)
    service_type = fields.Selection([
        ("vet", "Veterinary Consultation"), ("grooming", "Grooming")
    ], required=True, default="vet", tracking=True)
    staff_name = fields.Char(string="Assigned Vet / Groomer")
    room_name = fields.Char(string="Room / Grooming Bay")
    start_datetime = fields.Datetime(required=True, tracking=True)
    duration_minutes = fields.Integer(default=20, required=True)
    state = fields.Selection([
        ("draft", "Requested"), ("confirmed", "Confirmed"),
        ("done", "Done"), ("cancelled", "Cancelled")
    ], default="draft", tracking=True)
    notes = fields.Text()

    @api.constrains("start_datetime", "duration_minutes", "staff_name", "room_name", "state")
    def _check_overlaps(self):
        for rec in self:
            if not rec.start_datetime or rec.duration_minutes <= 0 or rec.state == "cancelled":
                continue
            end = fields.Datetime.add(rec.start_datetime, minutes=rec.duration_minutes)
            domain = [
                ("id", "!=", rec.id), ("state", "!=", "cancelled"),
                ("start_datetime", "<", end),
            ]
            others = self.search(domain)
            for other in others:
                other_end = fields.Datetime.add(other.start_datetime, minutes=other.duration_minutes)
                overlaps = rec.start_datetime < other_end and other.start_datetime < end
                if overlaps and rec.staff_name and rec.staff_name == other.staff_name:
                    raise ValidationError("This staff member already has an overlapping appointment.")
                if overlaps and rec.room_name and rec.room_name == other.room_name:
                    raise ValidationError("This room / grooming bay is already booked.")


class PashuMitraMedicalRecord(models.Model):
    _name = "pashumitra.medical.record"
    _description = "Pet Medical Record"
    _inherit = ["mail.thread"]
    _order = "visit_date desc"

    pet_id = fields.Many2one("pashumitra.pet", required=True)
    visit_date = fields.Datetime(default=fields.Datetime.now, required=True)
    veterinarian = fields.Char()
    weight_kg = fields.Float()
    symptoms = fields.Text()
    diagnosis = fields.Text()
    treatment = fields.Text()
    prescription = fields.Text()
    followup_date = fields.Date()


class PashuMitraVaccination(models.Model):
    _name = "pashumitra.vaccination"
    _description = "Pet Vaccination"
    _inherit = ["mail.thread"]
    _order = "due_date"

    pet_id = fields.Many2one("pashumitra.pet", required=True)
    vaccine_name = fields.Char(required=True)
    vaccination_date = fields.Date()
    due_date = fields.Date()
    certificate = fields.Binary(attachment=True)
    certificate_filename = fields.Char()
    state = fields.Selection([
        ("upcoming", "Upcoming"), ("done", "Completed"), ("overdue", "Overdue")
    ], compute="_compute_state", store=True)

    @api.depends("due_date", "vaccination_date")
    def _compute_state(self):
        today = fields.Date.today()
        for rec in self:
            if rec.vaccination_date and (not rec.due_date or rec.due_date >= today):
                rec.state = "done"
            elif rec.due_date and rec.due_date < today:
                rec.state = "overdue"
            else:
                rec.state = "upcoming"


class PashuMitraKennel(models.Model):
    _name = "pashumitra.kennel"
    _description = "Boarding Kennel"

    name = fields.Char(required=True)
    species = fields.Selection([("dog", "Dog"), ("cat", "Cat")], required=True)
    active = fields.Boolean(default=True)


class PashuMitraBoarding(models.Model):
    _name = "pashumitra.boarding"
    _description = "Pet Boarding Reservation"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "checkin desc"

    name = fields.Char(default="New", required=True, copy=False, readonly=True)
    pet_id = fields.Many2one("pashumitra.pet", required=True)
    kennel_id = fields.Many2one("pashumitra.kennel", required=True)
    checkin = fields.Date(required=True)
    checkout = fields.Date(required=True)
    special_diet = fields.Text()
    medication_instructions = fields.Text()
    advance_amount = fields.Monetary(currency_field="currency_id")
    total_amount = fields.Monetary(currency_field="currency_id", compute="_compute_total", store=True)
    currency_id = fields.Many2one("res.currency", default=lambda self: self.env.company.currency_id)
    state = fields.Selection([
        ("reserved", "Reserved"), ("checked_in", "Checked In"),
        ("checked_out", "Checked Out"), ("cancelled", "Cancelled")
    ], default="reserved", tracking=True)
    care_log_ids = fields.One2many("pashumitra.care.log", "boarding_id")

    @api.depends("checkin", "checkout")
    def _compute_total(self):
        for rec in self:
            nights = (rec.checkout - rec.checkin).days if rec.checkin and rec.checkout else 0
            rec.total_amount = max(nights, 0) * 900

    @api.constrains("checkin", "checkout", "kennel_id", "state")
    def _check_kennel_dates(self):
        for rec in self:
            if rec.checkin and rec.checkout and rec.checkout <= rec.checkin:
                raise ValidationError("Check-out date must be after check-in date.")
            if not rec.kennel_id or rec.state == "cancelled":
                continue
            conflicts = self.search([
                ("id", "!=", rec.id), ("kennel_id", "=", rec.kennel_id.id),
                ("state", "not in", ["cancelled", "checked_out"]),
                ("checkin", "<", rec.checkout), ("checkout", ">", rec.checkin)
            ])
            if conflicts:
                raise ValidationError("This kennel is already reserved for part of these dates.")
            if rec.kennel_id.species != rec.pet_id.species and rec.pet_id.species in ("dog", "cat"):
                raise ValidationError("Kennel species must match the pet species.")


class PashuMitraCareLog(models.Model):
    _name = "pashumitra.care.log"
    _description = "Boarding Daily Care Log"
    _order = "care_date desc"

    boarding_id = fields.Many2one("pashumitra.boarding", required=True, ondelete="cascade")
    care_date = fields.Date(default=fields.Date.today, required=True)
    feeding_done = fields.Boolean()
    walking_done = fields.Boolean()
    medication_done = fields.Boolean()
    photo = fields.Image()
    notes = fields.Text()
