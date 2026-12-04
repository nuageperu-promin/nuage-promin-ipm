# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ObligacionLinea(models.Model):
    _name = 'promin.obligacion.linea'
    _description = 'Línea de crédito'
    _order = 'banco_id, name'

    name = fields.Char(string='Línea / producto', required=True,
                       help='Ej.: Capital de trabajo, Importación, Carta fianza, Descuento de facturas.')
    company_id = fields.Many2one('res.company', string='Compañía', required=True,
                                 default=lambda self: self.env.company)
    banco_id = fields.Many2one('res.partner', string='Banco / entidad', required=True)
    currency_id = fields.Many2one('res.currency', string='Moneda', required=True,
                                  default=lambda self: self.env.company.currency_id)
    monto_aprobado = fields.Monetary(string='Línea aprobada', currency_field='currency_id')
    utilizacion_maxima = fields.Monetary(
        string='Utilización máxima', currency_field='currency_id',
        help='Tope compartido cuando la línea es múltiple.')
    grupo_multiple = fields.Char(
        string='Línea múltiple',
        help='Mismo texto en las líneas del mismo banco que comparten un tope (ej.: L. MULTIPLE X 300 MIL).')
    es_mixta = fields.Boolean(
        string='Línea mixta',
        help='Marcar si el banco permite usar, en un sub producto, lo que no se utilizó en los otros. '
             'Si está marcada, un sub producto puede pasar su utilización máxima tomando el saldo no utilizado '
             'de los siguientes sub productos (cuya utilización máxima baja en el mismo monto). '
             'Si no está marcada, cada sub producto solo puede usar el monto que tiene asignado.')
    monto_distribuido = fields.Monetary(
        string='Distribuido en sub productos', currency_field='currency_id', compute='_compute_distribuido')
    monto_por_distribuir = fields.Monetary(
        string='Por distribuir', currency_field='currency_id', compute='_compute_distribuido',
        help='Línea aprobada menos la suma de la utilización máxima de los sub productos. Debe ser 0 al guardar.')
    plazo_dias = fields.Integer(string='Plazo máximo (días)')
    fecha_vencimiento = fields.Date(string='Vencimiento de la línea')
    active = fields.Boolean(default=True)
    obligacion_ids = fields.One2many('promin.obligacion', 'linea_id', string='Obligaciones')
    sub_ids = fields.One2many('promin.obligacion.linea.sub', 'linea_id', string='Sub productos',
                              help='Sub productos en los que el banco permite usar esta línea, con su monto máximo.')
    utilizado = fields.Monetary(string='Utilizado', currency_field='currency_id', compute='_compute_utilizado')
    disponible = fields.Monetary(string='Disponible', currency_field='currency_id', compute='_compute_utilizado')
    utilizado_grupo = fields.Monetary(
        string='Utilizado del grupo', currency_field='currency_id', compute='_compute_utilizado')
    disponible_grupo = fields.Monetary(
        string='Disponible del grupo', currency_field='currency_id', compute='_compute_utilizado')

    @api.depends('sub_ids.monto_maximo', 'monto_aprobado')
    def _compute_distribuido(self):
        for rec in self:
            rec.monto_distribuido = sum(rec.sub_ids.mapped('monto_maximo'))
            rec.monto_por_distribuir = rec.monto_aprobado - rec.monto_distribuido

    @api.constrains('monto_aprobado', 'sub_ids')
    def _check_suma_subproductos(self):
        """La utilización máxima de los sub productos reparte exactamente la línea aprobada."""
        for rec in self:
            if not rec.sub_ids:
                continue
            total = sum(rec.sub_ids.mapped('monto_maximo'))
            if rec.currency_id.is_zero(total) and rec.currency_id.is_zero(rec.monto_aprobado):
                continue
            if not rec.currency_id.is_zero(total - rec.monto_aprobado):
                raise ValidationError(_(
                    'La suma de la utilización máxima de los sub productos (%(suma)s) debe ser igual a la '
                    'línea aprobada (%(linea)s) en %(nombre)s. Diferencia: %(dif)s.',
                    suma=rec.currency_id.format(total), linea=rec.currency_id.format(rec.monto_aprobado),
                    nombre=rec.display_name, dif=rec.currency_id.format(rec.monto_aprobado - total)))

    def _maximos_ajustados(self):
        """{id del sub producto: utilización máxima vigente}.
        Sin línea mixta es la asignada. Con línea mixta, lo que un sub producto usa por encima de su máximo
        se toma del saldo no utilizado de los siguientes sub productos (en el orden de la lista y, al llegar
        al final, desde el primero): su máximo sube a lo utilizado y el de los que prestaron baja."""
        self.ensure_one()
        subs = self.sub_ids.sorted(key=lambda s: (s.sequence, s.id))
        ajustado = {s.id: s.monto_maximo for s in subs}
        if not self.es_mixta:
            return ajustado
        holgura = {s.id: max(s.monto_maximo - s.utilizado, 0.0) for s in subs}
        n = len(subs)
        for i, sub in enumerate(subs):
            exceso = sub.utilizado - sub.monto_maximo
            if exceso <= 0 or not sub.monto_maximo:
                continue
            ajustado[sub.id] = sub.utilizado
            for k in range(1, n):
                donante = subs[(i + k) % n]
                tomar = min(exceso, holgura[donante.id])
                if tomar > 0:
                    holgura[donante.id] -= tomar
                    ajustado[donante.id] -= tomar
                    exceso -= tomar
                if exceso <= 0:
                    break
        return ajustado

    @api.depends('obligacion_ids.saldo_capital', 'obligacion_ids.state', 'monto_aprobado',
                 'utilizacion_maxima', 'grupo_multiple', 'banco_id')
    def _compute_utilizado(self):
        today = fields.Date.context_today(self)
        for rec in self:
            rec.utilizado = rec._utilizado_propio(today)
            rec.disponible = rec.monto_aprobado - rec.utilizado
            if rec.grupo_multiple and rec.id:
                grupo = self.search([
                    ('company_id', '=', rec.company_id.id), ('banco_id', '=', rec.banco_id.id),
                    ('grupo_multiple', '=', rec.grupo_multiple)])
                total = 0.0
                for lin in grupo:
                    total += lin.currency_id._convert(
                        lin._utilizado_propio(today), rec.currency_id, rec.company_id, today)
                rec.utilizado_grupo = total
                rec.disponible_grupo = rec.utilizacion_maxima - total
            else:
                rec.utilizado_grupo = 0.0
                rec.disponible_grupo = 0.0

    def _utilizado_propio(self, today):
        self.ensure_one()
        total = 0.0
        for obl in self.obligacion_ids.filtered(lambda o: o.state == 'vigente'):
            total += obl.currency_id._convert(obl.saldo_capital, self.currency_id, self.company_id, today)
        return total


