from odoo import fields, models, api


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Estate Properties Type"
    _order = "sequence asc, name asc"
    

    name = fields.Char('Property Type', required=True)
    properties_ids = fields.One2many("estate.property", "property_type_id", string = "Properties related to type")
    sequence = fields.Integer('Sequence', default=1, help="Used to order types. Lower will appear on top.")
    offer_ids = fields.One2many("estate.property.offer", "property_type_id", string = "Offers related to type")
    offer_count = fields.Integer('Number of related offers',compute="_compute_offer_count")

    _sql_constraints = [
        ('name_uniq', 'unique(name)',
         'A property type with the same name already exists !')

    ]

    @api.depends ("offer_ids")
    def _compute_offer_count(self):
        for record in self:
            record.offer_count = len(record.offer_ids.mapped('price'))
           