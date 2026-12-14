from persistencia.usuario_dao import UsuarioDAO

# Consultas y bajas de cuentas de usuario (administración).
# Crear cuentas, cambiar claves y roles está en servicios/autenticacion.py.


def buscar_por_id(id_usuario):
    return UsuarioDAO.buscar_por_id(id_usuario)


def listar_todos():
    return UsuarioDAO.listar_todos()


def validar_eliminacion(sesion, usuario):
    if usuario.id == sesion["id"]:
        raise ValueError("No puede eliminar la cuenta con la que inició sesión")


def eliminar(usuario):
    return UsuarioDAO.eliminar(usuario.id)
