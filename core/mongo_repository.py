from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace

from django.contrib.auth.hashers import check_password

from .mongo import get_collection, next_collection_sequence, serialize_value


def _now():
    return datetime.utcnow()


def _to_date(value):
    if isinstance(value, datetime):
        return value.date()
    return value


def _mongo_value(value):
    return serialize_value(value)


def _mongo_payload(payload):
    return {key: _mongo_value(value) for key, value in payload.items()}


def _ns(data):
    if isinstance(data, dict):
        values = {key: _ns(value) for key, value in data.items()}
        for key, value in list(values.items()):
            lower_key = key.lower()
            values.setdefault(lower_key, value)
        return SimpleNamespace(**values)
    if isinstance(data, list):
        return [_ns(item) for item in data]
    return data


def _first(iterable, default=None):
    for item in iterable:
        return item
    return default


def _user_collection():
    return get_collection("Usuario")


def _subscription_collection():
    return get_collection("Suscripcion")


def _playlist_collection():
    return get_collection("Playlist")


def _playlist_song_collection():
    return get_collection("PlaylistCancion")


def _like_collection():
    return get_collection("LikeCancion")


def _user_artist_collection():
    return get_collection("UsuarioArtista")


def _recommendation_collection():
    return get_collection("Recomendacion")


def _notification_collection():
    return get_collection("Notificacion")


def _label_collection():
    return get_collection("Disquera")


def _artist_collection():
    return get_collection("Artista")


def _album_collection():
    return get_collection("Album")


def _song_collection():
    return get_collection("Cancion")


def _genre_collection():
    return get_collection("Genero")


def _song_genre_collection():
    return get_collection("CancionGenero")


def _payment_collection():
    return get_collection("Pago")


def _playback_collection():
    return get_collection("Reproduccion")


def _royalty_collection():
    return get_collection("Regalia")


def mongo_find_user_by_id(usuario_id):
    return _user_collection().find_one({"usuarioId": usuario_id})


def mongo_find_user_by_email(email):
    return _user_collection().find_one({"email": email.strip().lower(), "estado": "Activo"})


def mongo_authenticate_user(email, password):
    user = mongo_find_user_by_email(email)
    if not user:
        return None

    stored_password = user.get("contrasena") or ""
    if stored_password == password:
        return user

    try:
        if check_password(password, stored_password):
            return user
    except Exception:
        return None

    return None


def mongo_create_user(payload):
    usuario_id = next_collection_sequence("usuarios.usuarioId", "Usuario", "usuarioId")
    document = {
        "_id": usuario_id,
        "usuarioId": usuario_id,
        "nombre": payload["nombre"],
        "email": payload["email"].strip().lower(),
        "contrasena": payload["contrasena"],
        "tipoUsuario": payload["tipoUsuario"],
        "pais": payload.get("pais"),
        "fechaRegistro": payload.get("fechaRegistro") or _now(),
        "estado": payload.get("estado", "Activo"),
    }
    _user_collection().insert_one(document)
    return document


def mongo_list_users(limit=None):
    cursor = _user_collection().find({}, sort=[("fechaRegistro", -1)])
    if limit:
        cursor = cursor.limit(int(limit))
    return [_ns(row) for row in cursor]


def mongo_update_user(usuario_id, payload):
    _user_collection().update_one({"usuarioId": usuario_id}, {"$set": payload})


def mongo_inactivate_user(usuario_id):
    _user_collection().update_one({"usuarioId": usuario_id}, {"$set": {"estado": "Inactivo"}})


def mongo_list_disqueras():
    return [_ns(row) for row in _label_collection().find({}, sort=[("nombre", 1)])]


def mongo_find_disquera(disquera_id):
    return _label_collection().find_one({"disqueraId": disquera_id})


def mongo_list_artists(active_only=False):
    query = {"estado": "Activo"} if active_only else {}
    artists = []
    for row in _artist_collection().find(query, sort=[("nombre", 1)]):
        disquera = mongo_find_disquera(row.get("disqueraId")) if row.get("disqueraId") else None
        row["disquera"] = _ns(disquera) if disquera else None
        artists.append(_ns(row))
    return artists


def mongo_find_artist_by_id(artista_id):
    row = _artist_collection().find_one({"artistaId": artista_id})
    if not row:
        return None
    disquera = mongo_find_disquera(row.get("disqueraId")) if row.get("disqueraId") else None
    row["disquera"] = _ns(disquera) if disquera else None
    return _ns(row)


