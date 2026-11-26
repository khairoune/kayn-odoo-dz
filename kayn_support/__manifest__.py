{
    'name': 'KAYN Support',
    'version': '20.0.1.0.0',
    'summary': "Signaler un problème à KAYN : rapport technique complet en un clic",
    'description': """
KAYN Support
============
* Menu « Support KAYN » → « Signaler un problème » pour chaque utilisateur.
* Bouton « Signaler à KAYN » dans la fenêtre d'erreur d'Odoo : l'erreur est jointe automatiquement.
* Collecte automatique : version d'Odoo, modules KAYN installés, langue, société, navigateur,
  et les dernières erreurs du serveur (si « log_db = %d » est activé dans odoo.conf).
* Bouton « Télécharger le rapport » : fichier .zip (rapport + captures) à envoyer à KAYN.
* Les mots de passe, jetons et clés éventuellement présents dans les erreurs sont masqués.
""",
    'author': 'KAYN Services',
    'website': 'https://kaynservice.com',
    'category': 'Productivity',
    'depends': ['base', 'web', 'mail'],
    'data': [
        'security/ir.access.csv',
        'data/support_data.xml',
        'views/support_ticket_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'kayn_support/static/src/**/*',
        ],
    },
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
}
