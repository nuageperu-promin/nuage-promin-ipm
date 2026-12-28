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
        """Falla si un empleado que va a trabajar esta operación ya la ejecuta en otra orden de fabricación.

        «Ejecutando» = tiene una línea de tiempo abierta (sin fecha de fin) en una operación en progreso con el
        mismo nombre, de otra orden de fabricación. Se revisa al empleado que inicia y a los asignados.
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
                ('workorder_id.name', '=', wo.name),
                ('workorder_id.state', '=', 'progress'),
                ('workorder_id.production_id', '!=', wo.production_id.id),
            ], limit=1)
            if ocupado:
                otra = ocupado.workorder_id
                raise UserError(_(
                    '%(empleado)s ya está ejecutando la operación «%(operacion)s» en la orden de fabricación '
                    '%(orden)s (centro de trabajo %(centro)s).\n'
                    'No se puede iniciar esta operación hasta que se cambie el empleado o se pause la otra.',
                    empleado=ocupado.employee_id.name, operacion=wo.name,
                    orden=otra.production_id.name, centro=otra.workcenter_id.name))

    def button_start(self, *args, **kwargs):
        bypass = kwargs.get('bypass', args[1] if len(args) > 1 else False)
        if not bypass:
            self._promin_validar_empleado_operacion()
        return super().button_start(*args, **kwargs)
