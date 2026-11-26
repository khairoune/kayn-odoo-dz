from odoo import fields, models


class ResCountryState(models.Model):
    _inherit = 'res.country.state'
    _rec_names_search = ('name', 'code', 'l10n_dz_name_ar')

    l10n_dz_name_ar = fields.Char(
        string='Nom en arabe',
        help="Nom de la wilaya en arabe (Algérie).",
    )
