from datetime import date
from types import SimpleNamespace

from django.contrib import messages
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import redirect, render
from django.utils import timezone

from .decorators import role_required, session_login_required
from .forms import (
    AdminUserForm,
    CalculoRegaliasForm,
    CambiarCancionPlaylistForm,
    LoginForm,
    MongoAlbumForm,
    MongoArtistForm,
    MongoSongForm,
    PagoSimuladoForm,
    PlaylistForm,
    ReportePeriodoForm,
    RegistroForm,
    SuscripcionForm,
)
from .mongo_repository import (
    mongo_add_song_to_playlist,
    mongo_admin_dashboard_context,
    mongo_admin_report_context,
    mongo_authenticate_user,
    mongo_calculate_royalties,
    mongo_count_songs,
    mongo_cancel_active_subscription,
    mongo_count_user_likes,
    mongo_count_user_history,
    mongo_create_album,
    mongo_create_artist,
    mongo_create_like,
    mongo_create_or_update_subscription,
    mongo_create_payment,
    mongo_create_playlist,
    mongo_create_reproduction,
    mongo_create_song,
    mongo_create_user,
    mongo_creator_metrics,
    mongo_delete_playlist,
    mongo_find_album,
    mongo_find_artist_by_id,
    mongo_find_playlist,
    mongo_find_song,
    mongo_find_user_by_id,
    mongo_follow_artist,
    mongo_get_creator_artist,
    mongo_get_latest_subscription,
    mongo_get_user_history,
    mongo_get_user_recommendations,
    mongo_inactivate_album,
    mongo_inactivate_song,
    mongo_inactivate_user,
    mongo_list_albums,
    mongo_list_artists,
    mongo_list_disqueras,
    mongo_list_songs,
    mongo_list_user_payments,
    mongo_list_user_playlists,
    mongo_list_users,
    mongo_move_song_between_playlists,
    mongo_notify_followers_new_release,
    mongo_playlist_songs,
    mongo_playlist_summary,
    mongo_remove_song_from_playlist,
    mongo_toggle_song_status,
    mongo_update_album,
    mongo_update_artist,
    mongo_update_song,
    mongo_update_subscription_state,
    mongo_update_user,
    mongo_user_report_context,
)
from .utils import (
    calculate_end_date,
    create_notification,
    has_active_subscription,
    list_notifications,
    mark_notifications_as_read,
    plan_price,
)


def _user_ns(user):
    if not user:
        return None
    return SimpleNamespace(
        usuarioid=user.get("usuarioId"),
        nombre=user.get("nombre"),
        email=user.get("email"),
        contrasena=user.get("contrasena"),
        tipousuario=user.get("tipoUsuario"),
        pais=user.get("pais"),
        estado=user.get("estado"),
    )


def current_user(request):
    user_id = request.session.get("usuarioId")
    return _user_ns(mongo_find_user_by_id(user_id)) if user_id else None


def notify_user(request, usuario_id, titulo, mensaje, tipo="info", referencia_tipo=None, referencia_id=None):
    try:
        created = create_notification(usuario_id, titulo, mensaje, tipo, referencia_tipo, referencia_id)
    except Exception:
        created = False
    if request and request.session.get("usuarioId") == usuario_id:
        notifier = {"success": messages.success, "warning": messages.warning, "error": messages.error}.get(tipo, messages.info)
        notifier(request, mensaje)
    return created


def sync_subscription_status(request, user):
    if not user:
        return None
    subscription = mongo_get_latest_subscription(user.usuarioid)
    if not subscription:
        return None
    fecha_fin = subscription.fechafin.date() if hasattr(subscription.fechafin, "date") else subscription.fechafin
    if subscription.estado == "Activa" and fecha_fin and fecha_fin < date.today():
        mongo_create_or_update_subscription(user.usuarioid, subscription.tipoplan, "Vencida", subscription.fechainicio, subscription.fechafin)
        notify_user(
            request,
            user.usuarioid,
            "Suscripcion vencida",
            "Tu suscripcion paso a estado vencida.",
            "warning",
            "suscripcion",
            subscription.suscripcionid,
        )
        return mongo_get_latest_subscription(user.usuarioid)
    return subscription


def authenticate_streamflow(email, password):
    return _user_ns(mongo_authenticate_user(email, password))


