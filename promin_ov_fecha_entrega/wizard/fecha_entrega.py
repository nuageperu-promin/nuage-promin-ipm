# -*- coding: utf-8 -*-
from odoo import _, fields, models
from odoo.exceptions import UserError


class FechaEntregaWizard(models.TransientModel):
    _name = 'promin.fecha.entrega.wizard'
    _description = 'Fecha de entrega por ítem al confirmar la orden de venta'

    order_id = fields.Many2one('sale.order', string='Orden', required=True, readonly=True,
                               ondelete='cascade')
    linea_ids = fields.One2many('promin.fecha.entrega.linea', 'wizard_id', string='Ítems')

    def action_confirmar(self):
        self.ensure_one()
        hoy = fields.Date.context_today(self)
        for linea in self.linea_ids:
            if not linea.fecha_entrega:
                raise UserError(_('Indique la fecha de entrega de todos los ítems.'))
            if linea.fecha_entrega < hoy:
                raise UserError(_(
                    'La fecha de entrega de «%(item)s» (%(fecha)s) es anterior a hoy.',
                    item=linea.sale_line_id.product_id.display_name or linea.sale_line_id.name,
                    fecha=linea.fecha_entrega))
        for linea in self.linea_ids:
            linea.sale_line_id.promin_fecha_entrega = linea.fecha_entrega
        return self.order_id.with_context(promin_fechas_ok=True).action_confirm()


class FechaEntregaLinea(models.TransientModel):
    _name = 'promin.fecha.entrega.linea'
    _description = 'Ítem en la ventana de fecha de entrega'

    wizard_id = fields.Many2one('promin.fecha.entrega.wizard', required=True, ondelete='cascade')
    sale_line_id = fields.Many2one('sale.order.line', string='Línea', required=True, readonly=True,
                                   ondelete='cascade')
    producto_id = fields.Many2one(related='sale_line_id.product_id', string='Producto')
    cantidad = fields.Float(related='sale_line_id.product_uom_qty', string='Cantidad')
    plazo_dias = fields.Float(related='sale_line_id.customer_lead', string='Plazo (días)')
    fecha_entrega = fields.Date('Fecha de entrega', required=True)