def mongo_find_artist_by_name(nombre):
    row = _artist_collection().find_one({"nombre": nombre})
    return mongo_find_artist_by_id(row.get("artistaId")) if row else None


def _artist_map(artist_ids=None):
    query = {"artistaId": {"$in": list(artist_ids)}} if artist_ids is not None else {}
    return {row.get("artistaId"): _ns(row) for row in _artist_collection().find(query)}


def _album_map(album_ids=None, include_artist=True):
    query = {"albumId": {"$in": list(album_ids)}} if album_ids is not None else {}
    rows = list(_album_collection().find(query))
    artists = {}
    if include_artist:
        artist_ids = {row.get("artistaId") for row in rows if row.get("artistaId") is not None}
        artists = _artist_map(artist_ids)
    albums = {}
    for row in rows:
        if include_artist:
            row["artista"] = artists.get(row.get("artistaId"))
        albums[row.get("albumId")] = _ns(row)
    return albums


def _song_map(song_ids=None):
    query = {"cancionId": {"$in": list(song_ids)}} if song_ids is not None else {}
    rows = list(_song_collection().find(query))
    album_ids = {row.get("albumId") for row in rows if row.get("albumId") is not None}
    albums = _album_map(album_ids, include_artist=True)
    songs = {}
    for row in rows:
        row["album"] = albums.get(row.get("albumId"))
        songs[row.get("cancionId")] = _ns(row)
    return songs


def mongo_create_artist(payload):
    artista_id = next_collection_sequence("artistas.artistaId", "Artista", "artistaId")
    document = {
        "_id": artista_id,
        "artistaId": artista_id,
        "nombre": payload["nombre"],
        "pais": payload.get("pais"),
        "disqueraId": payload.get("disqueraId"),
        "estado": payload.get("estado", "Activo"),
    }
    _artist_collection().insert_one(document)
    return mongo_find_artist_by_id(artista_id)


def mongo_update_artist(artista_id, payload):
    _artist_collection().update_one({"artistaId": artista_id}, {"$set": payload})
    return mongo_find_artist_by_id(artista_id)


def mongo_list_albums(artista_id=None, include_artist=True):
    query = {"artistaId": artista_id} if artista_id is not None else {}
    rows = list(_album_collection().find(query, sort=[("nombre", 1)]))
    artists = {}
    if include_artist:
        artists = _artist_map({row.get("artistaId") for row in rows if row.get("artistaId") is not None})
    albums = []
    for row in rows:
        if include_artist:
            row["artista"] = artists.get(row.get("artistaId"))
        albums.append(_ns(row))
    return albums


def mongo_find_album(album_id, include_artist=True):
    row = _album_collection().find_one({"albumId": album_id})
    if not row:
        return None
    if include_artist:
        row["artista"] = mongo_find_artist_by_id(row.get("artistaId"))
    return _ns(row)


def mongo_create_album(payload):
    album_id = next_collection_sequence("albumes.albumId", "Album", "albumId")
    document = {
        "_id": album_id,
        "albumId": album_id,
        "nombre": payload["nombre"],
        "fechaLanzamiento": _mongo_value(payload.get("fechaLanzamiento")),
        "artistaId": payload["artistaId"],
        "estado": payload.get("estado", "Activo"),
    }
    _album_collection().insert_one(document)
    return mongo_find_album(album_id)


def mongo_update_album(album_id, payload):
    _album_collection().update_one({"albumId": album_id}, {"$set": _mongo_payload(payload)})
    return mongo_find_album(album_id)


def mongo_inactivate_album(album_id):
    _album_collection().update_one({"albumId": album_id}, {"$set": {"estado": "Inactivo"}})
    _song_collection().update_many({"albumId": album_id}, {"$set": {"estado": "Inactiva"}})


def mongo_list_songs(artista_id=None, active_only=False, include_nested=True, limit=None):
    query = {}
    if active_only:
        query["estado"] = "Activa"

    cursor = _song_collection().find(query, sort=[("cancionId", -1)])
    if limit:
        cursor = cursor.limit(int(limit))
    rows = list(cursor)
    albums = {}
    if include_nested:
        album_ids = {row.get("albumId") for row in rows if row.get("albumId") is not None}
        albums = _album_map(album_ids, include_artist=True)
    songs = []
    for row in rows:
        album = albums.get(row.get("albumId")) if include_nested else None
        if artista_id is not None:
            if not album or album.artista.artistaid != artista_id:
                continue
        if active_only and album and (album.estado != "Activo" or not album.artista or album.artista.estado != "Activo"):
            continue
        if include_nested:
            row["album"] = album
        songs.append(_ns(row))
    return songs


