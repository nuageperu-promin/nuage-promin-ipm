# -*- coding: utf-8 -*-
from datetime import datetime, time, timedelta

from odoo import fields, models


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    promin_fecha_entrega = fields.Date(
        'Fecha de entrega', copy=False,
        help='Fecha en que se entrega este ítem al cliente. Se pide al confirmar la cotización; '
             'la cotización trabaja con el plazo en días y la orden de venta con esta fecha.')

    def _promin_requiere_fecha(self):
        """Solo los ítems de bienes entregables llevan fecha de entrega."""
        self.ensure_one()
        return bool(
            not self.display_type and self.product_id and self.product_type == 'consu'
            and not self.is_downpayment and not self.is_delivery)

    def _promin_fecha_sugerida(self):
        """Fecha de la orden + plazo en días de la cotización."""
        self.ensure_one()
        base = fields.Date.context_today(self, self.order_id.date_order or fields.Datetime.now())
        return base + timedelta(days=int(self.customer_lead or 0))

    def _prepare_procurement_values(self, *args, **kwargs):
        """La entrega programada sigue la fecha del ítem (si la orden no fija una fecha global)."""
        values = super()._prepare_procurement_values(*args, **kwargs)
        if self.promin_fecha_entrega and not self.order_id.commitment_date:
            # 12:00 UTC evita que la fecha caiga en el día anterior en hora de Lima.
            planificada = datetime.combine(self.promin_fecha_entrega, time(12, 0))
            values['date_planned'] = planificada
            values['date_deadline'] = planificada
        return values
