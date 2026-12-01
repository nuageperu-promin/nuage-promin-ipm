# -*- coding: utf-8 -*-
from odoo import fields, models


class ProminClasificacionMixin(models.AbstractModel):
    _name = 'promin.clasificacion.mixin'
    _description = 'Tabla simple de clasificación'
    _order = 'sequence, name'

    name = fields.Char('Nombre', required=True)
    sequence = fields.Integer('Secuencia', default=10)
    active = fields.Boolean(default=True)


class ProminZona(models.Model):
    _name = 'promin.zona'
    _inherit = 'promin.clasificacion.mixin'
    _description = 'Zona comercial'

    _name_uniq = models.Constraint('unique(name)', 'Ya existe una zona con ese nombre.')


class ProminSector(models.Model):
    _name = 'promin.sector'
    _inherit = 'promin.clasificacion.mixin'
    _description = 'Sector del cliente'

    _name_uniq = models.Constraint('unique(name)', 'Ya existe un sector con ese nombre.')