def mongo_count_songs(active_only=False):
    query = {"estado": "Activa"} if active_only else {}
    return _song_collection().count_documents(query)


def mongo_count_user_history(usuario_id):
    return _playback_collection().count_documents({"usuarioId": usuario_id})


def mongo_find_song(cancion_id):
    row = _song_collection().find_one({"cancionId": cancion_id})
    if not row:
        return None
    row["album"] = mongo_find_album(row.get("albumId"), include_artist=True)
    return _ns(row)


def mongo_create_song(payload):
    cancion_id = next_collection_sequence("canciones.cancionId", "Cancion", "cancionId")
    document = {
        "_id": cancion_id,
        "cancionId": cancion_id,
        "titulo": payload["titulo"],
        "duracion": int(payload["duracion"]),
        "estado": payload.get("estado", "Activa"),
        "albumId": payload["albumId"],
        "fechaLanzamiento": _mongo_value(payload.get("fechaLanzamiento")),
    }
    _song_collection().insert_one(document)
    return mongo_find_song(cancion_id)


def mongo_update_song(cancion_id, payload):
    _song_collection().update_one({"cancionId": cancion_id}, {"$set": _mongo_payload(payload)})
    return mongo_find_song(cancion_id)


def mongo_toggle_song_status(cancion_id):
    song = _song_collection().find_one({"cancionId": cancion_id})
    if not song:
        return None
    new_state = "Inactiva" if song.get("estado") == "Activa" else "Activa"
    _song_collection().update_one({"cancionId": cancion_id}, {"$set": {"estado": new_state}})
    return new_state


def mongo_inactivate_song(cancion_id):
    _song_collection().update_one({"cancionId": cancion_id}, {"$set": {"estado": "Inactiva"}})


def mongo_create_reproduction(usuario_id, cancion_id, duracion_escuchada, pais, dispositivo):
    reproduccion_id = next_collection_sequence("reproducciones.reproduccionId", "Reproduccion", "reproduccionId")
    _playback_collection().insert_one(
        {
            "_id": reproduccion_id,
            "reproduccionId": reproduccion_id,
            "usuarioId": usuario_id,
            "cancionId": cancion_id,
            "fechaHora": _now(),
            "duracionEscuchada": duracion_escuchada,
            "paisReproduccion": pais,
            "dispositivo": dispositivo,
        }
    )


def mongo_create_like(usuario_id, cancion_id):
    existing = _like_collection().find_one({"usuarioId": usuario_id, "cancionId": cancion_id})
    if not existing:
        _like_collection().insert_one(
            {
                "_id": f"{usuario_id}_{cancion_id}",
                "usuarioId": usuario_id,
                "cancionId": cancion_id,
                "fechaLike": _now(),
            }
        )


def mongo_follow_artist(usuario_id, artista_id):
    existing = _user_artist_collection().find_one({"usuarioId": usuario_id, "artistaId": artista_id})
    if not existing:
        _user_artist_collection().insert_one(
            {
                "_id": f"{usuario_id}_{artista_id}",
                "usuarioId": usuario_id,
                "artistaId": artista_id,
                "fechaSeguimiento": _now(),
            }
        )


def mongo_create_playlist(usuario_id, nombre, privacidad):
    playlist_id = next_collection_sequence("playlists.playlistId", "Playlist", "playlistId")
    _playlist_collection().insert_one(
        {
            "_id": playlist_id,
            "playlistId": playlist_id,
            "nombre": nombre,
            "usuarioId": usuario_id,
            "fechaCreacion": _now(),
            "privacidad": privacidad,
            "estado": "Activa",
        }
    )
    return mongo_find_playlist(playlist_id)


def mongo_list_user_playlists(usuario_id, active_only=True):
    query = {"usuarioId": usuario_id}
    if active_only:
        query["estado"] = "Activa"
    return [_ns(row) for row in _playlist_collection().find(query, sort=[("fechaCreacion", -1)])]


