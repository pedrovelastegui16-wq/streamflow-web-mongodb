from .utils import get_active_subscription, list_notifications


# Expone datos basicos de sesion, plan y notificaciones en todas las plantillas.
def streamflow_session(request):
    usuario_id = request.session.get("usuarioId")
    active_subscription = get_active_subscription(usuario_id) if usuario_id else None
    notifications = list_notifications(usuario_id, limit=5) if usuario_id else []
    return {
        "session_user": {
            "usuarioId": usuario_id,
            "nombre": request.session.get("nombre"),
            "email": request.session.get("email"),
            "tipoUsuario": request.session.get("tipoUsuario"),
        },
        "current_role": request.session.get("tipoUsuario"),
        "current_plan": active_subscription.get("tipoPlan") if active_subscription else "Free",
        "is_premium_user": bool(active_subscription),
        "navbar_notifications": notifications,
        "has_notification_table": True,
    }
