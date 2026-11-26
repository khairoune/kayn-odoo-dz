from odoo import api, fields, models

from odoo.addons.kayn_dz_base.tools.dz_identifiers import (
    DZ_ADDITIONAL_IDENTIFIERS_METADATA,
    check_nif,
)

DZ_LEGAL_FORMS = [
    ('eurl', 'EURL - Entreprise unipersonnelle à responsabilité limitée'),
    ('sarl', 'SARL - Société à responsabilité limitée'),
    ('spa', 'SPA - Société par actions'),
    ('snc', 'SNC - Société en nom collectif'),
    ('scs', 'SCS - Société en commandite simple'),
    ('sca', 'SCA - Société en commandite par actions'),
    ('pp', 'Personne physique (commerçant / profession libérale)'),
    ('ae', 'Auto-entrepreneur'),
    ('startup', 'Start-up labellisée'),
    ('epic', 'EPIC / EPA - Établissement public'),
    ('asso', 'Association'),
    ('other', 'Autre'),
]


class ResPartner(models.Model):
    _inherit = 'res.partner'

    l10n_dz_legal_form = fields.Selection(
        DZ_LEGAL_FORMS,
        string='Forme juridique',
        help="Forme juridique de l'entreprise (Algérie).",
    )

    @api.model
    def _get_all_additional_identifiers_metadata(self):
        return {
            **super()._get_all_additional_identifiers_metadata(),
            **DZ_ADDITIONAL_IDENTIFIERS_METADATA,
        }

    @api.model
    def check_vat_dz(self, vat):
        """NIF algérien saisi dans le champ « N° TVA » (renommé « NIF » pour l'Algérie)."""
        return check_nif(vat)
