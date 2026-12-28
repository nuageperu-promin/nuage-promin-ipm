# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class StockWarehouse(models.Model):
    _inherit = 'stock.warehouse'

    promin_transferir_componentes = fields.Boolean(
        string='Transferir componentes a producción',
        help='Al confirmar una orden de fabricación de este almacén se crea una transferencia interna '
             'de los componentes hacia las Existencias de producción.')
    promin_ubicacion_produccion_id = fields.Many2one(
        'stock.location', string='Existencias de producción', copy=False,
        domain="[('usage', '=', 'internal')]",
        help='Ubicación a la que se transfieren los componentes (por ejemplo, PROD/Existencias).')

    @api.constrains('promin_transferir_componentes', 'promin_ubicacion_produccion_id')
    def _check_promin_ubicacion_produccion(self):
        for wh in self:
            if not wh.promin_transferir_componentes:
                continue
            if not wh.promin_ubicacion_produccion_id:
                raise ValidationError('Indique las Existencias de producción para transferir los componentes.')
            if wh.promin_ubicacion_produccion_id == wh.lot_stock_id:
                raise ValidationError('Las Existencias de producción deben ser distintas del stock del propio almacén.')
