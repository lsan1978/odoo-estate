from odoo import fields, models, api
from datetime import date
from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Estate Property Offer"
    _order = "price desc"
    
    price = fields.Float('Price')
    status = fields.Selection(string='Status', selection=[('refused', 'Refused'), ('accepted', 'Accepted')], copy = False)
    partner_id = fields.Many2one("res.partner", string = 'Potential buyer', required = True)
    property_id = fields.Many2one("estate.property", string = 'Property', required=True)
    create_date = fields.Date("Offer Received On", default = date.today(), readonly = True, copy = False)
    date_deadline = fields.Date('Deadline', compute="_compute_deadline_date", inverse = "_inverse_deadline_date", store = True)
    validity = fields.Integer('Validity (days)', required = True, default = 7)
    property_type_id=fields.Many2one("estate.property.type", string='Related Property Type', related="property_id.property_type_id", store = True)

    _sql_constraints = [
        ('check_offer_price', 'CHECK(price > 0)',
         'An offer must be a strictly positive value.')

    ]

    
    
    @api.depends ("validity", "create_date")
    def _compute_deadline_date(self):
        for record in self :
            if (record.create_date and record.validity):
                record.date_deadline = record.create_date + relativedelta(days=record.validity)
            else:
                record.date_deadline = date.today() + relativedelta(days=record.validity)  

    
    def _inverse_deadline_date(self):
        for record in self :
            if (record.create_date and record.date_deadline):
                record.validity = (record.date_deadline - record.create_date).days

    def action_accept_offer(self):
        for record in self:
            statuses = record.property_id.offer_ids.mapped('status')
            check = True
            for element in statuses :
                if (element == 'accepted'):
                    check = False
            
            if (check):
                record.status = 'accepted'
                record.property_id.selling_price = record.price
                record.property_id.buyer = record.partner_id
                record.property_id.state='offer_accepted'
            else :
                raise UserError("Another offer is already accepted !")



    def action_refuse_offer(self):
        for record in self:
            record.status = 'refused'
            offers=record.property_id.offer_ids.mapped('status')
            check=True
            for offer in offers:
                if (offer=='accepted'):
                    check=False
            if (check):
                record.property_id.state = 'offer_received'


    '''
    @api.model
    def create(self, vals):
        #valeurs_offres = self.env['estate.property'].browse(vals['property_id']).offers_ids.mapped('price')
        if (len(self.env['estate.property'].browse(vals['property_id']).offer_ids)==0):
            self.env['estate.property'].browse(vals['property_id']).state='offer_received'
            return super().create(vals)
        else:
            if (vals.get('price') < self.env['estate.property'].browse(vals['property_id']).best_price):
                raise UserError(f"A new offer must be at least equal to {self.env['estate.property'].browse(vals['property_id']).best_price:.0f} !")
                
            else :
                return super().create(vals)
                
    '''

    @api.model_create_multi
    def create(self, vals_list):
        if isinstance(vals_list, dict):
            vals_list = [vals_list]

        # Vérifications avant la création
        for vals in vals_list:
            property_rec = self.env['estate.property'].browse(vals['property_id'])

            if len(property_rec.offer_ids) == 0:
                property_rec.state = 'offer_received'
            else:
                if vals.get('price') < property_rec.best_price:
                    raise UserError(f"A new offer must be at least equal to {property_rec.best_price:.0f}!")

        # Création en une seule fois
        records = super().create(vals_list)

        return records if len(records) > 1 else records[0]
    
    def unlink(self):
        property_id = self.property_id.id
        if (len(self)==self.env['estate.property.offer'].search_count([('property_id', '=', property_id)])):
            #property = self.env['estate.property'].browse(property_id)
            #property.state = 'new'
            self.env['estate.property'].browse(property_id).state='new'
        return super().unlink()

    
    

    
