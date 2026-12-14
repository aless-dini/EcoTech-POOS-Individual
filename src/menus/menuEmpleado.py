from datetime import date
from entradas import pedir_dato
from dominio.empleado import Empleado
from servicios import gestion_departamentos, gestion_empleados
from servicios.mi_cuenta import mi_ficha, actualizar_mis_datos
from servicios.permisos import exigir_admin
from servicios.indicadores import salario_en_uf
from menus.menuIndicadores import formato_pesos

def a_entero_positivo(valor):
    try:
        numero = int(valor)
    except ValueError:
        return None
    if numero >= 1:
        return numero
    return None

def pedir_entero(mensaje, minimo=1):
    while True:
        valor = input(mensaje).strip()
        try:
            numero = int(valor)
        except ValueError:
            print("Debe ingresar un número entero, intente de nuevo.")
            continue
        if numero < minimo:
            print(f"El número debe ser mayor o igual a {minimo}, intente de nuevo.")
            continue
        return numero

def pedir_correo(mensaje, id_actual=None):
    while True:
        correo = pedir_dato(mensaje, Empleado.validar_correo)
        existente = gestion_empleados.buscar_por_correo(correo)
        if existente is not None and existente.id != id_actual:
            print(f"El correo ya está registrado para {existente.nombre} (ID {existente.id}), ingrese otro.")
            continue
        return correo

def pedir_departamento(mensaje):
    while True:
        valor = input(mensaje).strip()
        if valor == "":
            return None
        id_departamento = a_entero_positivo(valor)
        if id_departamento is None:
            print("El id del departamento debe ser un número entero positivo, intente de nuevo.")
            continue
        if gestion_departamentos.buscar_por_id(id_departamento) is None:
            print("No existe un departamento con ese id, intente de nuevo.")
            continue
        return id_departamento

def avisar_sin_gerente(departamentos):
    for departamento in departamentos:
        print(f"El departamento '{departamento.nombre}' quedó sin gerente")

def ingresar_datos(id_actual=None):
    nombre = pedir_dato("\nNombre: ", Empleado.validar_nombre)
    direccion = pedir_dato("Dirección (calle y número): ", Empleado.validar_direccion)
    telefono = pedir_dato("Teléfono: ", Empleado.validar_telefono)
    correo = pedir_correo("Correo: ", id_actual)
    salario = pedir_dato("Salario: ", Empleado.validar_salario)
    inicioContrato = pedir_dato("Inicio contrato (DD-MM-AAAA): ", Empleado.validar_inicio_contrato)
    id_departamento = pedir_departamento("Id del departamento (Enter para dejarlo sin departamento): ")
    return nombre, direccion, telefono, correo, salario, inicioContrato, id_departamento

def registrar_empleado(usuario_actual):
    exigir_admin(usuario_actual)
    nombre, direccion, telefono, correo, salario, inicioContrato, id_departamento = ingresar_datos()

    empleado = Empleado(nombre, direccion, telefono, correo, salario, inicioContrato, id_departamento)
    if gestion_empleados.registrar(empleado) is not None:
        print(empleado.mostrar_datos())
        print("\nEmpleado registrado correctamente.")
    else:
        print("\nNo fue posible registrar el empleado.")

def actualizar_empleado(usuario_actual):
    exigir_admin(usuario_actual)
    idEmpleado = pedir_entero("Ingrese el id del empleado que desea actualizar: ")
    actual = gestion_empleados.obtener(idEmpleado)
    if actual is None:
        print("\nNo existe un empleado con ese id")
        return

    print("\nDatos actuales:")
    print(actual.agregar_descripcion())
    nombre, direccion, telefono, correo, salario, inicioContrato, id_departamento = ingresar_datos(idEmpleado)

    empleado = Empleado(nombre, direccion, telefono, correo, salario, inicioContrato, id_departamento, idEmpleado)

    actualizado, sin_gerente = gestion_empleados.actualizar(empleado)
    if actualizado:
        avisar_sin_gerente(sin_gerente)
        print(empleado.mostrar_datos())
        print("\nEmpleado actualizado correctamente")
    else:
        print("\nNo fue posible actualizar al empleado")

