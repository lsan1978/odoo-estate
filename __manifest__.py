{
    'name': "Real Estate Thingy",
    'version': '1.0',
    'depends': ['base'],
    'author': "Laurent Sancinito",
    'category': 'Sales',
    'application': True,
    'data': [
        'security/ir.model.access.csv',
        'views/estate_property_views.xml',
        'views/estate_property_type_views.xml',
        'views/estate_property_tag_views.xml',
        'views/estate_property_offer_views.xml',
        'views/estate_menus.xml',
        'views/estate_res_users_views.xml'
        ],
    'assets': {
        'web.assets_backend': [
            'estate/static/src/css/style.css',
        ],
    },
}
