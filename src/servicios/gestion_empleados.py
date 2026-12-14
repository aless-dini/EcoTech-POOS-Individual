from persistencia.empleado_dao import EmpleadoDAO
from persistencia.proyecto_dao import ProyectoDAO
from persistencia.registroTiempo_dao import RegistroTiempoDAO
from persistencia.usuario_dao import UsuarioDAO
from servicios import gestion_departamentos
from servicios.permisos import exigir_admin


# Consultas sobre otros empleados: solo el administrador.
# El empleado consulta sus propios datos desde servicios/mi_cuenta.py.

def listar_todos(sesion):
    exigir_admin(sesion)
    return EmpleadoDAO.listar_todos()


def listar_por_departamento(sesion, id_departamento):
    exigir_admin(sesion)
    return EmpleadoDAO.listar_por_departamento(id_departamento)


def listar_por_proyecto(sesion, id_proyecto):
    exigir_admin(sesion)
    return EmpleadoDAO.listar_por_proyecto(id_proyecto)


def buscar_por_id(sesion, id_empleado):
    exigir_admin(sesion)
    return EmpleadoDAO.buscar_por_id(id_empleado)


def buscar_por_nombre(sesion, nombre):
    exigir_admin(sesion)
    return EmpleadoDAO.buscar_por_nombre(nombre)


# Operaciones que usan los menús. El permiso lo revisa el menú antes de llamarlas
# (también las usa el empleado para su propia cuenta, por eso no piden sesión).

def obtener(id_empleado):
    return EmpleadoDAO.buscar_por_id(id_empleado)


def buscar_por_correo(correo):
    return EmpleadoDAO.buscar_por_correo(correo)


def registrar(empleado):
    return EmpleadoDAO.insertar(empleado)


def actualizar(empleado):
    # Devuelve (actualizado, departamentos que quedaron sin gerente).
    if not EmpleadoDAO.actualizar(empleado):
        return False, []
    return True, gestion_departamentos.quitar_gerencias(empleado.id, excepto=empleado.id_departamento)


def eliminar(sesion, empleado):
    """
    Elimina un empleado y lo que depende de él: sus asignaciones a proyectos,
    sus gerencias y su cuenta de usuario. No se puede eliminar el empleado de la
    sesión actual ni uno con horas registradas (ValueError).
    Devuelve un diccionario con lo que se hizo, para que el menú lo muestre.
    """
    if empleado.id == sesion["empleado_id"]:
        raise ValueError("No puede eliminar el empleado de la cuenta con la que inició sesión")
    if RegistroTiempoDAO.listar_por_empleado(empleado.id):
        raise ValueError("No se puede eliminar un empleado que tiene horas registradas")

    proyectos = ProyectoDAO.listar_por_empleado(empleado.id)
    for proyecto in proyectos:
        ProyectoDAO.quitar_empleado(proyecto.id, empleado.id)

    sin_gerente = gestion_departamentos.quitar_gerencias(empleado.id)

    usuario = UsuarioDAO.buscar_por_empleado(empleado.id)
    cuenta_eliminada = usuario if usuario is not None and UsuarioDAO.eliminar(usuario.id) else None

    return {
        "proyectos": proyectos,
        "sin_gerente": sin_gerente,
        "cuenta_eliminada": cuenta_eliminada,
        "eliminado": EmpleadoDAO.eliminar(empleado.id),
    }
