import io
import zipfile

from odoo.exceptions import AccessError, UserError
from odoo.tests import TransactionCase, tagged

from odoo.addons.kayn_support.models.support_ticket import mask_secrets


@tagged('post_install', '-at_install')
class TestKaynSupport(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        group_user = cls.env.ref('base.group_user')
        cls.user_a = cls.env['res.users'].create({
            'name': 'Utilisateur A', 'login': 'support_a', 'group_ids': [(6, 0, group_user.ids)]})
        cls.user_b = cls.env['res.users'].create({
            'name': 'Utilisateur B', 'login': 'support_b', 'group_ids': [(6, 0, group_user.ids)]})

    def test_mask_secrets(self):
        txt = mask_secrets("password=Abc123 token: XYZ 'api_key': 'k-9' normal=1")
        self.assertNotIn('Abc123', txt)
        self.assertNotIn('XYZ', txt)
        self.assertNotIn('k-9', txt)
        self.assertIn('normal=1', txt)

    def test_ticket_and_report(self):
        shot = self.env['ir.attachment'].with_user(self.user_a).create({
            'name': 'ecran.png', 'raw': b'\x89PNG fake'})
        ticket = self.env['kayn.support.ticket'].with_user(self.user_a).create({
            'description': 'Oups en cliquant sur Générer',
            'error_text': 'Traceback ... passwd = secret42',
            'attachment_ids': [(6, 0, shot.ids)],
        })
        self.assertTrue(ticket.name.startswith('KS/'))
        self.assertIn('Odoo              : 20', ticket.tech_info)
        self.assertIn('kayn_support', ticket.tech_info)
        self.assertNotIn('secret42', ticket.error_text)
        self.assertTrue(ticket.server_log)
        action = ticket.action_download_report()
        self.assertEqual(ticket.state, 'sent')
        att_id = int(action['url'].split('/web/content/')[1].split('?')[0])
        data = bytes(self.env['ir.attachment'].browse(att_id).raw)
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            names = zf.namelist()
            self.assertFalse(any('/' in n for n in names))
            report = zf.read(names[0]).decode()
        self.assertEqual(len(names), 2)
        self.assertIn('Oups en cliquant sur Générer', report)
        self.assertIn('Informations techniques', report)

    def test_access_own_tickets_only(self):
        ticket = self.env['kayn.support.ticket'].with_user(self.user_a).create({'description': 'A'})
        self.assertFalse(self.env['kayn.support.ticket'].with_user(self.user_b).search([('id', '=', ticket.id)]))
        with self.assertRaises(AccessError):
            ticket.with_user(self.user_b).read(['description'])
        with self.assertRaises(UserError):
            ticket.with_user(self.user_a).action_done()
        ticket.with_user(self.env.ref('base.user_admin')).action_done()  # administrateur
        self.assertEqual(ticket.state, 'done')
        with self.assertRaises(AccessError):
            ticket.with_user(self.user_a).unlink()
