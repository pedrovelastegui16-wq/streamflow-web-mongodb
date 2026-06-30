from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect


# Valida que exista una sesion StreamFlow antes de entrar a la vista.
def session_login_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.session.get("usuarioId"):
            messages.warning(request, "Inicia sesión para continuar.")
            return redirect("login")
        return view_func(request, *args, **kwargs)

    return _wrapped


# Restringe vistas segun el tipo de usuario guardado en sesion.
def role_required(*roles):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            current_role = request.session.get("tipoUsuario")
            if current_role not in roles:
                messages.error(request, "No tienes permisos para acceder a esta sección.")
                return redirect("dashboard_router")
            return view_func(request, *args, **kwargs)

        return _wrapped

    return decorator
