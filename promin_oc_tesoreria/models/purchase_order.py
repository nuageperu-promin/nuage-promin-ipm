# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import _, fields, models
from odoo.exceptions import UserError


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    promin_fecha_tesoreria = fields.Datetime(
        string='Tesorería', readonly=True, copy=False,
        help='Fecha y hora en que la orden de compra se envió a Tesorería.')
    promin_tesoreria_user_id = fields.Many2one(
        'res.users', string='Enviada a Tesorería por', readonly=True, copy=False)

    def action_enviar_tesoreria(self):
        """Guarda la fecha de envío a Tesorería y la deja en el chatter."""
        ahora = fields.Datetime.now()
        for rec in self:
            if rec.state not in ('purchase', 'done'):
                raise UserError(_('Solo se puede enviar a Tesorería una orden de compra confirmada (%s).') % rec.name)
            if rec.promin_fecha_tesoreria:
                fecha = fields.Datetime.context_timestamp(rec, rec.promin_fecha_tesoreria)
                raise UserError(_('La orden %(oc)s ya se envió a Tesorería el %(f)s.',
                                  oc=rec.name, f=fecha.strftime('%d/%m/%Y %H:%M')))
            rec.write({'promin_fecha_tesoreria': ahora, 'promin_tesoreria_user_id': self.env.user.id})
            local = fields.Datetime.context_timestamp(rec, ahora)
            rec.message_post(
                body=_('Orden de compra enviada a Tesorería el %(f)s por %(u)s.',
                       f=local.strftime('%d/%m/%Y %H:%M'), u=self.env.user.name),
                subtype_xmlid='mail.mt_note')
        return True
