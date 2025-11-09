from odoo import fields, models, api
from datetime import date
from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError , ValidationError
from odoo.tools.float_utils import float_compare
from odoo.tools.float_utils import float_is_zero

class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Properties in Store"
    _order = "id desc"
    

    name = fields.Char('Property Name', required=True)
    description = fields.Text('Property Description', help="Briefly decribe property...")
    postcode = fields.Char('Postcode', required=True)
    date_availability = fields.Date('Date Available', required=True, copy=False, default=date.today()+relativedelta(months=3))
    expected_price = fields.Float('Expected Price')
    selling_price = fields.Float('Sellling Price', readonly=True, copy=False)
    bedrooms = fields.Integer('Bedrooms Number', required=True, default=2)
    living_area = fields.Integer('Living Area (sqm)', required=True)
    facades = fields.Integer('Facades Number', required=True)
    garage = fields.Boolean('Garage', required=True)
    garden = fields.Boolean('Garden', required=True)
    garden_area = fields.Integer('Garden Area (sqm)')
    garden_orientation = fields.Selection(string='Garden Orientation', selection=[('north', 'North'), ('east', 'East'), ('south', 'South'), ('west', 'West')])
    active = fields.Boolean('Active', default=True)
    state = fields.Selection(string='Status', selection=[('new', 'New'), ('offer_received', 'Offer Received'), ('offer_accepted', 'Offer Accepted'), ('sold', 'Sold'), ('canceled', 'Canceled')], default='new', required=True, copy=False)
    property_type_id = fields.Many2one("estate.property.type", string = 'Property Type')
    salesman = fields.Many2one("res.users", string = 'Salesman', default = lambda self: self.env.user)
    buyer = fields.Many2one("res.partner", string = 'Buyer', copy = False)
    tag_ids = fields.Many2many("estate.property.tag", string = 'Tags')
    offer_ids = fields.One2many("estate.property.offer", "property_id", string = "Offers")
    total_area = fields.Integer('Total Area (sqm)', compute="_compute_total_area")
    best_price = fields.Float('Best Offer', compute="_compute_best_price")

    _sql_constraints = [
        ('check_expected_price', 'CHECK(expected_price > 0)',
         'The expected price of a property must be a strictly positive value.'),

        ('check_selling_price', 'CHECK(selling_price > 0)',
         'The selling price of a property must be a strictly positive value.')

    ]


    @api.depends ("living_area","garden_area")
    def _compute_total_area(self):
        for record in self:
            record.total_area = record.living_area + record.garden_area
    
    @api.depends ("offer_ids")
    def _compute_best_price(self):
        for record in self:
            offers=record.offer_ids.mapped('price')
            if (len(offers)!=0):
                record.best_price = max(offers)
            else:
                record.best_price = 0
    
    @api.onchange ("garden")
    def _onchange_garden(self):
        if (self.garden):
            self.garden_area = 10
            self.garden_orientation = 'north'
        else:
            self.garden_area = False
            self.garden_orientation = False

    
    '''
    @api.onchange ("offer_ids")
    def _onchange_offer_ids(self):
            offers=self.offer_ids.mapped('status')
            if (len(offers)!=0):
                 check = True
                 for offer in offers:
                     if (offer=='accepted'):
                         check=False
                 if check:
                     self.state='offer_received'
            else:
                self.state='new'
    '''
                
    @api.ondelete(at_uninstall=False)
    def _unlink_except_if_not_new_or_canceled(self):
        if self.state!='new' and self.state!='canceled':
            raise UserError("Only new or canceled properties can be deleted.")

    
                     
                 
            
                 

        

    def action_cancel_property(self):
        for record in self:
            if (record.state != 'sold'):
                record.state = 'canceled'
            else :
                raise UserError("A sold property cannot be canceled !")
        return True

    def action_set_property_as_sold(self):
        for record in self:
            if (record.state != 'canceled'):
                record.state = 'sold'
            else:
                raise UserError("A canceled property cannot be sold !")
        return True
    
    @api.constrains ('selling_price', 'expected_price')
    def _check_selling_price(self):
        for record in self :
            if (( not (float_is_zero(record.selling_price, precision_digits=2))) and (float_compare(record.selling_price, 0.9*record.expected_price, precision_digits=2)<0)):
                raise ValidationError("The selling price of a property mut be at least 90 % of the seller's expected price !")
            
