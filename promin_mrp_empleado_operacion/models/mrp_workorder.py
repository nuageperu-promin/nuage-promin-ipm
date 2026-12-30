# -*- coding: utf-8 -*-
# Copyright (c) 2026 NUAGE PERU SAC
from odoo import _, models
from odoo.exceptions import UserError


class MrpWorkorder(models.Model):
    _inherit = 'mrp.workorder'

    def _promin_empleado_que_inicia(self):
        """Empleado que pulsa Inicio: el de la sesión en Shop Floor; si no, el empleado del usuario."""
        Employee = self.env['hr.employee']
        if self.env.context.get('mrp_display'):
            # get_session_owner() puede devolver un id (entero), un empleado o False según la versión
            dueno = Employee.get_session_owner()
            if isinstance(dueno, models.BaseModel):
                return dueno
            return Employee.browse(dueno) if dueno else Employee
        return self.env.user.employee_id

    def _promin_validar_empleado_operacion(self):
        """Falla si un empleado que va a trabajar esta operación ya está ejecutando CUALQUIER operación de otra
        orden de fabricación (un trabajador, una sola orden de fabricación a la vez).

        «Ejecutando» = tiene una línea de tiempo abierta (sin fecha de fin) en una operación en progreso de otra
        orden. Al pausar o terminar la operación la línea se cierra y el empleado queda libre. Se revisa al
        empleado que inicia y a los asignados.
        """
        Tiempo = self.env['mrp.workcenter.productivity'].sudo()
        quien_inicia = self._promin_empleado_que_inicia()
        for wo in self:
            empleados = quien_inicia | wo.employee_assigned_ids
            if not empleados:
                continue
            ocupado = Tiempo.search([
                ('employee_id', 'in', empleados.ids),
                ('date_end', '=', False),
                ('workorder_id', '!=', wo.id),
                ('workorder_id.state', '=', 'progress'),
                ('workorder_id.production_id', '!=', wo.production_id.id),
            ], limit=1)
            if ocupado:
                otra = ocupado.workorder_id
                raise UserError(_(
                    '%(empleado)s ya está trabajando en la orden de fabricación %(orden)s '
                    '(operación «%(operacion)s», centro de trabajo %(centro)s).\n'
                    'Un trabajador solo puede estar en una orden de fabricación a la vez: '
                    'pause o termine esa operación, o use otro empleado.',
                    empleado=ocupado.employee_id.name, operacion=otra.name,
                    orden=otra.production_id.name, centro=otra.workcenter_id.name))

    def button_start(self, *args, **kwargs):
        bypass = kwargs.get('bypass', args[1] if len(args) > 1 else False)
        if not bypass:
            self._promin_validar_empleado_operacion()
        return super().button_start(*args, **kwargs)
