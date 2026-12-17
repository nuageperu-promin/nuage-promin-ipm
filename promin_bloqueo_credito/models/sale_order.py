# -*- coding: utf-8 -*-
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    promin_credito_bloqueado = fields.Boolean(
        'Venta bloqueada por crédito', compute='_compute_promin_credito_bloqueado',
        help='El cliente está marcado para bloquear ventas y llegó a su límite de crédito: no se puede confirmar la orden de venta.')

    @api.depends('company_id', 'partner_id', 'amount_total', 'currency_id', 'state',
                 'order_line.price_total', 'partner_id.promin_usa_limite_credito_usd',
                 'partner_id.promin_limite_credito_usd')
    def _compute_partner_credit_warning(self):
        """Aviso de límite de crédito por moneda (reemplaza el aviso estándar, que convierte todo a soles).

        Orden en S/ (moneda de la compañía): usa el límite de crédito estándar del contacto.
        Orden en US$: usa el límite «Límite de Crédito Ventas US$». Otra moneda: sin control.
        Cada línea solo cuenta documentos de su moneda, sin convertir.
        """
        for order in self:
            order.partner_credit_warning = order._promin_aviso_credito_venta()

    def _promin_aviso_credito_venta(self):
        self.ensure_one()
        company = self.company_id or self.env.company
        if (self.state not in ('draft', 'sent') or not self.partner_id
                or not company.account_use_credit_limit):
            return ''
        orden = self.sudo()
        cliente = orden.partner_id.commercial_partner_id.with_company(company)
        moneda = orden.currency_id
        if moneda == company.currency_id:
            if not cliente.use_partner_credit_limit:
                return ''
            limite = cliente.credit_limit
        elif moneda.name == 'USD':
            if not cliente.promin_usa_limite_credito_usd:
                return ''
            limite = cliente.promin_limite_credito_usd
        else:
            return ''
        grupos = self.env['account.move.line'].sudo()._read_group(
            [('partner_id', 'child_of', cliente.id), ('company_id', '=', company.id),
             ('parent_state', '=', 'posted'), ('account_id.account_type', '=', 'asset_receivable'),
             ('currency_id', '=', moneda.id)],
            aggregates=['amount_residual_currency:sum'])
        deuda = (grupos[0][0] or 0.0) if grupos else 0.0
        sin_facturar = 0.0
        confirmadas = self.env['sale.order'].sudo().search([
            ('partner_id', 'child_of', cliente.id), ('company_id', '=', company.id),
            ('state', 'in', ('sale', 'done')), ('currency_id', '=', moneda.id),
            ('id', '!=', self._origin.id or 0)])
        for confirmada in confirmadas:
            for linea in confirmada.order_line:
                if linea.display_type or not linea.product_uom_qty:
                    continue
                pendiente = linea.product_uom_qty - linea.qty_invoiced
                if pendiente > 0:
                    sin_facturar += linea.price_total * pendiente / linea.product_uom_qty
        actual = orden.amount_total
        total = deuda + sin_facturar + actual
        if total <= limite:
            return ''
        simbolo = moneda.symbol or moneda.name
        return _(
            '%(cliente)s superaría su límite de crédito de ventas (%(mon)s %(limite)s): deuda pendiente '
            '%(deuda)s + órdenes sin facturar %(sinf)s + esta cotización %(actual)s = %(total)s.',
            cliente=cliente.display_name, mon=simbolo, limite='{:,.2f}'.format(limite),
            deuda='{:,.2f}'.format(deuda), sinf='{:,.2f}'.format(sin_facturar),
            actual='{:,.2f}'.format(actual), total='{:,.2f}'.format(total))

    @api.depends('partner_id', 'partner_credit_warning', 'state')
    def _compute_promin_credito_bloqueado(self):
        for order in self:
            order.promin_credito_bloqueado = order._promin_esta_bloqueada()

    def _promin_esta_bloqueada(self):
        """True si el cliente tiene el bloqueo activo y Odoo avisa que llegó a su límite de crédito.

        El aviso (`partner_credit_warning`) lo calcula este módulo por moneda y solo existe en
        cotización/enviada, cuando el límite de crédito está activado en la empresa y en el contacto
        para la moneda de la orden.
        """
        self.ensure_one()
        if self.state not in ('draft', 'sent') or not self.partner_id:
            return False
        cliente = self.partner_id.commercial_partner_id
        return bool(cliente.promin_bloquear_venta and self.partner_credit_warning)

    def action_confirm(self):
        for order in self:
            if order._promin_esta_bloqueada():
                raise UserError(_(
                    'No se puede confirmar %(doc)s como orden de venta: el cliente %(cliente)s llegó a su '
                    'límite de crédito y tiene activo el bloqueo de ventas.\n\n%(aviso)s\n\n'
                    'La cotización puede seguir creándose e imprimiéndose. Regularice la deuda o '
                    'solicite desactivar el bloqueo en el contacto del cliente.',
                    doc=order.name,
                    cliente=order.partner_id.commercial_partner_id.display_name,
                    aviso=order.partner_credit_warning or ''))
        return super().action_confirm()

    @api.model
    def _get_view(self, view_id=None, view_type='form', **options):
        """Apaga el botón Confirmar (cotización → orden de venta) cuando el cliente está bloqueado."""
        arch, view = super()._get_view(view_id, view_type, **options)
        # Solo en vistas que tengan el campo (la vista estándar heredada por este módulo).
        if view_type == 'form' and arch.xpath("//field[@name='promin_credito_bloqueado']"):
            for boton in arch.xpath(
                    "//header/button[@name='action_confirm']"):
                actual = boton.get('invisible')
                boton.set('invisible', '(%s) or promin_credito_bloqueado' % actual
                          if actual else 'promin_credito_bloqueado')
        return arch, view
