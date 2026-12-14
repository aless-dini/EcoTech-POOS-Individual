from dominio.proyecto import Proyecto
from entradas import pedir_dato, pedir_opcional
from menus.menuEmpleado import pedir_entero, mostrar_lista
from servicios.registros import validar_inicio_proyecto
from servicios import gestion_empleados, gestion_proyectos
from servicios.mi_cuenta import mis_proyectos
from servicios.permisos import exigir_admin

# Las funciones de administración comprueban el permiso antes de usar los servicios,
# aunque el menú ya oculte la opción (el PermissionError lo muestra el menú principal).

def pedir_proyecto_existente(mensaje):
    idProyecto = pedir_entero(mensaje)
    proyecto = gestion_proyectos.buscar_por_id(idProyecto)
    if proyecto is None:
        print("\nNo existe un proyecto con ese id")
    return proyecto

def crear_proyecto(usuario_actual):
    exigir_admin(usuario_actual)
    nombre = pedir_dato("\nNombre del proyecto: ", Proyecto.validar_nombre)
    descripcion = pedir_dato("Descripción: ", Proyecto.validar_descripcion)
    fechaInicio = pedir_dato("Fecha de inicio (DD-MM-AAAA): ", Proyecto.validar_fecha_inicio)

    proyecto = Proyecto(nombre, descripcion, fechaInicio)
    if gestion_proyectos.crear(proyecto) is not None:
        print(f"\nProyecto '{proyecto.nombre}' creado correctamente con id {proyecto.id}")
    else:
        print("\nNo fue posible crear el proyecto")

def editar_proyecto(usuario_actual):
    exigir_admin(usuario_actual)
    proyecto = pedir_proyecto_existente("Ingrese el id del proyecto que desea editar: ")
    if proyecto is None:
        return

    print("\nDatos actuales:")
    print(f"Id: {proyecto.id} | Nombre: {proyecto.nombre} | Inicio: {proyecto.fechaInicio}")
    print(f"Descripción: {proyecto.descripcion}")

    nombre = pedir_opcional(f"\nNuevo nombre (Enter para mantener '{proyecto.nombre}'): ", Proyecto.validar_nombre)
    if nombre:
        proyecto.nombre = nombre

    descripcion = pedir_opcional("Nueva descripción (Enter para mantener la actual): ", Proyecto.validar_descripcion)
    if descripcion:
        proyecto.descripcion = descripcion

    if input("¿Cambiar la fecha de inicio? (s/n): ").strip().lower() == "s":
        proyecto.fechaInicio = pedir_dato(
            "Nueva fecha de inicio (DD-MM-AAAA): ",
            lambda valor: validar_inicio_proyecto(proyecto.id, Proyecto.validar_fecha_inicio(valor)),
        )

    if gestion_proyectos.actualizar(proyecto):
        print("\nProyecto actualizado correctamente")
    else:
        print("\nNo fue posible actualizar el proyecto")

def eliminar_proyecto(usuario_actual):
    exigir_admin(usuario_actual)
    proyecto = pedir_proyecto_existente("Ingrese el id del proyecto que desea eliminar: ")
    if proyecto is None:
        return

    try:
        eliminado = gestion_proyectos.eliminar(proyecto)
    except ValueError as error:
        print(f"\n{error}")
        return

    if eliminado:
        print("\nProyecto eliminado correctamente")
    else:
        print("\nNo fue posible eliminar el proyecto")

def mostrar_proyectos(proyectos, sin_resultados):
    if not proyectos:
        print(f"\n{sin_resultados}")
        return
    for proyecto in proyectos:
        print(f"\nId {proyecto.id}, Nombre {proyecto.nombre}, Inicio {proyecto.fechaInicio}")

def listar_proyectos(usuario_actual):
    exigir_admin(usuario_actual)
    mostrar_proyectos(gestion_proyectos.listar_todos(), "No hay proyectos registrados.")

def mostrar_mis_proyectos(usuario_actual):
    mostrar_proyectos(mis_proyectos(usuario_actual), "No está asignado a ningún proyecto.")

def buscar_proyecto_por_id(usuario_actual):
    exigir_admin(usuario_actual)
    proyecto = pedir_proyecto_existente("Ingrese el id del proyecto que desea buscar: ")
    if proyecto is None:
        return

    cantidad_empleados, horas = gestion_proyectos.resumen(proyecto)
    print(f"\nProyecto {proyecto.nombre} (ID {proyecto.id})")
    print(f"Descripción: {proyecto.descripcion}")
    print(f"Inicio: {proyecto.fechaInicio} | Empleados: {cantidad_empleados} | Horas registradas: {horas:g}")

def asignar_empleado_proyecto(usuario_actual):
    exigir_admin(usuario_actual)
    proyecto = pedir_proyecto_existente("Ingrese el id del proyecto: ")
    if proyecto is None:
        return

    idEmpleado = pedir_entero("Ingrese el id del empleado que desea asignar: ")
    empleado = gestion_empleados.obtener(idEmpleado)
    if empleado is None:
        print("\nNo existe un empleado con ese id")
        return

    try:
        asignado = gestion_proyectos.asignar_empleado(proyecto, empleado)
    except ValueError as error:
        print(f"\n{error}")
        return
    if asignado:
        print(f"\nEmpleado {empleado.nombre} asignado al proyecto '{proyecto.nombre}'")
    else:
        print("\nNo fue posible asignar el empleado al proyecto")

def quitar_empleado_proyecto(usuario_actual):
    exigir_admin(usuario_actual)
    proyecto = pedir_proyecto_existente("Ingrese el id del proyecto: ")
    if proyecto is None:
        return

    idEmpleado = pedir_entero("Ingrese el id del empleado que desea quitar: ")
    if gestion_proyectos.quitar_empleado(proyecto.id, idEmpleado):
        print(f"\nEmpleado quitado del proyecto '{proyecto.nombre}'")
    else:
        print("\nEse empleado no está asignado a este proyecto")

def listar_empleados_proyecto(usuario_actual):
    exigir_admin(usuario_actual)
    proyecto = pedir_proyecto_existente("Ingrese el id del proyecto: ")
    if proyecto is None:
        return

    mostrar_lista(gestion_empleados.listar_por_proyecto(usuario_actual, proyecto.id))
