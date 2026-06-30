from datetime import date, datetime
from decimal import Decimal

from decouple import config


_client = None


MONGO_COLLECTIONS = {
    "Usuario": "usuarios",
    "Suscripcion": "suscripciones",
    "Playlist": "playlists",
    "PlaylistCancion": "playlist_canciones",
    "LikeCancion": "likes_canciones",
    "UsuarioArtista": "usuarios_artistas",
    "Recomendacion": "recomendaciones",
    "Notificacion": "notificaciones",
    "Disquera": "disqueras",
    "Artista": "artistas",
    "Album": "albumes",
    "Cancion": "canciones",
    "Genero": "generos",
    "CancionGenero": "canciones_generos",
    "Pago": "pagos",
    "Reproduccion": "reproducciones",
    "Regalia": "regalias",
    "Counter": "counters",
}


def get_mongo_client():
    global _client
    if _client is None:
        from pymongo import MongoClient

        _client = MongoClient(
            config("MONGO_URI", default="mongodb://localhost:27017/"),
            maxPoolSize=20,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=5000,
            socketTimeoutMS=10000,
        )
    return _client


def get_mongo_database():
    return get_mongo_client()[config("MONGO_DB_NAME", default="streamflow")]


def get_collection(name):
    return get_mongo_database()[MONGO_COLLECTIONS.get(name, name)]


def serialize_value(value):
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, datetime):
        return value
    if isinstance(value, date):
        return datetime.combine(value, datetime.min.time())
    return value


def next_sequence_value(counter_name):
    from pymongo import ReturnDocument

    row = get_collection("Counter").find_one_and_update(
        {"_id": counter_name},
        {"$inc": {"value": 1}},
        upsert=True,
        return_document=ReturnDocument.AFTER,
    )
    return row["value"]


def next_collection_sequence(counter_name, collection_name, id_field):
    value = next_sequence_value(counter_name)
    latest = get_collection(collection_name).find_one(
        {id_field: {"$type": "number"}},
        sort=[(id_field, -1)],
        projection={id_field: 1},
    )
    max_existing = (latest or {}).get(id_field) or 0
    if value <= max_existing:
        value = max_existing + 1
        get_collection("Counter").update_one(
            {"_id": counter_name},
            {"$set": {"value": value}},
            upsert=True,
        )
    return value


def ensure_mongo_indexes():
    from pymongo import ASCENDING

    get_collection("Usuario").create_index([("usuarioId", ASCENDING)], unique=True)
    get_collection("Usuario").create_index([("email", ASCENDING)], unique=True)
    get_collection("Usuario").create_index([("email", ASCENDING), ("estado", ASCENDING)])
    get_collection("Usuario").create_index([("tipoUsuario", ASCENDING), ("estado", ASCENDING)])
    get_collection("Suscripcion").create_index([("suscripcionId", ASCENDING)], unique=True)
    get_collection("Suscripcion").create_index([("usuarioId", ASCENDING), ("estado", ASCENDING), ("fechaFin", ASCENDING)])
    get_collection("Playlist").create_index([("playlistId", ASCENDING)], unique=True)
    get_collection("Playlist").create_index([("usuarioId", ASCENDING), ("estado", ASCENDING), ("fechaCreacion", ASCENDING)])
    get_collection("PlaylistCancion").create_index([("playlistId", ASCENDING), ("orden", ASCENDING)])
    get_collection("Artista").create_index([("artistaId", ASCENDING)], unique=True)
    get_collection("Artista").create_index([("nombre", ASCENDING)])
    get_collection("Artista").create_index([("estado", ASCENDING)])
    get_collection("Album").create_index([("albumId", ASCENDING)], unique=True)
    get_collection("Album").create_index([("artistaId", ASCENDING), ("estado", ASCENDING)])
    get_collection("Cancion").create_index([("cancionId", ASCENDING)], unique=True)
    get_collection("Cancion").create_index([("albumId", ASCENDING), ("estado", ASCENDING)])
    get_collection("Genero").create_index([("generoId", ASCENDING)], unique=True)
    get_collection("Pago").create_index([("pagoId", ASCENDING)], unique=True)
    get_collection("Pago").create_index([("suscripcionId", ASCENDING), ("fechaPago", ASCENDING)])
    get_collection("Reproduccion").create_index([("reproduccionId", ASCENDING)], unique=True)
    get_collection("Reproduccion").create_index([("usuarioId", ASCENDING), ("fechaHora", ASCENDING)])
    get_collection("Reproduccion").create_index([("cancionId", ASCENDING), ("fechaHora", ASCENDING)])
    get_collection("Regalia").create_index([("regaliaId", ASCENDING)], unique=True)
    get_collection("Regalia").create_index([("artistaId", ASCENDING), ("periodoFin", ASCENDING)])
    get_collection("Notificacion").create_index([("notificacionId", ASCENDING)], unique=True)
    get_collection("Notificacion").create_index([("usuarioId", ASCENDING), ("fechaCreacion", ASCENDING)])