def store_user_session(request, user):
    request.session["usuarioId"] = user.usuarioid
    request.session["nombre"] = user.nombre
    request.session["email"] = user.email
    request.session["tipoUsuario"] = user.tipousuario


def dashboard_name_for_role(role):
    if role == "Administrador":
        return "dashboard_admin"
    if role == "Creador":
        return "dashboard_creador"
    return "dashboard_usuario"


def visible_song_queryset():
    return mongo_list_songs(active_only=True)


def playlist_summary_rows(usuario_id):
    return mongo_playlist_summary(usuario_id)


def home(request):
    if request.session.get("usuarioId"):
        return redirect("dashboard_router")
    return redirect("login")


def login_view(request):
    if request.session.get("usuarioId"):
        return redirect("dashboard_router")
    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = authenticate_streamflow(form.cleaned_data["email"], form.cleaned_data["password"])
        if user:
            store_user_session(request, user)
            messages.success(request, f"Bienvenido, {user.nombre}.")
            return redirect(dashboard_name_for_role(user.tipousuario))
        messages.error(request, "Credenciales invalidas o usuario inactivo.")
    return render(request, "core/login.html", {"form": form})


def registro_view(request):
    form = RegistroForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            usuario = mongo_create_user(
                {
                    "nombre": form.cleaned_data["nombre"],
                    "email": form.cleaned_data["email"],
                    "contrasena": form.cleaned_data["contrasena"],
                    "tipoUsuario": form.cleaned_data["tipousuario"],
                    "pais": form.cleaned_data["pais"],
                    "fechaRegistro": timezone.now(),
                    "estado": "Activo",
                }
            )
            create_notification(usuario["usuarioId"], "Registro exitoso", "Tu cuenta en StreamFlow fue creada correctamente.", "success", "usuario", usuario["usuarioId"])
            messages.success(request, "Registro exitoso. Ya puedes iniciar sesion.")
            return redirect("login")
        except Exception as exc:
            form.add_error(None, f"No fue posible registrar el usuario: {exc}")
    return render(request, "core/registro.html", {"form": form})


@session_login_required
def logout_view(request):
    request.session.flush()
    messages.info(request, "Tu sesion se cerro correctamente.")
    return redirect("login")


@session_login_required
def dashboard_router(request):
    return redirect(dashboard_name_for_role(request.session.get("tipoUsuario")))


def get_creator_artist(user):
    return mongo_get_creator_artist(user)


def notify_followers_new_release(artista_id, titulo_lanzamiento, referencia_tipo):
    return mongo_notify_followers_new_release(artista_id, titulo_lanzamiento, referencia_tipo, create_notification)


@session_login_required
@role_required("Usuario")
def dashboard_usuario(request):
    user = current_user(request)
    sync_subscription_status(request, user)
    canciones = mongo_list_songs(active_only=True, limit=8)
    playlists = mongo_list_user_playlists(user.usuarioid)
    historial = mongo_get_user_history(user.usuarioid, limit=5)
    recomendaciones = mongo_get_user_recommendations(user.usuarioid, limit=5)
    context = {
        "user_obj": user,
        "canciones": canciones[:8],
        "playlists": playlists[:5],
        "historial": historial,
        "recomendaciones": recomendaciones,
        "subscription_active": has_active_subscription(user.usuarioid),
        "latest_subscription": mongo_get_latest_subscription(user.usuarioid),
        "stats": {
            "catalogo": mongo_count_songs(active_only=True),
            "playlists": len(playlists),
            "reproducciones": mongo_count_user_history(user.usuarioid),
            "likes": mongo_count_user_likes(user.usuarioid),
        },
    }
    return render(request, "core/dashboard_usuario.html", context)


@session_login_required
@role_required("Usuario")
def catalogo_canciones(request):
    user = current_user(request)
    sync_subscription_status(request, user)
    return render(
        request,
        "core/catalogo_canciones.html",
        {"canciones": visible_song_queryset(), "playlists": mongo_list_user_playlists(user.usuarioid), "subscription_active": has_active_subscription(user.usuarioid)},
    )


