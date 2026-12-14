from persistencia.empleado_dao import EmpleadoDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registroTiempo_dao import RegistroTiempoDAO
from servicios.registros import esta_asignado

# Reglas de los proyectos. El menú pregunta y muestra; aquí se decide y se guarda.
# Los errores de las reglas se informan con ValueError (el menú muestra el mensaje).


def buscar_por_id(id_proyecto):
    return ProyectoDAO.buscar_por_id(id_proyecto)


def listar_todos():
    return ProyectoDAO.listar_todos()


def crear(proyecto):
    return ProyectoDAO.insertar(proyecto)


def actualizar(proyecto):
    return ProyectoDAO.actualizar(proyecto)


def eliminar(proyecto):
    if RegistroTiempoDAO.listar_por_proyecto(proyecto.id):
        raise ValueError("No se puede eliminar un proyecto que tiene horas registradas")
    for empleado in EmpleadoDAO.listar_por_proyecto(proyecto.id):
        ProyectoDAO.quitar_empleado(proyecto.id, empleado.id)
    return ProyectoDAO.eliminar(proyecto.id)


def resumen(proyecto):
    # Devuelve (cantidad de empleados, horas registradas).
    empleados = EmpleadoDAO.listar_por_proyecto(proyecto.id)
    horas = sum(float(r.horas) for r in RegistroTiempoDAO.listar_por_proyecto(proyecto.id))
    return len(empleados), horas


def asignar_empleado(proyecto, empleado):
    if esta_asignado(empleado.id, proyecto.id):
        raise ValueError("El empleado ya está asignado a este proyecto")
    return ProyectoDAO.asignar_empleado(proyecto.id, empleado.id)


def quitar_empleado(id_proyecto, id_empleado):
    return ProyectoDAO.quitar_empleado(id_proyecto, id_empleado)
