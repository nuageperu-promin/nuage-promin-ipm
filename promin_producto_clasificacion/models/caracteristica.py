# -*- coding: utf-8 -*-
from odoo import fields, models


class ProminCaracteristicaMixin(models.AbstractModel):
    _name = 'promin.caracteristica.mixin'
    _description = 'Característica de producto (base)'
    _order = 'name'

    name = fields.Char(required=True)
    active = fields.Boolean(default=True)


class ProminTipoCable(models.Model):
    _name = 'promin.tipo.cable'
    _inherit = 'promin.caracteristica.mixin'
    _description = 'Tipo de cable'

    name = fields.Char('Tipo de cable', required=True)
    _name_uniq = models.Constraint('unique(name)', 'Ya existe un tipo de cable con ese nombre.')


class ProminCalibre(models.Model):
    _name = 'promin.calibre'
    _inherit = 'promin.caracteristica.mixin'
    _description = 'Calibre'

    name = fields.Char('Calibre', required=True)
    _name_uniq = models.Constraint('unique(name)', 'Ya existe un calibre con ese nombre.')


class ProminColor(models.Model):
    _name = 'promin.color'
    _inherit = 'promin.caracteristica.mixin'
    _description = 'Color de producto'

    name = fields.Char('Color', required=True)
    _name_uniq = models.Constraint('unique(name)', 'Ya existe un color con ese nombre.')
