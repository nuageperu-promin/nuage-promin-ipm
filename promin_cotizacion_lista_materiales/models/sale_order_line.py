# -*- coding: utf-8 -*-
from odoo import models


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    def _prepare_procurement_values(self, *args, **kwargs):
        """Pasa a la orden de fabricación la lista de materiales elegida en la línea de la cotización.

        Sin esto, Odoo crea la orden con la lista por defecto del producto (la estándar) aunque
        en la cotización se haya elegido otra versión. Solo actúa si la línea tiene el campo
        «Lista de Materiales» (`bom_id`) y una lista elegida; en los demás casos no cambia nada.
        """
        values = super()._prepare_procurement_values(*args, **kwargs)
        bom = self.bom_id if 'bom_id' in self._fields else False
        if bom and bom._name == 'mrp.bom':
            # sudo: el vendedor que confirma puede no tener acceso a Fabricación.
            values['bom_id'] = bom.sudo()
        return values

    def _promin_bom_elegida(self):
        """Lista de materiales (BoM) que se imprime para la línea.

        1.º la versión elegida en la línea (campo «Lista de Materiales», `bom_id`);
        2.º si no hay, la BoM por defecto del producto (menor secuencia; la propia de la
        variante tiene prioridad sobre la de la plantilla).
        Se lee con sudo porque el vendedor puede no tener acceso a Fabricación.
        """
        self.ensure_one()
        producto = self.product_id
        if not producto or self.display_type:
            return self.env['mrp.bom']
        elegida = self.bom_id if 'bom_id' in self._fields else False
        if elegida:
            return elegida.sudo()
        Bom = self.env['mrp.bom'].sudo()
        bom = Bom.search([
            ('active', '=', True),
            ('company_id', 'in', [False, self.company_id.id]),
            '|', ('product_id', '=', producto.id),
            '&', ('product_id', '=', False),
            ('product_tmpl_id', '=', producto.product_tmpl_id.id),
        ], order='sequence, id')
        return bom.filtered(lambda b: b.product_id == producto)[:1] or bom[:1]

    def _promin_bom_componentes(self, bom=None):
        """Componentes (primer nivel) de la BoM elegida con el check «Imp. Cot»: código, descripción, cantidad y unidad.

        La cantidad es la necesaria para UNA unidad del producto cotizado (no se multiplica
        por la cantidad de la línea).
        """
        self.ensure_one()
        bom = bom or self._promin_bom_elegida()
        if not bom:
            return []
        producto = self.product_id
        cantidad_bom = self.product_uom_id._compute_quantity(1.0, bom.product_uom_id)
        factor = cantidad_bom / (bom.product_qty or 1.0)
        resultado = []
        for linea in bom.bom_line_ids:
            if linea._skip_bom_line(producto) or not linea.promin_imp_cot:
                continue
            comp = linea.product_id.with_context(display_default_code=False)
            resultado.append({
                'codigo': linea.product_id.default_code or '',
                'nombre': comp.display_name,
                'cantidad': linea.product_qty * factor,
                'unidad': linea.product_uom_id.name or '',
            })
        return resultado
