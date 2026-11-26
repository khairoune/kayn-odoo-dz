{
    'name': 'KAYN DZ Base - Algérie',
    'version': '20.0.1.1.0',
    'summary': "Wilayas (69), NIF, NIS, RC, Article d'imposition, NIN et forme juridique pour l'Algérie",
    'description': """
KAYN DZ Base
============
Données de base algériennes pour Odoo 20 (Community et Enterprise) :

* Les 69 wilayas (loi n° 26-06, JO n° 25 de 2026), nom en français et en arabe.
* Le champ « N° TVA » devient « NIF » pour l'Algérie, avec contrôle du format.
* Identifiants algériens dans le système natif d'Odoo 20 (identifiants additionnels) :
  NIS, RC, Article d'imposition (AI), NIN.
* Forme juridique sur les contacts (liste fermée : EURL, SARL, SPA, SNC...).
""",
    'author': 'KAYN Services',
    'website': 'https://kaynservice.com',
    'category': 'Localization',
    'countries': ['dz'],
    'depends': ['base', 'kayn_support'],
    'data': [
        'data/res_country_data.xml',
        'data/res.country.state.csv',
        'views/res_country_state_views.xml',
        'views/res_partner_views.xml',
    ],
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
}
