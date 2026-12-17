# -*- coding: utf-8 -*-
from odoo import api, fields, models

ETIQUETA_VENTAS = 'Límite de Crédito Ventas'
CAMPOS_LIMITE_VENTAS = ('credit_limit', 'use_partner_credit_limit')


class ResPartner(models.Model):
    _inherit = 'res.partner'

    promin_bloquear_venta = fields.Boolean(
        'Bloquear Orden de Venta', tracking=True,
        help='Si está activo y el cliente llegó a su límite de crédito, se podrá crear, imprimir y '
             'enviar la cotización, pero no confirmarla como orden de venta. Requiere que el límite '
             'de crédito esté activado en la empresa y en el contacto.')
    promin_usa_limite_compras = fields.Boolean(
        'Límite de Crédito Compras S/', company_dependent=True,
        help='Activa el control del límite de crédito de compras en soles (moneda de la compañía) '
             'para este proveedor. Se aplica a las órdenes de compra emitidas en S/.')
    promin_limite_compras = fields.Float(
        'Monto del límite de compras S/', company_dependent=True,
        help='Monto máximo en soles que PROMIN puede deber a este proveedor: deuda pendiente en S/ + '
             'órdenes de compra en S/ confirmadas sin facturar + la cotización/orden en S/ que se está '
             'digitando. Solo se controla si la casilla «Límite de Crédito Compras S/» está activa.')
    promin_usa_limite_compras_usd = fields.Boolean(
        'Límite de Crédito Compras US$', company_dependent=True,
        help='Activa el control del límite de crédito de compras en dólares para este proveedor. '
             'Se aplica a las órdenes de compra emitidas en US$. Sin activar, esas órdenes no tienen control.')
    promin_limite_compras_usd = fields.Float(
        'Monto del límite de compras US$', company_dependent=True,
        help='Monto máximo en dólares que PROMIN puede deber a este proveedor: deuda pendiente en US$ + '
             'órdenes de compra en US$ confirmadas sin facturar + la cotización/orden en US$ que se está digitando.')
    promin_usa_limite_credito_usd = fields.Boolean(
        'Límite de Crédito Ventas US$', company_dependent=True,
        help='Activa el control del límite de crédito de ventas en dólares para este cliente. '
             'Se aplica a las cotizaciones y órdenes de venta emitidas en US$. El límite en soles es el '
             'límite de crédito estándar de Odoo.')
    promin_limite_credito_usd = fields.Float(
        'Monto del límite de ventas US$', company_dependent=True,
        help='Monto máximo en dólares que el cliente puede deber: deuda pendiente en US$ + órdenes de venta '
             'en US$ confirmadas sin facturar + la cotización en US$ que se está digitando.')
    promin_usd_id = fields.Many2one('res.currency', compute='_compute_promin_usd_id')
    promin_bloquear_compra = fields.Boolean(
        'Bloquear Cotización/Orden de Compra', tracking=True,
        help='Si está activo y el proveedor superaría su límite de crédito de compras, no se podrá '
             'grabar ni continuar una cotización u orden de compra de este proveedor.')

    def _compute_promin_usd_id(self):
        usd = self.env['res.currency'].search([('name', '=', 'USD')], limit=1)
        for partner in self:
            partner.promin_usd_id = usd

    @api.model
    def _get_view(self, view_id=None, view_type='form', **options):
        """Renombra «Límite de crédito» a «Límite de Crédito Ventas» en el formulario del contacto."""
        arch, view = super()._get_view(view_id, view_type, **options)
        if view_type == 'form' and arch.xpath("//field[@name='promin_limite_compras']"):
            for nombre in CAMPOS_LIMITE_VENTAS:
                for nodo in arch.xpath("//field[@name='%s'] | //label[@for='%s']" % (nombre, nombre)):
                    if nodo.tag == 'label' or nombre == 'credit_limit':
                        nodo.set('string', ETIQUETA_VENTAS)
        return arch, view