def mongo_find_playlist(playlist_id):
    row = _playlist_collection().find_one({"playlistId": playlist_id})
    return _ns(row) if row else None


def mongo_playlist_summary(usuario_id):
    summaries = []
    for playlist in mongo_list_user_playlists(usuario_id):
        total = _playlist_song_collection().count_documents({"playlistId": playlist.playlistid})
        summaries.append({"playlistId": playlist.playlistid, "playlist": playlist.nombre, "totalCanciones": total})
    return summaries


def mongo_playlist_songs(playlist_id):
    items = list(_playlist_song_collection().find({"playlistId": playlist_id}, sort=[("orden", 1), ("fechaAgregada", 1)]))
    songs = []
    for item in items:
        song = mongo_find_song(item.get("cancionId"))
        if not song:
            continue
        songs.append(
            {
                "playlistId": playlist_id,
                "cancionId": item.get("cancionId"),
                "titulo": song.titulo,
                "album": song.album.nombre if song.album else "Sin album",
                "artista": song.album.artista.nombre if song.album and song.album.artista else "Sin artista",
                "orden": item.get("orden"),
            }
        )
    return songs


def mongo_add_song_to_playlist(playlist_id, cancion_id):
    existing = _playlist_song_collection().find_one({"playlistId": playlist_id, "cancionId": cancion_id})
    if existing:
        return
    last = _first(_playlist_song_collection().find({"playlistId": playlist_id}, sort=[("orden", -1)]))
    next_order = (last or {}).get("orden") or 0
    next_order += 1
    _playlist_song_collection().insert_one(
        {
            "_id": f"{playlist_id}_{cancion_id}",
            "playlistId": playlist_id,
            "cancionId": cancion_id,
            "fechaAgregada": _now(),
            "orden": next_order,
        }
    )


def mongo_remove_song_from_playlist(playlist_id, cancion_id):
    _playlist_song_collection().delete_one({"playlistId": playlist_id, "cancionId": cancion_id})


def mongo_move_song_between_playlists(playlist_id, cancion_id, playlist_nueva, orden):
    mongo_remove_song_from_playlist(playlist_id, cancion_id)
    _playlist_song_collection().insert_one(
        {
            "_id": f"{playlist_nueva}_{cancion_id}",
            "playlistId": playlist_nueva,
            "cancionId": cancion_id,
            "fechaAgregada": _now(),
            "orden": orden,
        }
    )


def mongo_delete_playlist(playlist_id):
    _playlist_collection().update_one({"playlistId": playlist_id}, {"$set": {"estado": "Eliminada"}})


def mongo_get_user_history(usuario_id, limit=None):
    rows = _playback_collection().find({"usuarioId": usuario_id}, sort=[("fechaHora", -1)])
    if limit:
        rows = rows.limit(int(limit))
    rows = list(rows)
    songs = _song_map({row.get("cancionId") for row in rows if row.get("cancionId") is not None})
    history = []
    for row in rows:
        song = songs.get(row.get("cancionId"))
        history.append(
            _ns(
                {
                    "reproduccionid": row.get("reproduccionId"),
                    "fechahora": row.get("fechaHora"),
                    "fechaHora": row.get("fechaHora"),
                    "dispositivo": row.get("dispositivo"),
                    "duracionescuchada": row.get("duracionEscuchada"),
                    "paisreproduccion": row.get("paisReproduccion"),
                    "cancion": song,
                }
            )
        )
    return history


def mongo_get_user_recommendations(usuario_id, limit=None):
    rows = _recommendation_collection().find({"usuarioId": usuario_id}, sort=[("fechaGeneracion", -1)])
    if limit:
        rows = rows.limit(int(limit))
    rows = list(rows)
    songs = _song_map({row.get("cancionId") for row in rows if row.get("cancionId") is not None})
    recommendations = []
    for row in rows:
        song = songs.get(row.get("cancionId"))
        recommendations.append(
            _ns(
                {
                    "recomendacionid": row.get("recomendacionId"),
                    "motivo": row.get("motivo"),
                    "fechageneracion": row.get("fechaGeneracion"),
                    "cancion": song,
                }
            )
        )
    return recommendations


def mongo_count_user_likes(usuario_id):
    return _like_collection().count_documents({"usuarioId": usuario_id})


