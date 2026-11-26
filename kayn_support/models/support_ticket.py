import io
import re
import zipfile
from datetime import timedelta

from odoo import api, fields, models, release
from odoo.exceptions import UserError
from odoo.http import request
from odoo.tools import config

CATEGORIES = [
    ('error', "Message d'erreur"),
    ('calcul', 'Montant ou calcul faux'),
    ('display', 'Affichage / écran'),
    ('access', "Droits d'accès (je ne vois pas, je ne peux pas…)"),
    ('slow', 'Lenteur'),
    ('other', 'Autre'),
]
SEVERITIES = [
    ('blocking', 'Bloquant : je ne peux pas travailler'),
    ('annoying', 'Gênant : je contourne le problème'),
    ('minor', 'Mineur'),
]
# Masque mots de passe, jetons, clés éventuellement présents dans une erreur.
SECRET_RE = re.compile(
    r'(?i)\b(password|passwd|pwd|token|secret|api[_-]?key|access[_-]?key|authorization)\b(\s*[=:]\s*|["\']\s*:\s*["\']?)([^\s,;"\'}]+)')


def mask_secrets(text):
    return SECRET_RE.sub(lambda m: f'{m.group(1)}{m.group(2)}***', text or '')


class KaynSupportTicket(models.Model):
    _name = 'kayn.support.ticket'
    _description = 'Signalement de problème (KAYN Support)'
    _inherit = ['mail.thread']
    _order = 'id desc'

    name = fields.Char('Référence', readonly=True, copy=False, default='Nouveau')
    user_id = fields.Many2one('res.users', 'Signalé par', default=lambda self: self.env.user,
                              readonly=True, required=True, index=True)
    company_id = fields.Many2one('res.company', 'Société', default=lambda self: self.env.company,
                                 readonly=True, required=True)
    category = fields.Selection(CATEGORIES, 'Type de problème', required=True, default='error', tracking=True)
    severity = fields.Selection(SEVERITIES, 'Gravité', required=True, default='annoying', tracking=True)
    module_id = fields.Many2one('ir.module.module', 'Module concerné',
                                domain=[('state', '=', 'installed'), ('name', '=like', 'kayn%')])
    description = fields.Text("Que s'est-il passé ?", required=True)
    steps = fields.Text('Étapes pour reproduire',
                        help="Exemple : 1. Paie du mois  2. Nouveau  3. Générer → message d'erreur")
    expected = fields.Text('Résultat attendu')
    url = fields.Char('Page concernée')
    error_text = fields.Text("Détail technique de l'erreur")
    attachment_ids = fields.Many2many('ir.attachment', string="Captures d'écran")
    tech_info = fields.Text('Informations techniques', readonly=True)
    server_log = fields.Text('Dernières erreurs du serveur', readonly=True)
    state = fields.Selection([('new', 'Nouveau'), ('sent', 'Envoyé à KAYN'), ('done', 'Résolu')],
                             'État', default='new', required=True, tracking=True)
    resolution = fields.Text('Solution apportée')

    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            vals['name'] = self.env['ir.sequence'].next_by_code('kayn.support.ticket') or 'Nouveau'
            vals['tech_info'] = self._collect_tech_info()
            vals['server_log'] = self._collect_server_log()
            if vals.get('error_text'):
                vals['error_text'] = mask_secrets(vals['error_text'])
        tickets = super().create(vals_list)
        # les captures jointes deviennent la propriété du signalement
        for ticket in tickets:
            ticket.attachment_ids.sudo().write({'res_model': self._name, 'res_id': ticket.id})
        return tickets

    def write(self, vals):
        if vals.get('error_text'):
            vals['error_text'] = mask_secrets(vals['error_text'])
        return super().write(vals)

    @api.model
    def _collect_tech_info(self):
        user, company = self.env.user, self.env.company
        modules = self.env['ir.module.module'].sudo().search(
            [('state', '=', 'installed'), '|', ('name', '=like', 'kayn%'), ('name', '=like', 'l10n_%')], order='name')
        edition = 'Enterprise' if self.env['ir.module.module'].sudo().search_count(
            [('name', '=', 'web_enterprise'), ('state', '=', 'installed')]) else 'Community'
        lines = [
            f"Date (UTC)        : {fields.Datetime.now()}",
            f"Odoo              : {release.version} {edition}",
            f"Base de données   : {self.env.cr.dbname}",
            f"Société           : {company.name} — pays {company.country_id.code or '?'} — devise {company.currency_id.name}",
            f"Utilisateur       : {user.name} ({user.login}) — admin : {'oui' if user._is_admin() else 'non'}",
            f"Langue / fuseau   : {user.lang} / {user.tz or 'non défini'}",
            "Groupes           : " + ', '.join(sorted(user.sudo().all_group_ids.filtered(
                lambda g: g.privilege_id).mapped('full_name')))[:1500],
            "Modules           : " + ', '.join(f"{m.name} {m.latest_version or ''}".strip() for m in modules),
        ]
        if request:
            try:
                lines.append(f"Navigateur        : {request.httprequest.user_agent.string}")
            except Exception:  # noqa: BLE001 - informations facultatives
                pass
        return '\n'.join(lines)

    @api.model
    def _collect_server_log(self):
        if not config.get('log_db'):
            return ("Journal serveur non activé. Pour l'activer, ajouter dans odoo.conf :\n"
                    "log_db = %d\nlog_db_level = warning")
        since = fields.Datetime.now() - timedelta(hours=3)
        logs = self.env['ir.logging'].sudo().search([
            ('type', '=', 'server'), ('dbname', '=', self.env.cr.dbname),
            ('level', 'in', ('ERROR', 'CRITICAL', 'WARNING')), ('create_date', '>=', since),
        ], limit=15, order='id desc')
        if not logs:
            return 'Aucune erreur serveur dans les 3 dernières heures.'
        return mask_secrets('\n\n'.join(
            f"[{log.create_date} UTC] {log.level} {log.name}\n{(log.message or '')[:4000]}" for log in logs))

    # ------------------------------------------------------------------
    def _report_text(self):
        self.ensure_one()
        label = dict(CATEGORIES)
        sev = dict(SEVERITIES)
        parts = [
            f"RAPPORT KAYN SUPPORT — {self.name}",
            '=' * 60,
            f"Type      : {label.get(self.category)}",
            f"Gravité   : {sev.get(self.severity)}",
            f"Module    : {self.module_id.name or 'non précisé'}",
            f"Page      : {self.url or 'non précisée'}",
            f"Signalé   : {self.create_date} UTC par {self.user_id.name}",
            '', "--- Que s'est-il passé ?", self.description or '',
            '', '--- Étapes pour reproduire', self.steps or '(non précisées)',
            '', '--- Résultat attendu', self.expected or '(non précisé)',
            '', "--- Détail technique de l'erreur", self.error_text or '(aucun)',
            '', '--- Informations techniques', self.tech_info or '',
            '', '--- Dernières erreurs du serveur', self.server_log or '',
        ]
        return '\n'.join(parts) + '\n'

    def action_download_report(self):
        self.ensure_one()
        safe = self.name.replace('/', '-')
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.writestr(f'{safe}.txt', self._report_text())
            for i, att in enumerate(self.attachment_ids.sudo(), 1):
                if att.raw:
                    zf.writestr(f'capture_{i}_{att.name}', bytes(att.raw))
        fname = f"KAYN-Support-{safe}.zip"
        # sudo : le fichier est rattaché au signalement, que l'utilisateur peut lire (règle d'accès)
        att = self.env['ir.attachment'].sudo().create({
            'name': fname, 'raw': buf.getvalue(), 'mimetype': 'application/zip',
            'res_model': self._name, 'res_id': self.id,
        })
        if self.state == 'new':
            self.state = 'sent'
        return {'type': 'ir.actions.act_url', 'url': f'/web/content/{att.id}?download=true', 'target': 'self'}

    def action_done(self):
        if not self.env.user.has_group('base.group_system'):
            raise UserError("Seul un administrateur peut marquer un signalement comme résolu.")
        self.write({'state': 'done'})

    def action_reopen(self):
        self.write({'state': 'new'})

    def action_refresh_server_log(self):
        for rec in self:
            rec.server_log = rec._collect_server_log()

    @api.autovacuum
    def _gc_server_logs(self):
        """Le journal serveur (ir.logging) n'est gardé que 30 jours."""
        limit = fields.Datetime.now() - timedelta(days=30)
        self.env['ir.logging'].sudo().search([('type', '=', 'server'), ('create_date', '<', limit)]).unlink()
