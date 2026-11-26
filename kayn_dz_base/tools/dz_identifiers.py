"""Identifiants algériens : règles de format.

Les longueurs ci-dessous sont celles retenues pour la V1 (voir DECISIONS.md).
Elles doivent être confirmées par un expert-comptable avant la mise en production.
"""
import re

from odoo.tools.translate import LazyTranslate

_lt = LazyTranslate(__name__)

NON_DIGIT_RE = re.compile(r'\D')
RC_ALLOWED_RE = re.compile(r'^[0-9A-Z/\-]{6,25}$')


def _digits_only(value):
    return NON_DIGIT_RE.sub('', value or '')


def _make_digits_validator(*lengths):
    """Retourne une fonction qui accepte uniquement des chiffres, avec une des longueurs données."""
    def validate(value):
        compact = (value or '').replace(' ', '').strip()
        if not compact.isdigit():
            raise ValueError("Uniquement des chiffres")
        if len(compact) not in lengths:
            raise ValueError("Longueur invalide")
        return compact
    return validate


def check_nif(value):
    """NIF : 15 chiffres (personne morale) ou 20 chiffres (certaines personnes physiques)."""
    compact = (value or '').replace(' ', '').strip()
    return compact.isdigit() and len(compact) in (15, 20)


def validate_rc(value):
    """RC : chiffres, lettres majuscules, « / » et « - » (ex. 31/00-1234567B21)."""
    normalized = (value or '').strip().upper().replace(' ', '')
    if not RC_ALLOWED_RE.match(normalized):
        raise ValueError("Format RC invalide")
    return normalized


DZ_ADDITIONAL_IDENTIFIERS_METADATA = {
    'DZ_NIS': {
        'sequence': 10,
        'label': _lt('NIS'),
        'help': _lt("Numéro d'Identification Statistique (ONS) - 15 chiffres."),
        'placeholder': '000000000000000',
        'category': 'EN',
        'validation_function': _make_digits_validator(15),
        'countries': ['DZ'],
    },
    'DZ_RC': {
        'sequence': 11,
        'label': _lt('RC'),
        'help': _lt("Numéro du Registre du Commerce (CNRC), ex. 31/00-1234567B21."),
        'placeholder': '31/00-1234567B21',
        'validation_function': validate_rc,
        'countries': ['DZ'],
    },
    'DZ_AI': {
        'sequence': 12,
        'label': _lt("Article d'imposition"),
        'help': _lt("Numéro d'article d'imposition (AI) - 11 chiffres."),
        'placeholder': '00000000000',
        'validation_function': _make_digits_validator(11),
        'countries': ['DZ'],
    },
    'DZ_NIN': {
        'sequence': 13,
        'label': _lt('NIN'),
        'help': _lt("Numéro d'Identification National d'une personne physique - 18 chiffres."),
        'placeholder': '000000000000000000',
        'category': 'CN',
        'validation_function': _make_digits_validator(18),
        'countries': ['DZ'],
    },
}
