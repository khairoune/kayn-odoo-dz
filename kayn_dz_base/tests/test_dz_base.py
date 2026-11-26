from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestDzBase(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.dz = cls.env.ref('base.dz')
        cls.oran = cls.env.ref('kayn_dz_base.state_dz_31')

    def _partner(self, **vals):
        return self.env['res.partner'].create({
            'name': 'Test DZ', 'is_company': True, 'country_id': self.dz.id,
            'state_id': self.oran.id, **vals,
        })

    def test_wilayas(self):
        states = self.env['res.country.state'].search([('country_id', '=', self.dz.id)])
        self.assertEqual(len(states), 69)
        self.assertEqual(self.oran.name, 'Oran')
        self.assertEqual(self.oran.l10n_dz_name_ar, 'وهران')
        # Recherche par le nom arabe et par le code
        found_ar = self.env['res.country.state'].name_search('وهران')
        self.assertIn(self.oran.id, [r[0] for r in found_ar])
        self.assertEqual(self.dz.vat_label, 'NIF')

    def test_nif(self):
        partner = self._partner(vat='000131012345678')
        self.assertEqual(partner.vat, '000131012345678')
        with self.assertRaises(ValidationError):
            self._partner(vat='12345')
        with self.assertRaises(ValidationError):
            self._partner(vat='00013101234567A')

    def test_additional_identifiers(self):
        partner = self._partner(additional_identifiers={
            'DZ_NIS': '000131012345678',
            'DZ_RC': '31/00-1234567b21',
            'DZ_AI': '31012345678',
        })
        ids = partner.additional_identifiers
        self.assertEqual(ids['DZ_RC'], '31/00-1234567B21')
        self.assertIn('DZ_NIS', partner.available_additional_identifiers_metadata)
        with self.assertRaises(ValidationError):
            self._partner(additional_identifiers={'DZ_NIS': '123'})
        with self.assertRaises(ValidationError):
            self._partner(additional_identifiers={'DZ_AI': 'ABCDEFGHIJK'})

    def test_legal_form(self):
        partner = self._partner(l10n_dz_legal_form='sarl')
        self.assertEqual(partner.l10n_dz_legal_form, 'sarl')
