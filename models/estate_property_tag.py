from odoo import fields, models


class EstatePropertyTag(models.Model):
    _name = "estate.property.tag"
    _description = "Estate Properties Tag"
    _order = "name asc"

    name = fields.Char('Property Tag', required=True)
    color = fields.Integer('Color')

    _sql_constraints = [
        ('name_uniq', 'unique(name)',
         'A tag with the same name already exists !')

    ]