def eliminar_empleado(usuario_actual):
    exigir_admin(usuario_actual)
    idEmpleado = pedir_entero("Ingrese el id del empleado que desea eliminar: ")
    empleado = gestion_empleados.obtener(idEmpleado)
    if empleado is None:
        print("\nNo existe un empleado con ese id")
        return

    try:
        resultado = gestion_empleados.eliminar(usuario_actual, empleado)
    except ValueError as error:
        print(f"\n{error}")
        return

    for proyecto in resultado["proyectos"]:
        print(f"Quitado del proyecto '{proyecto.nombre}'")
    avisar_sin_gerente(resultado["sin_gerente"])
    if resultado["cuenta_eliminada"] is not None:
        print(f"Se eliminó la cuenta '{resultado['cuenta_eliminada'].nombre_usuario}' del empleado")

    if resultado["eliminado"]:
        print("\nEmpleado eliminado correctamente")
    else:
        print("\nNo fue posible eliminar al empleado")

def mostrar_lista(empleados):
    if not empleados:
        print("\nNo se encontraron empleados.")
        return
    for empleado in empleados:
        print(empleado.mostrar_datos())

def listar_empleados(usuario_actual):
    mostrar_lista(gestion_empleados.listar_todos(usuario_actual))

def listar_empleados_por_departamento(usuario_actual):
    exigir_admin(usuario_actual)
    idDepartamento = pedir_entero("Ingrese el id del departamento: ")
    mostrar_lista(gestion_empleados.listar_por_departamento(usuario_actual, idDepartamento))

def buscar_empleado_por_id(usuario_actual):
    exigir_admin(usuario_actual)
    idEmpleado = pedir_entero("Ingrese el id del empleado que desea buscar: ")

    empleado = gestion_empleados.buscar_por_id(usuario_actual, idEmpleado)
    if empleado is None:
        print("\nNo se encontró un empleado con ese id")
    else:
        print("\n" + empleado.agregar_descripcion())
        mostrar_salario_en_uf(usuario_actual, empleado)

def mostrar_salario_en_uf(usuario_actual, empleado):
    # Usa la UF de hoy guardada; si no está, la consulta a la API (con respaldo de la BD).
    monto_uf, uf, origen, mensaje = salario_en_uf(usuario_actual, empleado.salario)
    if monto_uf is None:
        print(f"Salario en UF: no disponible.\n{mensaje}")
        return
    print(f"Salario: ${formato_pesos(empleado.salario, 0)} = {formato_pesos(monto_uf)} UF "
          f"(UF del {uf.fecha}: ${formato_pesos(uf.valor)}, origen {origen})")
    if uf.fecha != date.today().isoformat():
        print(f"Aviso: no hay UF de hoy. {mensaje}")

def buscar_empleado_por_nombre(usuario_actual):
    exigir_admin(usuario_actual)
    nombre = pedir_dato("Ingrese el nombre del empleado que desea buscar: ", Empleado.validar_nombre)
    mostrar_lista(gestion_empleados.buscar_por_nombre(usuario_actual, nombre))

def mostrar_mi_ficha(usuario_actual):
    try:
        empleado = mi_ficha(usuario_actual)
    except (PermissionError, ValueError) as error:
        print(f"\n{error}")
        return
    print(empleado.mostrar_datos())
    mostrar_salario_en_uf(usuario_actual, empleado)

def editar_mis_datos(usuario_actual):
    nombre = pedir_dato("\nNuevo nombre: ", Empleado.validar_nombre)
    correo = pedir_correo("Nuevo correo: ", usuario_actual["empleado_id"])
    try:
        actualizado = actualizar_mis_datos(usuario_actual, nombre, correo)
    except (PermissionError, ValueError) as error:
        print(f"\n{error}")
        return
    if actualizado:
        print("\nSus datos se actualizaron correctamente")
    else:
        print("\nNo fue posible actualizar sus datos")
