from odoo import api, fields, models
from odoo.exceptions import ValidationError

class ResPartner(models.Model):
    _inherit = "res.partner"

    is_pet_parent = fields.Boolean(string="Pet Parent")
    pet_ids = fields.One2many("pashumitra.pet", "owner_id", string="Pets")


class PashuMitraPet(models.Model):
    _name = "pashumitra.pet"
    _description = "Pet"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "name"

    name = fields.Char(required=True, tracking=True)
    owner_id = fields.Many2one("res.partner", string="Pet Parent",
                               required=True, tracking=True,
                               domain=[("is_pet_parent", "=", True)])
    species = fields.Selection([("dog", "Dog"), ("cat", "Cat"), ("other", "Other")],
                               required=True, default="dog", tracking=True)
    breed = fields.Char()
    date_of_birth = fields.Date()
    gender = fields.Selection([("male", "Male"), ("female", "Female"), ("unknown", "Unknown")])
    weight_kg = fields.Float(string="Weight (kg)")
    temperament = fields.Selection([("calm", "Calm"), ("anxious", "Anxious"),
                                    ("reactive", "Reactive"), ("unknown", "Unknown")],
                                   default="unknown")
    allergies = fields.Text()
    medical_notes = fields.Text()
    image = fields.Image(max_width=1024, max_height=1024)
    active = fields.Boolean(default=True)
    appointment_ids = fields.One2many("pashumitra.appointment", "pet_id")
    vaccination_ids = fields.One2many("pashumitra.vaccination", "pet_id")
    medical_record_ids = fields.One2many("pashumitra.medical.record", "pet_id")
    boarding_ids = fields.One2many("pashumitra.boarding", "pet_id")

    @api.constrains("weight_kg")
    def _check_weight(self):
        for pet in self:
            if pet.weight_kg < 0:
                raise ValidationError("Weight cannot be negative.")