def mongo_get_user_likes_detail(usuario_id):
    rows = _like_collection().find({"usuarioId": usuario_id}, sort=[("fechaLike", -1)])
    result = []
    for row in rows:
        song = mongo_find_song(row.get("cancionId"))
        if song:
            result.append({"titulo": song.titulo, "artista": song.album.artista.nombre if song.album and song.album.artista else ""})
    return result


def mongo_list_user_payments(usuario_id, limit=None):
    suscripcion_ids = [row.get("suscripcionId") for row in _subscription_collection().find({"usuarioId": usuario_id})]
    rows = _payment_collection().find({"suscripcionId": {"$in": suscripcion_ids}}, sort=[("fechaPago", -1)])
    if limit:
        rows = rows.limit(int(limit))
    return [_ns(row) for row in rows]


def mongo_list_subscriptions(limit=None):
    rows = _subscription_collection().find({}, sort=[("fechaCreacion", -1)])
    if limit:
        rows = rows.limit(int(limit))
    result = []
    for row in rows:
        user = mongo_find_user_by_id(row.get("usuarioId"))
        row["usuario"] = _ns(user) if user else None
        result.append(_ns(row))
    return result


def mongo_list_all_payments(limit=None):
    rows = _payment_collection().find({}, sort=[("fechaPago", -1)])
    if limit:
        rows = rows.limit(int(limit))
    result = []
    for row in rows:
        subscription = _subscription_collection().find_one({"suscripcionId": row.get("suscripcionId")})
        user = mongo_find_user_by_id(subscription.get("usuarioId")) if subscription else None
        row["suscripcion"] = _ns(subscription) if subscription else None
        if row["suscripcion"]:
            row["suscripcion"].usuario = _ns(user) if user else None
        result.append(_ns(row))
    return result


def mongo_list_royalties(limit=None):
    rows = _royalty_collection().find({}, sort=[("periodoFin", -1)])
    if limit:
        rows = rows.limit(int(limit))
    result = []
    for row in rows:
        row["artista"] = mongo_find_artist_by_id(row.get("artistaId"))
        row["cancion"] = mongo_find_song(row.get("cancionId"))
        result.append(_ns(row))
    return result


def mongo_find_active_subscription(usuario_id):
    row = _subscription_collection().find_one(
        {"usuarioId": usuario_id, "estado": "Activa"},
        sort=[("fechaFin", -1), ("fechaCreacion", -1)],
    )
    if not row:
        return None
    fecha_fin = row.get("fechaFin")
    if fecha_fin and _to_date(fecha_fin) >= date.today():
        return _ns(row)
    return None


def mongo_get_latest_subscription(usuario_id):
    row = _subscription_collection().find_one({"usuarioId": usuario_id}, sort=[("fechaCreacion", -1)])
    return _ns(row) if row else None


def mongo_create_or_update_subscription(usuario_id, tipoplan, estado, fechainicio, fechafin):
    fechainicio = _mongo_value(fechainicio)
    fechafin = _mongo_value(fechafin)
    existing = _subscription_collection().find_one(
        {"usuarioId": usuario_id, "estado": {"$in": ["Pendiente", "Cancelada", "Vencida"]}},
        sort=[("fechaCreacion", -1)],
    )
    if existing:
        _subscription_collection().update_one(
            {"suscripcionId": existing["suscripcionId"]},
            {
                "$set": {
                    "tipoPlan": tipoplan,
                    "estado": estado,
                    "fechaInicio": fechainicio,
                    "fechaFin": fechafin,
                    "fechaCreacion": _now(),
                }
            },
        )
        return _ns(_subscription_collection().find_one({"suscripcionId": existing["suscripcionId"]}))

    suscripcion_id = next_collection_sequence("suscripciones.suscripcionId", "Suscripcion", "suscripcionId")
    document = {
        "_id": suscripcion_id,
        "suscripcionId": suscripcion_id,
        "usuarioId": usuario_id,
        "tipoPlan": tipoplan,
        "estado": estado,
        "fechaInicio": fechainicio,
        "fechaFin": fechafin,
        "fechaCreacion": _now(),
    }
    _subscription_collection().insert_one(document)
    return _ns(document)


def mongo_update_subscription_state(suscripcion_id, estado):
    _subscription_collection().update_one({"suscripcionId": suscripcion_id}, {"$set": {"estado": estado}})


