from odoo import fields, models, api
from odoo.exceptions import UserError , ValidationError

class InheritedUser(models.Model):
    
    _inherit = "res.users"
    

    property_ids=fields.One2many("estate.property","salesman",string="Properties")