class ObligacionLineaSub(models.Model):
    _name = 'promin.obligacion.linea.sub'
    _description = 'Sub producto de una línea de crédito'
    _order = 'linea_id, sequence, id'

    sequence = fields.Integer(default=10)
    linea_id = fields.Many2one('promin.obligacion.linea', string='Línea de crédito', required=True,
                               ondelete='cascade', index=True)
    name = fields.Char(string='Sub producto', required=True,
                       help='Ej.: LOCAL, IMPORTACION, CARTA FIANZA, F-NEGOCIABLE, FEC-LOCAL.')
    company_id = fields.Many2one(related='linea_id.company_id', store=True, string='Compañía')
    banco_id = fields.Many2one(related='linea_id.banco_id', store=True, string='Banco / entidad')
    currency_id = fields.Many2one(related='linea_id.currency_id', string='Moneda')
    monto_maximo = fields.Monetary(
        string='Utilización máxima', currency_field='currency_id',
        help='Monto máximo que puede utilizarse en este sub producto. En blanco o 0 = sin tope propio '
             '(solo rige el de la línea).')
    plazo_dias = fields.Integer(string='Plazo máximo (días)', aggregator='max')
    obligacion_ids = fields.One2many('promin.obligacion', 'sub_producto_id', string='Obligaciones')
    utilizado = fields.Monetary(string='Utilizado', currency_field='currency_id', compute='_compute_utilizado')
    monto_ajustado = fields.Monetary(
        string='Utilización máxima ajustada', currency_field='currency_id', compute='_compute_ajustado',
        help='En una línea mixta: la utilización máxima después de lo que este sub producto tomó prestado '
             'de otros (sube) o prestó a otros (baja). En una línea normal es igual a la utilización máxima.')
    disponible = fields.Monetary(
        string='Disponible', currency_field='currency_id', compute='_compute_ajustado',
        help='Utilización máxima ajustada menos lo utilizado. En una línea mixta se puede usar además lo no '
             'utilizado de los otros sub productos: vea el «Disponible» de la línea.')

    _name_linea_uniq = models.Constraint(
        'unique(linea_id, name)', 'El sub producto ya existe en esta línea de crédito.')

    @api.depends('obligacion_ids.saldo_capital', 'obligacion_ids.state')
    def _compute_utilizado(self):
        today = fields.Date.context_today(self)
        for rec in self:
            total = 0.0
            for obl in rec.obligacion_ids.filtered(lambda o: o.state == 'vigente'):
                total += obl.currency_id._convert(
                    obl.saldo_capital, rec.currency_id, rec.company_id, today)
            rec.utilizado = total

    @api.depends('utilizado', 'monto_maximo', 'sequence', 'linea_id.es_mixta',
                 'linea_id.sub_ids.utilizado', 'linea_id.sub_ids.monto_maximo', 'linea_id.sub_ids.sequence')
    def _compute_ajustado(self):
        for rec in self:
            ajustados = rec.linea_id._maximos_ajustados() if rec.linea_id else {}
            rec.monto_ajustado = ajustados.get(rec.id, rec.monto_maximo)
            rec.disponible = rec.monto_ajustado - rec.utilizado if rec.monto_maximo else 0.0