def mongo_cancel_active_subscription(usuario_id):
    active = mongo_find_active_subscription(usuario_id)
    if active:
        mongo_update_subscription_state(active.suscripcionid, "Cancelada")
    return active


def mongo_create_payment(suscripcion_id, monto, metodopago, estadopago):
    pago_id = next_collection_sequence("pagos.pagoId", "Pago", "pagoId")
    document = {
        "_id": pago_id,
        "pagoId": pago_id,
        "suscripcionId": suscripcion_id,
        "monto": float(monto) if isinstance(monto, Decimal) else monto,
        "fechaPago": _now(),
        "metodoPago": metodopago,
        "estadoPago": estadopago,
    }
    _payment_collection().insert_one(document)
    return _ns(document)


def mongo_get_creator_artist(user):
    artist = mongo_find_artist_by_name(user.nombre)
    if artist:
        return artist
    if user.tipousuario != "Creador":
        return None
    return mongo_create_artist({"nombre": user.nombre, "pais": user.pais, "estado": "Activo"})


def mongo_notify_followers_new_release(artista_id, titulo_lanzamiento, referencia_tipo, create_notification):
    rows = _user_artist_collection().find({"artistaId": artista_id})
    for row in rows:
        create_notification(
            row.get("usuarioId"),
            "Nuevo lanzamiento",
            f"Hay un nuevo lanzamiento de un artista que sigues: {titulo_lanzamiento}.",
            "info",
            referencia_tipo,
            artista_id,
        )


def mongo_user_report_context(usuario_id, fecha_inicio=None, fecha_fin=None):
    playbacks = list(_playback_collection().find({"usuarioId": usuario_id}))
    if fecha_inicio and fecha_fin:
        playbacks = [r for r in playbacks if fecha_inicio <= _to_date(r.get("fechaHora")) <= fecha_fin]

    song_counter = Counter()
    artist_counter = Counter()
    genre_counter = Counter()
    total_tiempo = 0
    historial_filtrado = []
    historial_vista = []

    genre_map = defaultdict(list)
    for row in _song_genre_collection().find({}):
        genre_map[row.get("cancionId")].append(row.get("generoId"))
    genre_name = {row.get("generoId"): row.get("nombre") for row in _genre_collection().find({})}

    for playback in sorted(playbacks, key=lambda x: x.get("fechaHora"), reverse=True):
        song = mongo_find_song(playback.get("cancionId"))
        if not song:
            continue
        song_counter[song.titulo] += 1
        artist_counter[song.album.artista.nombre if song.album and song.album.artista else "Sin artista"] += 1
        for genero_id in genre_map.get(song.cancionid, []):
            genre_counter[genre_name.get(genero_id, "Sin genero")] += 1
        total_tiempo += playback.get("duracionEscuchada") or 0
        historial_filtrado.append({"cancion": song.titulo, "fechaHora": playback.get("fechaHora")})
        historial_vista.append({"cancion": song.titulo, "fechaHora": playback.get("fechaHora")})

    return {
        "historial_usuario": historial_vista,
        "historial_vista_usuario": historial_vista[:10],
        "historial_filtrado_usuario": historial_filtrado[:20],
        "top_canciones_usuario": [{"titulo": key, "total": value} for key, value in song_counter.most_common(5)],
        "top_artistas_usuario": [{"artista": key, "total": value} for key, value in artist_counter.most_common(5)],
        "top_generos_usuario": [{"genero": key, "total": value} for key, value in genre_counter.most_common(5)],
        "tiempo_total_usuario": total_tiempo,
        "likes_usuario": mongo_get_user_likes_detail(usuario_id),
        "recomendaciones_usuario": [
            {
                "titulo": rec.cancion.titulo,
                "artista": rec.cancion.album.artista.nombre if rec.cancion and rec.cancion.album and rec.cancion.album.artista else "",
                "motivo": rec.motivo,
            }
            for rec in mongo_get_user_recommendations(usuario_id, limit=10)
            if rec.cancion
        ],
    }


