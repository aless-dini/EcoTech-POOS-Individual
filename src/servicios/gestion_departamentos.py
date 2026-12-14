from dominio.departamento import Departamento
from persistencia.departamento_dao import DepartamentoDAO
from persistencia.empleado_dao import EmpleadoDAO

# Reglas de los departamentos. El menú pregunta y muestra; aquí se decide y se guarda.
# Los errores de las reglas se informan con ValueError (el menú muestra el mensaje).


def buscar_por_id(id_departamento):
    return DepartamentoDAO.buscar_por_id(id_departamento)


def validar_nombre_libre(nombre, id_actual=None):
    nombre = Departamento.validar_nombre(nombre)
    existente = DepartamentoDAO.buscar_por_nombre(nombre)
    if existente is not None and existente.id != id_actual:
        raise ValueError(f"Ya existe el departamento '{nombre}'.")
    return nombre


def crear(departamento):
    return DepartamentoDAO.insertar(departamento)


def actualizar(departamento):
    return DepartamentoDAO.actualizar(departamento)


def empleados_de(id_departamento):
    return EmpleadoDAO.listar_por_departamento(id_departamento)


def eliminar(departamento):
    if EmpleadoDAO.listar_por_departamento(departamento.id):
        raise ValueError("No se puede eliminar un departamento que tiene empleados, primero quítelos del departamento")
    return DepartamentoDAO.eliminar(departamento.id)


def quitar_gerencias(id_empleado, excepto=None):
    # Un empleado solo puede ser gerente del departamento al que pertenece.
    # Devuelve los departamentos que quedaron sin gerente.
    sin_gerente = []
    for departamento in DepartamentoDAO.listar_todos():
        if departamento.id_gerente == id_empleado and departamento.id != excepto:
            departamento.id_gerente = None
            DepartamentoDAO.actualizar(departamento)
            sin_gerente.append(departamento)
    return sin_gerente


def agregar_empleado(empleado, departamento):
    # Devuelve (agregado, departamentos que quedaron sin gerente).
    if empleado.id_departamento == departamento.id:
        raise ValueError("El empleado ya pertenece a este departamento")
    if not EmpleadoDAO.asignar_departamento(empleado.id, departamento.id):
        return False, []
    return True, quitar_gerencias(empleado.id, excepto=departamento.id)


def quitar_empleado(empleado, departamento):
    # Devuelve (quitado, el departamento quedó sin gerente).
    if empleado.id_departamento != departamento.id:
        raise ValueError("El empleado no pertenece a este departamento")
    if not EmpleadoDAO.asignar_departamento(empleado.id, None):
        return False, False
    if departamento.id_gerente == empleado.id:
        departamento.id_gerente = None
        DepartamentoDAO.actualizar(departamento)
        return True, True
    return True, False