@session_login_required
@role_required("Usuario")
def descargar_cancion(request, cancion_id):
    user = current_user(request)
    sync_subscription_status(request, user)
    cancion = mongo_find_song(cancion_id)
    if not cancion:
        messages.error(request, "La cancion no existe.")
        return redirect("catalogo_canciones")
    if not has_active_subscription(user.usuarioid):
        messages.error(request, "Los usuarios Free no pueden descargar canciones.")
        return redirect("catalogo_canciones")
    contenido = f"StreamFlow Premium Download\nCancion: {cancion.titulo}\nArtista: {cancion.album.artista.nombre}\nAlbum: {cancion.album.nombre}\n"
    response = HttpResponse(contenido, content_type="text/plain; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{cancion.titulo}.txt"'
    notify_user(request, user.usuarioid, "Descarga iniciada", f"Se preparo la descarga simulada de {cancion.titulo}.", "success", "cancion", cancion.cancionid)
    return response


@session_login_required
@role_required("Usuario")
def reproducir_cancion(request, cancion_id):
    if request.method != "POST":
        return HttpResponseForbidden("Metodo no permitido.")
    user = current_user(request)
    cancion = mongo_find_song(cancion_id)
    if not cancion or cancion.estado != "Activa":
        messages.error(request, "La cancion no existe o esta inactiva.")
        return redirect("catalogo_canciones")
    duracion_escuchada = min(cancion.duracion or 0, int(request.POST.get("duracion_escuchada") or cancion.duracion or 0))
    mongo_create_reproduction(user.usuarioid, cancion_id, duracion_escuchada, user.pais or "Ecuador", request.POST.get("dispositivo", "Web"))
    messages.success(request, f"Reproduccion registrada: {cancion.titulo}.")
    return redirect("catalogo_canciones")


@session_login_required
@role_required("Usuario")
def dar_like_cancion(request, cancion_id):
    if request.method != "POST":
        return redirect("catalogo_canciones")
    user = current_user(request)
    cancion = mongo_find_song(cancion_id)
    if not cancion:
        messages.error(request, "La cancion no existe.")
        return redirect("catalogo_canciones")
    mongo_create_like(user.usuarioid, cancion_id)
    notify_user(request, user.usuarioid, "Like registrado", f"Marcaste como favorita la cancion {cancion.titulo}.", "success", "cancion", cancion_id)
    return redirect("catalogo_canciones")


@session_login_required
@role_required("Usuario")
def seguir_artista(request, artista_id):
    if request.method != "POST":
        return redirect("catalogo_canciones")
    user = current_user(request)
    artista = mongo_find_artist_by_id(artista_id)
    if not artista:
        messages.error(request, "El artista no existe.")
        return redirect("catalogo_canciones")
    mongo_follow_artist(user.usuarioid, artista_id)
    notify_user(request, user.usuarioid, "Artista seguido", f"Ahora sigues a {artista.nombre}.", "success", "artista", artista_id)
    return redirect("catalogo_canciones")


@session_login_required
@role_required("Usuario")
def playlists_view(request):
    user = current_user(request)
    form = PlaylistForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        mongo_create_playlist(user.usuarioid, form.cleaned_data["nombre"], form.cleaned_data["privacidad"])
        messages.success(request, "Playlist creada correctamente.")
        return redirect("playlists")
    return render(
        request,
        "core/playlists.html",
        {
            "form": form,
            "playlists": mongo_list_user_playlists(user.usuarioid),
            "playlist_summary": playlist_summary_rows(user.usuarioid),
        },
    )


@session_login_required
@role_required("Usuario")
def playlist_detalle(request, playlist_id):
    user = current_user(request)
    playlist = mongo_find_playlist(playlist_id)
    if not playlist or playlist.usuarioid != user.usuarioid:
        messages.error(request, "La playlist no existe.")
        return redirect("playlists")
    move_targets = [item for item in mongo_list_user_playlists(user.usuarioid) if item.playlistid != playlist_id]
    return render(
        request,
        "core/playlist_detalle.html",
        {
            "playlist": playlist,
            "canciones": mongo_playlist_songs(playlist_id),
            "catalogo": visible_song_queryset(),
            "move_targets": move_targets,
            "move_form": CambiarCancionPlaylistForm(playlist_choices=[(item.playlistid, item.nombre) for item in move_targets]),
        },
    )


@session_login_required
@role_required("Usuario")
def agregar_cancion_playlist(request, playlist_id, cancion_id):
    if request.method != "POST":
        return redirect("catalogo_canciones")
    user = current_user(request)
    playlist = mongo_find_playlist(playlist_id)
    cancion = mongo_find_song(cancion_id)
    if not playlist or playlist.usuarioid != user.usuarioid or not cancion:
        messages.error(request, "No se pudo agregar la cancion.")
        return redirect("catalogo_canciones")
    mongo_add_song_to_playlist(playlist_id, cancion_id)
    messages.success(request, f"{cancion.titulo} fue agregada a {playlist.nombre}.")
    return redirect("playlist_detalle", playlist_id=playlist_id)


@session_login_required
@role_required("Usuario")
def eliminar_cancion_playlist(request, playlist_id, cancion_id):
    if request.method != "POST":
        return redirect("playlist_detalle", playlist_id=playlist_id)
    user = current_user(request)
    playlist = mongo_find_playlist(playlist_id)
    if not playlist or playlist.usuarioid != user.usuarioid:
        messages.error(request, "La playlist no existe.")
        return redirect("playlists")
    mongo_remove_song_from_playlist(playlist_id, cancion_id)
    messages.success(request, "Cancion eliminada de la playlist.")
    return redirect("playlist_detalle", playlist_id=playlist_id)


@session_login_required
@role_required("Usuario")
def mover_cancion_playlist(request, playlist_id, cancion_id):
    user = current_user(request)
    playlist = mongo_find_playlist(playlist_id)
    if not playlist or playlist.usuarioid != user.usuarioid:
        messages.error(request, "La playlist no existe.")
        return redirect("playlists")
    choices = [(item.playlistid, item.nombre) for item in mongo_list_user_playlists(user.usuarioid) if item.playlistid != playlist_id]
    form = CambiarCancionPlaylistForm(request.POST or None, playlist_choices=choices)
    if request.method == "POST" and form.is_valid():
        target_id = int(form.cleaned_data["playlistnueva"])
        mongo_move_song_between_playlists(playlist_id, cancion_id, target_id, form.cleaned_data["orden"])
        messages.success(request, "Cancion movida correctamente.")
        return redirect("playlist_detalle", playlist_id=target_id)
    return render(request, "core/form_page.html", {"form": form, "title": "Mover cancion", "back_url": "playlist_detalle"})


@session_login_required
@role_required("Usuario")
def mi_suscripcion(request):
    user = current_user(request)
    suscripcion = sync_subscription_status(request, user)
    return render(
        request,
        "core/mi_suscripcion.html",
        {
            "suscripcion": suscripcion,
            "pagos": mongo_list_user_payments(user.usuarioid, limit=10),
            "suscripcion_form": SuscripcionForm(),
            "pago_form": PagoSimuladoForm(),
            "subscription_active": has_active_subscription(user.usuarioid),
            "plan_prices": {"Mensual": plan_price("Mensual"), "Trimestral": plan_price("Trimestral"), "Anual": plan_price("Anual")},
        },
    )


@session_login_required
@role_required("Usuario")
def simular_pago(request):
    if request.method != "POST":
        return redirect("mi_suscripcion")
    user = current_user(request)
    suscripcion_form = SuscripcionForm(request.POST)
    pago_form = PagoSimuladoForm(request.POST)
    if not (suscripcion_form.is_valid() and pago_form.is_valid()):
        messages.error(request, "Revisa los datos del plan y del pago.")
        return redirect("mi_suscripcion")
    tipo_plan = suscripcion_form.cleaned_data["tipoplan"]
    monto = plan_price(tipo_plan)
    active_subscription = sync_subscription_status(request, user)
    if active_subscription and active_subscription.estado == "Activa":
        mongo_create_payment(active_subscription.suscripcionid, monto, pago_form.cleaned_data["metodopago"], "Fallido")
        notify_user(request, user.usuarioid, "Pago rechazado", "Ya tienes una suscripcion activa; el nuevo intento de pago se registro como fallido.", "error", "suscripcion", active_subscription.suscripcionid)
        return redirect("mi_suscripcion")
    suscripcion = mongo_create_or_update_subscription(user.usuarioid, tipo_plan, "Pendiente", date.today(), calculate_end_date(tipo_plan))
    estado_pago = pago_form.cleaned_data["estadopago"]
    mongo_create_payment(suscripcion.suscripcionid, monto, pago_form.cleaned_data["metodopago"], estado_pago)
    mongo_update_subscription_state(suscripcion.suscripcionid, "Activa" if estado_pago == "Aprobado" else "Pendiente")
    if estado_pago == "Aprobado":
        notify_user(request, user.usuarioid, "Suscripcion Premium activa", f"Tu plan {tipo_plan} se activo correctamente. Ahora eres usuario Premium.", "success", "suscripcion", suscripcion.suscripcionid)
    elif estado_pago == "Fallido":
        notify_user(request, user.usuarioid, "Pago fallido", "El pago fallo y la suscripcion quedo pendiente.", "error", "suscripcion", suscripcion.suscripcionid)
    else:
        notify_user(request, user.usuarioid, "Pago pendiente", "El pago quedo registrado en estado pendiente.", "info", "suscripcion", suscripcion.suscripcionid)
    return redirect("mi_suscripcion")


@session_login_required
@role_required("Usuario")
def cancelar_suscripcion(request):
    if request.method != "POST":
        return redirect("mi_suscripcion")
    user = current_user(request)
    suscripcion = mongo_cancel_active_subscription(user.usuarioid)
    if not suscripcion:
        messages.warning(request, "No tienes una suscripcion activa para cancelar.")
        return redirect("mi_suscripcion")
    notify_user(request, user.usuarioid, "Suscripcion cancelada", "Tu suscripcion fue cancelada correctamente.", "warning", "suscripcion", suscripcion.suscripcionid)
    return redirect("mi_suscripcion")


def user_report_context(usuario_id, fecha_inicio=None, fecha_fin=None):
    return mongo_user_report_context(usuario_id, fecha_inicio, fecha_fin)


@session_login_required
@role_required("Creador")
def dashboard_creador(request):
    user = current_user(request)
    artista = get_creator_artist(user)
    albumes = mongo_list_albums(artista_id=artista.artistaid if artista else None)
    canciones = mongo_list_songs(artista_id=artista.artistaid if artista else None)
    metrics = mongo_creator_metrics(artista.artistaid if artista else None)
    context = {
        "user_obj": user,
        "artista": artista,
        "albumes": albumes,
        "canciones": canciones,
        "metrics": metrics,
        "stats": {
            "albumes": len(albumes),
            "canciones": len(canciones),
            "reproducciones": metrics["reproducciones_totales"],
            "regalias": metrics["regalias_totales"],
        },
    }
    return render(request, "core/dashboard_creador.html", context)


def creator_metrics(artista_id):
    return mongo_creator_metrics(artista_id)


@session_login_required
@role_required("Creador", "Administrador")
def creador_albumes(request):
    user = current_user(request)
    is_admin = user.tipousuario == "Administrador"
    artista = None if is_admin else get_creator_artist(user)
    artist_choices = [(str(a.artistaid), a.nombre) for a in mongo_list_artists()] if is_admin else []
    form = MongoAlbumForm(request.POST or None, artist_choices=artist_choices, initial={"estado": "Activo"})
    if request.method == "POST" and form.is_valid():
        artista_id = int(form.cleaned_data["artistaid"]) if is_admin and form.cleaned_data["artistaid"] else (artista.artistaid if artista else None)
        if not artista_id:
            messages.error(request, "Selecciona un artista valido para el album.")
            return redirect("creador_albumes")
        album = mongo_create_album({"nombre": form.cleaned_data["nombre"], "fechaLanzamiento": form.cleaned_data["fechalanzamiento"], "artistaId": artista_id, "estado": form.cleaned_data["estado"]})
        messages.success(request, "Album creado correctamente.")
        notify_followers_new_release(album.artista.artistaid, album.nombre, "album")
        return redirect("creador_albumes")
    albumes = mongo_list_albums(artista_id=None if is_admin else (artista.artistaid if artista else None))
    return render(request, "core/creador_albumes.html", {"form": form, "albumes": albumes, "artista": artista, "is_admin_catalog": is_admin})


@session_login_required
@role_required("Creador", "Administrador")
def editar_album(request, album_id):
    user = current_user(request)
    is_admin = user.tipousuario == "Administrador"
    artista = None if is_admin else get_creator_artist(user)
    album = mongo_find_album(album_id)
    if not album or (not is_admin and (not artista or album.artista.artistaid != artista.artistaid)):
        messages.error(request, "El album no existe.")
        return redirect("creador_albumes")
    artist_choices = [(str(a.artistaid), a.nombre) for a in mongo_list_artists()] if is_admin else []
    initial = {"nombre": album.nombre, "fechalanzamiento": album.fechalanzamiento, "estado": album.estado, "artistaid": str(album.artista.artistaid) if album.artista else ""}
    form = MongoAlbumForm(request.POST or None, artist_choices=artist_choices, initial=initial)
    if request.method == "POST" and form.is_valid():
        payload = {"nombre": form.cleaned_data["nombre"], "fechaLanzamiento": form.cleaned_data["fechalanzamiento"], "estado": form.cleaned_data["estado"]}
        if is_admin and form.cleaned_data["artistaid"]:
            payload["artistaId"] = int(form.cleaned_data["artistaid"])
        mongo_update_album(album_id, payload)
        messages.success(request, "Album actualizado.")
        return redirect("creador_albumes")
    return render(request, "core/form_page.html", {"form": form, "title": "Editar album", "back_url": "creador_albumes"})


@session_login_required
@role_required("Creador", "Administrador")
def creador_canciones(request):
    user = current_user(request)
    is_admin = user.tipousuario == "Administrador"
    artista = None if is_admin else get_creator_artist(user)
    albumes = mongo_list_albums() if is_admin else mongo_list_albums(artista_id=artista.artistaid if artista else None)
    album_choices = [(str(album.albumid), f"{album.nombre} - {album.artista.nombre if album.artista else 'Sin artista'}") for album in albumes]
    form = MongoSongForm(request.POST or None, album_choices=album_choices, initial={"estado": "Activa"})
    if request.method == "POST" and form.is_valid():
        cancion = mongo_create_song(
            {
                "titulo": form.cleaned_data["titulo"],
                "duracion": form.cleaned_data["duracion"],
                "albumId": int(form.cleaned_data["albumid"]),
                "fechaLanzamiento": form.cleaned_data["fechalanzamiento"],
                "estado": form.cleaned_data["estado"],
            }
        )
        messages.success(request, "Cancion creada correctamente y publicada en el catalogo.")
        notify_followers_new_release(cancion.album.artista.artistaid, cancion.titulo, "cancion")
        return redirect("creador_canciones")
    canciones = mongo_list_songs(artista_id=None if is_admin else (artista.artistaid if artista else None))
    return render(request, "core/creador_canciones.html", {"form": form, "canciones": canciones, "albumes": albumes, "artista": artista, "is_admin_catalog": is_admin})


@session_login_required
@role_required("Creador", "Administrador")
def editar_cancion(request, cancion_id):
    user = current_user(request)
    is_admin = user.tipousuario == "Administrador"
    artista = None if is_admin else get_creator_artist(user)
    cancion = mongo_find_song(cancion_id)
    if not cancion or (not is_admin and (not artista or not cancion.album or cancion.album.artista.artistaid != artista.artistaid)):
        messages.error(request, "La cancion no existe.")
        return redirect("creador_canciones")
    albumes = mongo_list_albums() if is_admin else mongo_list_albums(artista_id=artista.artistaid if artista else None)
    album_choices = [(str(album.albumid), f"{album.nombre} - {album.artista.nombre if album.artista else 'Sin artista'}") for album in albumes]
    initial = {"titulo": cancion.titulo, "duracion": cancion.duracion, "albumid": str(cancion.album.albumid) if cancion.album else "", "fechalanzamiento": cancion.fechalanzamiento, "estado": cancion.estado}
    form = MongoSongForm(request.POST or None, album_choices=album_choices, initial=initial)
    if request.method == "POST" and form.is_valid():
        mongo_update_song(cancion_id, {"titulo": form.cleaned_data["titulo"], "duracion": int(form.cleaned_data["duracion"]), "albumId": int(form.cleaned_data["albumid"]), "fechaLanzamiento": form.cleaned_data["fechalanzamiento"], "estado": form.cleaned_data["estado"]})
        messages.success(request, "Cancion actualizada.")
        return redirect("creador_canciones")
    return render(request, "core/form_page.html", {"form": form, "title": "Editar cancion", "back_url": "creador_canciones"})


@session_login_required
@role_required("Creador", "Administrador")
def cambiar_estado_cancion(request, cancion_id):
    if request.method != "POST":
        return redirect("creador_canciones")
    user = current_user(request)
    is_admin = user.tipousuario == "Administrador"
    artista = None if is_admin else get_creator_artist(user)
    cancion = mongo_find_song(cancion_id)
    if not cancion or (not is_admin and (not artista or not cancion.album or cancion.album.artista.artistaid != artista.artistaid)):
        messages.error(request, "La cancion no existe.")
        return redirect("creador_canciones")
    nuevo_estado = mongo_toggle_song_status(cancion_id)
    messages.success(request, f"Estado actualizado a {nuevo_estado}.")
    return redirect("creador_canciones")


@session_login_required
@role_required("Administrador")
def dashboard_admin(request):
    return render(request, "core/dashboard_admin.html", mongo_admin_dashboard_context())


@session_login_required
@role_required("Administrador")
def admin_usuarios(request):
    form = AdminUserForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            mongo_create_user(
                {
                    "nombre": form.cleaned_data["nombre"],
                    "email": form.cleaned_data["email"],
                    "contrasena": form.cleaned_data["contrasena"] or "temporal123",
                    "tipoUsuario": form.cleaned_data["tipousuario"],
                    "pais": form.cleaned_data["pais"],
                    "estado": form.cleaned_data["estado"],
                    "fechaRegistro": timezone.now(),
                }
            )
            messages.success(request, "Usuario creado desde administracion.")
            return redirect("admin_usuarios")
        except Exception as exc:
            form.add_error(None, f"No fue posible crear el usuario: {exc}")
    return render(request, "core/admin_usuarios.html", {"form": form, "usuarios": mongo_list_users()})


@session_login_required
@role_required("Administrador")
def editar_usuario(request, usuario_id):
    usuario = mongo_find_user_by_id(usuario_id)
    if not usuario:
        messages.error(request, "El usuario no existe.")
        return redirect("admin_usuarios")
    initial = {"nombre": usuario.get("nombre"), "email": usuario.get("email"), "tipousuario": usuario.get("tipoUsuario"), "pais": usuario.get("pais"), "estado": usuario.get("estado")}
    form = AdminUserForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        payload = {"nombre": form.cleaned_data["nombre"], "email": form.cleaned_data["email"], "tipoUsuario": form.cleaned_data["tipousuario"], "pais": form.cleaned_data["pais"], "estado": form.cleaned_data["estado"]}
        if form.cleaned_data["contrasena"]:
            payload["contrasena"] = form.cleaned_data["contrasena"]
        mongo_update_user(usuario_id, payload)
        messages.success(request, "Usuario actualizado.")
        return redirect("admin_usuarios")
    return render(request, "core/form_page.html", {"form": form, "title": "Editar usuario", "back_url": "admin_usuarios"})


@session_login_required
@role_required("Administrador")
def eliminar_usuario(request, usuario_id):
    if request.method != "POST":
        return redirect("admin_usuarios")
    if request.session.get("usuarioId") == usuario_id:
        messages.warning(request, "No puedes inactivar tu propio usuario desde esta sesion.")
        return redirect("admin_usuarios")
    mongo_inactivate_user(usuario_id)
    messages.success(request, "Usuario inactivado correctamente.")
    return redirect("admin_usuarios")


@session_login_required
@role_required("Administrador")
def gestionar_artistas(request):
    disquera_choices = [(str(d.disqueraid), d.nombre) for d in mongo_list_disqueras()]
    form = MongoArtistForm(request.POST or None, disquera_choices=disquera_choices, initial={"estado": "Activo"})
    if request.method == "POST" and form.is_valid():
        mongo_create_artist(
            {
                "nombre": form.cleaned_data["nombre"],
                "pais": form.cleaned_data["pais"],
                "disqueraId": int(form.cleaned_data["disqueraid"]) if form.cleaned_data["disqueraid"] else None,
                "estado": form.cleaned_data["estado"],
            }
        )
        messages.success(request, "Artista creado.")
        return redirect("gestionar_artistas")
    return render(request, "core/gestionar_artistas.html", {"form": form, "artistas": mongo_list_artists()})


@session_login_required
@role_required("Usuario", "Creador", "Administrador")
def reportes_view(request):
    user = current_user(request)
    sync_subscription_status(request, user)
    role = user.tipousuario if user else None
    context = {"role": role}
    if role == "Usuario":
        filtro_form = ReportePeriodoForm(request.GET or None)
        fecha_inicio = fecha_fin = None
        if filtro_form.is_valid():
            fecha_inicio = filtro_form.cleaned_data.get("fechainicio")
            fecha_fin = filtro_form.cleaned_data.get("fechafin")
        context.update(mongo_user_report_context(user.usuarioid, fecha_inicio, fecha_fin))
        context["filtro_form"] = filtro_form
    elif role == "Creador":
        artista = get_creator_artist(user)
        context["metrics"] = mongo_creator_metrics(artista.artistaid if artista else None)
        context["artista"] = artista
    else:
        context.update(mongo_admin_report_context())
        context["regalia_form"] = CalculoRegaliasForm()
    return render(request, "core/reportes.html", context)


@session_login_required
@role_required("Usuario")
def eliminar_playlist(request, playlist_id):
    if request.method != "POST":
        return redirect("playlists")
    user = current_user(request)
    playlist = mongo_find_playlist(playlist_id)
    if not playlist or playlist.usuarioid != user.usuarioid:
        messages.error(request, "La playlist no existe.")
        return redirect("playlists")
    mongo_delete_playlist(playlist_id)
    messages.success(request, "Playlist eliminada correctamente.")
    return redirect("playlists")


@session_login_required
@role_required("Creador", "Administrador")
def eliminar_album(request, album_id):
    if request.method != "POST":
        return redirect("creador_albumes")
    user = current_user(request)
    is_admin = user.tipousuario == "Administrador"
    artista = None if is_admin else get_creator_artist(user)
    album = mongo_find_album(album_id)
    if not album or (not is_admin and (not artista or not album.artista or album.artista.artistaid != artista.artistaid)):
        messages.error(request, "El album no existe.")
        return redirect("creador_albumes")
    mongo_inactivate_album(album_id)
    messages.success(request, "Album ocultado del catalogo y canciones asociadas inactivadas.")
    return redirect("creador_albumes")


@session_login_required
@role_required("Creador", "Administrador")
def eliminar_cancion(request, cancion_id):
    if request.method != "POST":
        return redirect("creador_canciones")
    user = current_user(request)
    is_admin = user.tipousuario == "Administrador"
    artista = None if is_admin else get_creator_artist(user)
    cancion = mongo_find_song(cancion_id)
    if not cancion or (not is_admin and (not artista or not cancion.album or cancion.album.artista.artistaid != artista.artistaid)):
        messages.error(request, "La cancion no existe.")
        return redirect("creador_canciones")
    mongo_inactivate_song(cancion_id)
    messages.success(request, "Cancion eliminada del catalogo de usuario.")
    return redirect("creador_canciones")


@session_login_required
def notificaciones_view(request):
    user = current_user(request)
    notifications = list_notifications(user.usuarioid, limit=50)
    mark_notifications_as_read(user.usuarioid)
    return render(request, "core/notificaciones.html", {"notifications": notifications, "has_notification_table": True})


@session_login_required
@role_required("Administrador")
def calcular_regalias(request):
    if request.method != "POST":
        return redirect("reportes")
    form = CalculoRegaliasForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Revisa los datos del calculo de regalias.")
        return redirect("reportes")
    rows = mongo_calculate_royalties(form.cleaned_data["periodoinicio"], form.cleaned_data["periodofin"], form.cleaned_data["montoporreproduccion"])
    artistas_notificados = set()
    for row in rows:
        artist_owner = mongo_find_artist_by_id(row["artistaId"])
        if not artist_owner or artist_owner.artistaid in artistas_notificados:
            continue
        creator_user = next((u for u in mongo_list_users() if u.nombre == artist_owner.nombre and u.tipousuario == "Creador"), None)
        if creator_user:
            create_notification(
                creator_user.usuarioid,
                "Regalias generadas",
                f"Ya estan disponibles tus regalias del periodo {form.cleaned_data['periodoinicio']} al {form.cleaned_data['periodofin']}.",
                "success",
                "regalia",
                artist_owner.artistaid,
            )
            artistas_notificados.add(artist_owner.artistaid)
    messages.success(request, "Regalias calculadas en MongoDB.")
    return redirect("reportes")