def mongo_creator_metrics(artista_id):
    songs = mongo_list_songs(artista_id=artista_id, include_nested=True)
    song_ids = [song.cancionid for song in songs]
    playbacks = [row for row in _playback_collection().find({"cancionId": {"$in": song_ids}})]
    royalties = [row for row in _royalty_collection().find({"artistaId": artista_id})]

    song_counter = Counter()
    country_counter = Counter()
    monthly_listeners = set()
    popularity = Counter()

    current = date.today()
    for playback in playbacks:
        song_counter[playback.get("cancionId")] += 1
        country_counter[playback.get("paisReproduccion") or "Desconocido"] += 1
        fecha = playback.get("fechaHora")
        if fecha and _to_date(fecha).year == current.year and _to_date(fecha).month == current.month:
            monthly_listeners.add(playback.get("usuarioId"))
        if fecha:
            popularity[(fecha.year, fecha.month)] += 1

    song_title_map = {song.cancionid: song.titulo for song in songs}
    reproducciones_por_cancion = [
        {
            "titulo": song_title_map.get(song_id, "Sin cancion"),
            "total": total,
            "totalReproducciones": total,
        }
        for song_id, total in song_counter.most_common()
    ]
    top_canciones = [
        {
            "titulo": song_title_map.get(song_id, "Sin cancion"),
            "total": total,
            "totalReproducciones": total,
        }
        for song_id, total in song_counter.most_common(10)
    ]
    paises = [{"paisReproduccion": key, "total": value} for key, value in country_counter.most_common(10)]

    regalias_resumen = defaultdict(lambda: {"totalRegalias": 0, "estadoPago": "Pendiente"})
    regalias_por_cancion_periodo = []
    for row in royalties:
        estado = row.get("estadoPago") or "Pendiente"
        regalias_resumen[estado]["estadoPago"] = estado
        regalias_resumen[estado]["totalRegalias"] += float(row.get("montoTotal") or 0)
        regalias_por_cancion_periodo.append(
            {
                "titulo": song_title_map.get(row.get("cancionId"), "Sin cancion"),
                "periodoInicio": row.get("periodoInicio"),
                "periodoFin": row.get("periodoFin"),
                "montoTotal": float(row.get("montoTotal") or 0),
                "totalReproducciones": row.get("totalReproducciones") or 0,
            }
        )

    popularidad_evolucion = [
        {"anio": key[0], "mes": key[1], "totalReproducciones": value}
        for key, value in sorted(popularity.items(), reverse=True)[:6]
    ]

    reproducciones_totales = sum(song_counter.values())
    regalias_totales = sum(float(row.get("montoTotal") or 0) for row in royalties)
    return {
        "reproducciones_totales": reproducciones_totales,
        "reproducciones_por_cancion": reproducciones_por_cancion,
        "top_canciones": top_canciones,
        "paises": paises,
        "regalias": list(regalias_resumen.values()),
        "oyentes_mensuales": len(monthly_listeners),
        "popularidad_evolucion": popularidad_evolucion,
        "regalias_por_cancion_periodo": regalias_por_cancion_periodo,
        "regalias_totales": regalias_totales,
    }


def mongo_admin_dashboard_context():
    top_song_counter = Counter()
    for playback in _playback_collection().find({}):
        top_song_counter[playback.get("cancionId")] += 1

    top_canciones = []
    for song_id, total in top_song_counter.most_common(5):
        song = mongo_find_song(song_id)
        if song:
            top_canciones.append(
                {
                    "titulo": song.titulo,
                    "artista": song.album.artista.nombre if song.album and song.album.artista else "Sin artista",
                    "totalReproducciones": total,
                }
            )

    recent_payments = []
    for row in _payment_collection().find({}, sort=[("fechaPago", -1)]).limit(5):
        subscription = _subscription_collection().find_one({"suscripcionId": row.get("suscripcionId")})
        user = mongo_find_user_by_id(subscription.get("usuarioId")) if subscription else None
        recent_payments.append(
            _ns(
                {
                    "monto": row.get("monto"),
                    "estadopago": row.get("estadoPago"),
                    "suscripcion": {"usuario": {"nombre": user.get("nombre") if user else "Sin usuario"}},
                }
            )
        )

    return {
        "recent_users": mongo_list_users(limit=5),
        "recent_payments": recent_payments,
        "top_canciones": top_canciones,
        "stats": {
            "usuarios": _user_collection().count_documents({}),
            "artistas": _artist_collection().count_documents({}),
            "albumes": _album_collection().count_documents({}),
            "canciones": _song_collection().count_documents({}),
            "suscripciones": _subscription_collection().count_documents({}),
            "pagos": _payment_collection().count_documents({}),
            "regalias": _royalty_collection().count_documents({}),
        },
    }


