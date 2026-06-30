from datetime import date, datetime, timedelta
from decimal import Decimal

from .mongo import get_collection, next_collection_sequence


def _to_date(value):
    if isinstance(value, datetime):
        return value.date()
    return value


def has_active_subscription(usuario_id):
    subscription = get_active_subscription(usuario_id)
    fecha_fin = subscription.get("fechaFin") if subscription else None
    return bool(fecha_fin and _to_date(fecha_fin) >= date.today())


def get_active_subscription(usuario_id):
    if not usuario_id:
        return None
    subscription = get_collection("Suscripcion").find_one(
        {"usuarioId": usuario_id, "estado": "Activa"},
        sort=[("fechaFin", -1), ("fechaCreacion", -1)],
    )
    if not subscription:
        return None
    fecha_fin = subscription.get("fechaFin")
    return subscription if fecha_fin and _to_date(fecha_fin) >= date.today() else None


def get_latest_subscription(usuario_id):
    if not usuario_id:
        return None
    return get_collection("Suscripcion").find_one(
        {"usuarioId": usuario_id},
        sort=[("fechaCreacion", -1)],
    )


def calculate_end_date(tipo_plan, start_date=None):
    start_date = start_date or date.today()
    if tipo_plan == "Trimestral":
        return start_date + timedelta(days=90)
    if tipo_plan == "Anual":
        return start_date + timedelta(days=365)
    return start_date + timedelta(days=30)


def plan_price(tipo_plan):
    prices = {
        "Mensual": Decimal("5.99"),
        "Trimestral": Decimal("14.99"),
        "Anual": Decimal("49.99"),
    }
    return prices.get(tipo_plan, Decimal("5.99"))


def create_notification(usuario_id, titulo, mensaje, tipo="info", referencia_tipo=None, referencia_id=None):
    notification_id = next_collection_sequence("notificaciones.notificacionId", "Notificacion", "notificacionId")
    get_collection("Notificacion").insert_one(
        {
            "_id": notification_id,
            "notificacionId": notification_id,
            "usuarioId": usuario_id,
            "titulo": titulo,
            "mensaje": mensaje,
            "tipo": tipo,
            "leida": False,
            "fechaCreacion": datetime.utcnow(),
            "referenciaTipo": referencia_tipo,
            "referenciaId": referencia_id,
        }
    )
    return True


def list_notifications(usuario_id, limit=20):
    if not usuario_id:
        return []
    return list(
        get_collection("Notificacion")
        .find({"usuarioId": usuario_id})
        .sort("fechaCreacion", -1)
        .limit(int(limit))
    )


def mark_notifications_as_read(usuario_id):
    if usuario_id:
        get_collection("Notificacion").update_many(
            {"usuarioId": usuario_id, "leida": False},
            {"$set": {"leida": True}},
        )
