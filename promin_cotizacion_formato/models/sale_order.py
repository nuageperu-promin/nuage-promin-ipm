# -*- coding: utf-8 -*-
import base64
from collections import OrderedDict

from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.tools import file_open

MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto',
         'septiembre', 'octubre', 'noviembre', 'diciembre']

# (clave, etiqueta impresa, palabras para reconocer el banco, cuenta en soles, cuenta en dólares).
# Las cuentas de la última pareja son las del formato entregado por PROMIN: se imprimen solo si la compañía
# no tiene registrada una cuenta de ese banco y esa moneda (Contabilidad > Configuración > Cuentas bancarias).
BANCOS = [
    ('bcp', 'BCP', ('bcp', 'crédito', 'credito'), '193-1185925-0-38', '193-1189629-1-62'),
    ('continental', 'CONTINENTAL', ('continental', 'bbva'), '0011-0380-0100016122', '0011-0380-0100016130'),
    ('scotiabank', 'SCOTIABANK', ('scotia',), '000-0222445', '000-0444935'),
    ('interbank', 'INTERBANK', ('interbank',), '200-3000333890', '200-3000333902'),
]

IMPORTANTE_DEFECTO = 'MATERIALES DE STOCK, SALVO VENTA PREVIA'

_IMG_CACHE = {}


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    promin_lugar_entrega = fields.Char(
        'Lugar de entrega', default='Sus almacenes de Lima',
        help='Texto libre. Se edita en el bloque Entrega y se imprime en «Condiciones de venta» '
             'del reporte Cotización PROMIN.')
    promin_tolerancia = fields.Char(
        'Tolerancia de cables', default='+/- 10%',
        help='Se imprime en «CABLES TOLERANCIA» del reporte Cotización PROMIN.')
    promin_nro_reqs = fields.Char(
        'N° de requerimientos', copy=True,
        help='Se imprime en «N° DE REQS» del reporte Cotización PROMIN.')
    promin_penalidad = fields.Char(
        'Penalidad', default='NO SE ACEPTAN PENALIDADES',
        help='Se imprime en «PENALIDAD» del reporte Cotización PROMIN.')
    promin_embalaje = fields.Char(
        'Embalaje', default='SEGÚN TIPO DE MATERIAL',
        help='Se imprime en «EMBALAJE» del reporte Cotización PROMIN.')
    promin_garantia = fields.Char(
        'Garantía', default='SEGÚN NUESTRAS CONDICIONES COMERCIALES',
        help='Se imprime en «GARANTIA» del reporte Cotización PROMIN.')
    promin_nota = fields.Char(
        'Nota', default='MONTO MINIMO DE OC US$1200.00 PARA SER ENTREGADO EN SUS ALMACENES',
        help='Se imprime en «NOTA» del reporte Cotización PROMIN.')
    promin_cables = fields.Char(
        'Cables', default='SUJETO A VARIACIÓN POR DIFERENCIAS DE PRECIOS DEL CU',
        help='Se imprime en «CABLES» del reporte Cotización PROMIN.')
    promin_adj_info_tecnica = fields.Char(
        'Adjunta informe técnico', copy=True,
        help='Se imprime en «ADJ.INF.TECNICO» del reporte Cotización PROMIN. Ej.: SI N° de Pag.1.')
    promin_terminos_url = fields.Char(
        'Términos de venta (enlace)',
        default='https://www.proveedoresmineros.com/terminos-y-condiciones/',
        help='Se imprime en «Condiciones de venta» del reporte Cotización PROMIN.')
    promin_cliente_id = fields.Many2one(
        'res.partner', string='Cliente (empresa)', compute='_compute_promin_cliente_id')
    promin_contacto_ids = fields.Many2many(
        'res.partner', 'promin_sale_order_contacto_rel', 'order_id', 'partner_id', string='Contactos',
        compute='_compute_promin_contacto_ids', store=True, readonly=False, copy=True,
        domain="[('parent_id', '=', promin_cliente_id), ('type', '=', 'contact')]",
        help='Contactos del cliente que se imprimen en el campo CONTACTO del reporte Cotización PROMIN. '
             'Pueden ser varios. Si no se elige ninguno se usa el contacto de la cotización.')
    promin_sin_precios = fields.Boolean(
        'Cotización sin precios', copy=True,
        help='Imprime el reporte Cotización PROMIN sin precios unitarios, importes ni totales '
             '(para mostrar los productos al cliente antes de fijar el precio). '
             'Mientras esté marcado no se puede confirmar el pedido.')
    promin_importante = fields.Text(
        'Importante', default=IMPORTANTE_DEFECTO,
        help='Línea «IMPORTANTE» del reporte Cotización PROMIN. Si hay varias líneas se imprimen una debajo de otra.')

    def action_confirm(self):
        if self.filtered('promin_sin_precios'):
            raise UserError(_(
                'La cotización %s está marcada como «Cotización sin precios». '
                'Desmarque esa opción y revise los precios antes de confirmar el pedido.',
                ', '.join(self.filtered('promin_sin_precios').mapped('name'))))
        return super().action_confirm()

    # ---- Datos para el reporte Cotización PROMIN -------------------------------------------

    def _promin_fecha_larga(self):
        """Fecha de la cotización como «12 de mayo del 2027»."""
        self.ensure_one()
        f = fields.Datetime.context_timestamp(self, self.date_order) if self.date_order else False
        if not f:
            return ''
        return '%d de %s del %d' % (f.day, MESES[f.month - 1], f.year)

    def _promin_moneda_nombre(self):
        self.ensure_one()
        nombre = {'USD': 'Dólares Americanos', 'PEN': 'Soles'}
        return nombre.get(self.currency_id.name, self.currency_id.name or '')

    def _promin_filas(self):
        """Filas del reporte, numeradas. Cada fila: {'tipo', 'n', 'line'}.

        tipo = 'producto' (lleva número de ítem), 'seccion' o 'nota'.
        """
        self.ensure_one()
        filas, n = [], 0
        for line in self._get_order_lines_to_report():
            if line.display_type == 'line_section' or line.display_type == 'line_subsection':
                filas.append({'tipo': 'seccion', 'n': 0, 'line': line})
            elif line.display_type == 'line_note':
                filas.append({'tipo': 'nota', 'n': 0, 'line': line})
            else:
                n += 1
                filas.append({'tipo': 'producto', 'n': n, 'line': line})
        return filas

    def _promin_plazos(self):
        """Plazos de entrega por ítem, agrupados por días: lista de textos.

        Ej.: «ITEM N° 1 y N° 3: 3 días hábiles.». Usa el campo «Plazo de entrega» de la línea.
        """
        self.ensure_one()
        grupos = OrderedDict()
        for fila in self._promin_filas():
            if fila['tipo'] != 'producto':
                continue
            dias = int(fila['line'].customer_lead or 0)
            if dias > 0:
                grupos.setdefault(dias, []).append(fila['n'])
        textos = []
        for dias, items in grupos.items():
            etiquetas = ['N° %d' % i for i in items]
            lista = etiquetas[0] if len(etiquetas) == 1 else (
                ', '.join(etiquetas[:-1]) + ' y ' + etiquetas[-1])
            textos.append('ITEM %s: %d %s hábiles.' % (lista, dias, 'día' if dias == 1 else 'días'))
        return textos

    def _promin_igv_etiqueta(self):
        """«IGV (18%)» a partir de los impuestos de las líneas."""
        self.ensure_one()
        tasas = [t.amount for t in self.order_line.tax_ids if t.amount_type == 'percent']
        if not tasas:
            return 'IGV'
        tasa = max(set(tasas), key=tasas.count)
        return 'IGV (%s%%)' % (('%g' % tasa))

    def _promin_cuentas_bancos(self):
        """Cuentas por banco (BCP, Continental, Scotiabank, Interbank) en Soles y Dólares.

        Lee las cuentas bancarias de la compañía y reconoce el banco por su nombre (la cuenta sin moneda cuenta
        como Soles). Si la compañía no tiene registrada la de un banco y moneda, usa la del formato de PROMIN.
        """
        self.ensure_one()
        cuentas = self.company_id.partner_id.bank_ids.sudo()
        tiene_moneda = 'currency_id' in self.env['res.partner.bank']._fields
        resultado = []
        for clave, etiqueta, palabras, def_soles, def_dolares in BANCOS:
            del_banco = cuentas.filtered(
                lambda c: c.bank_id and any(p in (c.bank_id.name or '').lower() for p in palabras))

            def numero(moneda, defecto):
                for c in del_banco:
                    mon = (c.currency_id.name if tiene_moneda and c.currency_id else 'PEN')
                    if mon == moneda and c.acc_number:
                        return c.acc_number
                return defecto
            resultado.append({'banco': clave, 'etiqueta': etiqueta,
                              'soles': numero('PEN', def_soles), 'dolares': numero('USD', def_dolares)})
        return resultado

    @api.depends('partner_id')
    def _compute_promin_cliente_id(self):
        for order in self:
            order.promin_cliente_id = order.partner_id.commercial_partner_id

    def _promin_contactos_por_defecto(self):
        """Persona de la empresa si el cliente es una persona; si el cliente es la empresa, todos sus contactos."""
        self.ensure_one()
        partner = self.partner_id
        if not partner:
            return self.env['res.partner']
        if not partner.is_company and partner.parent_id:
            return partner
        return partner.child_ids.filtered(lambda c: c.type == 'contact' and c.active)

    @api.depends('partner_id')
    def _compute_promin_contacto_ids(self):
        for order in self:
            order.promin_contacto_ids = order._promin_contactos_por_defecto()

    def _promin_cliente_contacto(self):
        """(Cliente, Contacto): si el cliente de la cotización es una persona de una empresa, la empresa es el
        cliente y la persona el contacto."""
        self.ensure_one()
        partner = self.partner_id
        if partner and not partner.is_company and partner.parent_id:
            cliente, contacto = partner.parent_id.name or '', partner.name or ''
        else:
            cliente, contacto = (partner.name or ''), ''
        contactos = [c.name for c in self.promin_contacto_ids if c.name]
        if contactos:
            contacto = ' / '.join(contactos)
        return cliente, contacto

    def _promin_titulo_documento(self):
        """«PEDIDO» una vez confirmada la cotización; «COTIZACION» mientras no."""
        self.ensure_one()
        return 'PEDIDO' if self.state in ('sale', 'done') else 'COTIZACION'

    def _promin_fecha_corta(self):
        """Fecha de emisión como dd/mm/aa (ej. 16/12/26)."""
        self.ensure_one()
        f = fields.Datetime.context_timestamp(self, self.date_order) if self.date_order else False
        return f.strftime('%d/%m/%y') if f else ''

    def _promin_monto(self, valor):
        """Monto con miles y dos decimales (sin símbolo: la moneda va en el encabezado)."""
        return '{:,.2f}'.format(valor or 0.0)

    def _promin_t_entrega(self, line):
        """Plazo de entrega de la línea: «3 DIAS» (vacío si no tiene)."""
        dias = int(line.customer_lead or 0)
        return ('%d %s' % (dias, 'DIA' if dias == 1 else 'DIAS')) if dias > 0 else ''

    def _promin_marca(self, product):
        """Marca del producto (campo de promin_producto_clasificacion, si está instalado)."""
        if product and 'promin_marca_id' in product.product_tmpl_id._fields:
            return product.product_tmpl_id.promin_marca_id.name or ''
        return ''

    def _promin_num(self, valor):
        """Cantidad sin ceros sobrantes: 100 → «100», 2.5 → «2.5»."""
        texto = ('%.2f' % (valor or 0.0)).rstrip('0').rstrip('.')
        return texto or '0'

    def _promin_telefono(self, partner):
        """Teléfono del contacto (usa móvil solo si el campo existe en esta versión)."""
        if not partner:
            return ''
        if partner.phone:
            return partner.phone
        return partner.mobile if 'mobile' in partner._fields and partner.mobile else ''

    def _promin_atencion(self):
        """Persona de atención del cliente que se imprime en «Atención:»."""
        self.ensure_one()
        return ''

    def _promin_validez_dias(self):
        """Días de validez: desde la fecha de la cotización hasta el vencimiento."""
        self.ensure_one()
        if not self.validity_date or not self.date_order:
            return 0
        fecha = fields.Datetime.context_timestamp(self, self.date_order).date()
        return max((self.validity_date - fecha).days, 0)

    def _promin_img(self, nombre, extension='png'):
        """Imagen del módulo como data URI (no depende de que wkhtmltopdf alcance el servidor)."""
        clave = '%s.%s' % (nombre, extension)
        if clave not in _IMG_CACHE:
            ruta = 'promin_cotizacion_formato/static/img/%s' % clave
            mime = 'image/jpeg' if extension in ('jpg', 'jpeg') else 'image/png'
            with file_open(ruta, 'rb') as f:
                _IMG_CACHE[clave] = 'data:%s;base64,' % mime + base64.b64encode(f.read()).decode()
        return _IMG_CACHE[clave]

    def _promin_precio_neto(self, line):
        """Precio unitario sin IGV (importe de la línea / cantidad), coherente con el Importe."""
        if line.product_uom_qty:
            return line.price_subtotal / line.product_uom_qty
        return line.price_unit