def mongo_admin_report_context():
    subscriptions = list(_subscription_collection().find({}))
    payments = list(_payment_collection().find({}))
    playbacks = list(_playback_collection().find({}))
    royalties = list(_royalty_collection().find({}))

    income_by_plan = Counter()
    for payment in payments:
        subscription = _subscription_collection().find_one({"suscripcionId": payment.get("suscripcionId")})
        if not subscription:
            continue
        income_by_plan[subscription.get("tipoPlan", "Sin plan")] += float(payment.get("monto") or 0)

    country_counter = Counter()
    song_counter = Counter()
    artist_counter = Counter()
    active_users = set()
    global_history = []

    for playback in sorted(playbacks, key=lambda x: x.get("fechaHora") or datetime.min, reverse=True):
        song = mongo_find_song(playback.get("cancionId"))
        if not song:
            continue
        country_counter[playback.get("paisReproduccion") or "Desconocido"] += 1
        song_counter[song.cancionid] += 1
        if song.album and song.album.artista:
            artist_counter[song.album.artista.artistaid] += 1
        active_users.add(playback.get("usuarioId"))
        user = mongo_find_user_by_id(playback.get("usuarioId"))
        global_history.append(
            {
                "usuario": user.get("nombre") if user else "Sin usuario",
                "cancion": song.titulo,
                "fechaHora": playback.get("fechaHora"),
            }
        )

    canciones_populares = []
    for song_id, total in song_counter.most_common(10):
        song = mongo_find_song(song_id)
        if song:
            canciones_populares.append({"titulo": song.titulo, "totalReproducciones": total})

    artistas_mas_escuchados = []
    for artist_id, total in artist_counter.most_common(10):
        artist = mongo_find_artist_by_id(artist_id)
        if artist:
            artistas_mas_escuchados.append({"artista": artist.nombre, "totalReproducciones": total})

    reproducciones_pais = [{"paisReproduccion": key, "totalReproducciones": value} for key, value in country_counter.most_common(10)]
    ingresos = [{"tipoPlan": key, "totalIngresos": round(value, 2)} for key, value in income_by_plan.items()]

    return {
        "ingresos": ingresos,
        "reproducciones_pais": reproducciones_pais,
        "usuarios_activos_periodo": [{"usuariosActivos": len(active_users)}],
        "canciones_populares": canciones_populares,
        "artistas_mas_escuchados": artistas_mas_escuchados,
        "historial_global": global_history[:10],
        "suscripciones": mongo_list_subscriptions(limit=20),
        "pagos": mongo_list_all_payments(limit=20),
        "regalias": mongo_list_royalties(limit=20),
    }


def mongo_calculate_royalties(periodo_inicio, periodo_fin, monto_por_reproduccion):
    start_date = _to_date(periodo_inicio)
    end_date = _to_date(periodo_fin)
    amount = Decimal(str(monto_por_reproduccion))

    existing_ids = []
    for row in _royalty_collection().find({"periodoInicio": periodo_inicio, "periodoFin": periodo_fin}, {"regaliaId": 1}):
        existing_ids.append(row.get("regaliaId"))
    if existing_ids:
        _royalty_collection().delete_many({"regaliaId": {"$in": existing_ids}})

    song_counter = Counter()
    for playback in _playback_collection().find({}):
        playback_date = _to_date(playback.get("fechaHora"))
        if playback_date and start_date <= playback_date <= end_date:
            song_counter[playback.get("cancionId")] += 1

    created = []
    for song_id, total in song_counter.items():
        song = mongo_find_song(song_id)
        if not song or not song.album or not song.album.artista:
            continue
        regalia_id = next_collection_sequence("regalias.regaliaId", "Regalia", "regaliaId")
        total_amount = round(float(amount) * total, 2)
        document = {
            "_id": regalia_id,
            "regaliaId": regalia_id,
            "artistaId": song.album.artista.artistaid,
            "cancionId": song.cancionid,
            "periodoInicio": datetime.combine(start_date, datetime.min.time()),
            "periodoFin": datetime.combine(end_date, datetime.min.time()),
            "totalReproducciones": total,
            "montoPorReproduccion": float(amount),
            "montoTotal": total_amount,
            "estadoPago": "Pendiente",
        }
        _royalty_collection().insert_one(document)
        created.append(document)

    return created
