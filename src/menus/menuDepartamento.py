from dominio.departamento import Departamento
from entradas import pedir_dato, pedir_opcional
from servicios import gestion_departamentos, gestion_empleados
from servicios.mi_cuenta import mi_departamento
from servicios.permisos import exigir_admin
from menus.menuEmpleado import (
    pedir_entero, mostrar_lista, a_entero_positivo, avisar_sin_gerente,
)

# Las funciones de administración comprueban el permiso antes de usar los servicios,
# aunque el menú ya oculte la opción (el PermissionError lo muestra el menú principal).

def pedir_departamento_existente(mensaje):
    idDepartamento = pedir_entero(mensaje)
    departamento = gestion_departamentos.buscar_por_id(idDepartamento)
    if departamento is None:
        print("\nNo existe un departamento con ese id")
    return departamento

def validar_nombre_libre(nombre, id_actual=None):
    return gestion_departamentos.validar_nombre_libre(nombre, id_actual)

def pedir_gerente(mensaje):
    while True:
        valor = input(mensaje).strip()
        if valor == "":
            return None
        id_gerente = a_entero_positivo(valor)
        if id_gerente is None:
            print("El id del gerente debe ser un número entero positivo, intente de nuevo.")
            continue
        if gestion_empleados.obtener(id_gerente) is None:
            print("No existe un empleado con ese id, intente de nuevo.")
            continue
        return id_gerente

def crear_departamento(usuario_actual):
    exigir_admin(usuario_actual)
    nombre = pedir_dato("\nNombre del departamento: ", validar_nombre_libre)
    id_gerente = pedir_gerente("Id del empleado gerente (Enter para dejarlo sin gerente): ")

    departamento = Departamento(nombre, id_gerente)
    if gestion_departamentos.crear(departamento) is not None:
        print(f"\nDepartamento '{departamento.nombre}' creado correctamente con id {departamento.id}")
    else:
        print("\nNo fue posible crear el departamento")

def eliminar_departamento(usuario_actual):
    exigir_admin(usuario_actual)
    departamento = pedir_departamento_existente("Ingrese el id del departamento que desea eliminar: ")
    if departamento is None:
        return

    try:
        eliminado = gestion_departamentos.eliminar(departamento)
    except ValueError as error:
        print(f"\n{error}")
        return

    if eliminado:
        print("\nDepartamento eliminado correctamente")
    else:
        print("\nNo fue posible eliminar el departamento")

def agregar_empleado_departamento(usuario_actual):
    exigir_admin(usuario_actual)
    departamento = pedir_departamento_existente("Ingrese el id del departamento: ")
    if departamento is None:
        return

    idEmpleado = pedir_entero("Ingrese el id del empleado que desea agregar: ")
    empleado = gestion_empleados.obtener(idEmpleado)
    if empleado is None:
        print("\nNo existe un empleado con ese id")
        return

    try:
        agregado, sin_gerente = gestion_departamentos.agregar_empleado(empleado, departamento)
    except ValueError as error:
        print(f"\n{error}")
        return
    if agregado:
        print(f"\nEmpleado {empleado.nombre} agregado al departamento '{departamento.nombre}'")
        avisar_sin_gerente(sin_gerente)
    else:
        print("\nNo fue posible agregar el empleado al departamento")

def quitar_empleado_departamento(usuario_actual):
    exigir_admin(usuario_actual)
    departamento = pedir_departamento_existente("Ingrese el id del departamento: ")
    if departamento is None:
        return

    idEmpleado = pedir_entero("Ingrese el id del empleado que desea quitar: ")
    empleado = gestion_empleados.obtener(idEmpleado)
    if empleado is None:
        print("\nNo existe un empleado con ese id")
        return

    try:
        quitado, quedo_sin_gerente = gestion_departamentos.quitar_empleado(empleado, departamento)
    except ValueError as error:
        print(f"\n{error}")
        return
    if quitado:
        print(f"\nEmpleado {empleado.nombre} quitado del departamento '{departamento.nombre}'")
        if quedo_sin_gerente:
            print("El departamento quedó sin gerente")
    else:
        print("\nNo fue posible quitar el empleado del departamento")

def listar_empleados_departamento(usuario_actual):
    exigir_admin(usuario_actual)
    departamento = pedir_departamento_existente("Ingrese el id del departamento: ")
    if departamento is None:
        return

    mostrar_lista(gestion_empleados.listar_por_departamento(usuario_actual, departamento.id))

def ver_cantidad_empleados(usuario_actual):
    exigir_admin(usuario_actual)
    departamento = pedir_departamento_existente("Ingrese el id del departamento: ")
    if departamento is None:
        return

    for empleado in gestion_departamentos.empleados_de(departamento.id):
        departamento.agregar_empleado(empleado)
    print(f"\nEl departamento '{departamento.nombre}' tiene {departamento.cantidad_empleados()} empleado(s)")

def mostrar_mi_departamento(usuario_actual):
    departamento = mi_departamento(usuario_actual)
    if departamento is None:
        print("\nNo pertenece a ningún departamento.")
        return
    print(f"\nId {departamento.id}, Departamento {departamento.nombre}")

def editar_departamento(usuario_actual):
    exigir_admin(usuario_actual)
    departamento = pedir_departamento_existente("Ingrese el id del departamento que desea editar: ")
    if departamento is None:
        return

    if departamento.id_gerente is None:
        gerente = "Sin gerente"
    else:
        empleado = gestion_empleados.obtener(departamento.id_gerente)
        gerente = f"{empleado.nombre} (id {empleado.id})" if empleado else departamento.id_gerente

    print("\nDatos actuales:")
    print(f"Id: {departamento.id} | Nombre: {departamento.nombre} | Gerente: {gerente}")

    nombre = pedir_opcional(f"\nNuevo nombre (Enter para mantener '{departamento.nombre}'): ",
                            lambda valor: validar_nombre_libre(valor, departamento.id))
    if nombre:
        departamento.nombre = nombre

    while True:
        valor = input("Id del nuevo gerente (Enter para mantener el actual, 0 para dejarlo sin gerente): ").strip()
        if valor == "":
            break
        if valor == "0":
            departamento.id_gerente = None
            break
        id_gerente = a_entero_positivo(valor)
        if id_gerente is None:
            print("El id del gerente debe ser un número entero positivo, intente de nuevo.")
            continue
        empleado = gestion_empleados.obtener(id_gerente)
        if empleado is None:
            print("No existe un empleado con ese id, intente de nuevo.")
            continue
        if empleado.id_departamento != departamento.id:
            print("El gerente debe pertenecer a este departamento, intente de nuevo.")
            continue
        departamento.id_gerente = empleado.id
        break

    if gestion_departamentos.actualizar(departamento):
        print("\nDepartamento actualizado correctamente")
    else:
        print("\nNo fue posible actualizar el departamento")
