from django.urls import path

from . import views

urlpatterns = [
    # Flujo general y autenticacion.
    path("", views.home, name="home"),
    path("login/", views.login_view, name="login"),
    path("registro/", views.registro_view, name="registro"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard_router, name="dashboard_router"),
    path("dashboard/usuario/", views.dashboard_usuario, name="dashboard_usuario"),
    path("dashboard/creador/", views.dashboard_creador, name="dashboard_creador"),
    path("dashboard/admin/", views.dashboard_admin, name="dashboard_admin"),

    # Catalogo y acciones del usuario final.
    path("catalogo/", views.catalogo_canciones, name="catalogo_canciones"),
    path("catalogo/<int:cancion_id>/reproducir/", views.reproducir_cancion, name="reproducir_cancion"),
    path("catalogo/<int:cancion_id>/descargar/", views.descargar_cancion, name="descargar_cancion"),
    path("catalogo/<int:cancion_id>/like/", views.dar_like_cancion, name="dar_like_cancion"),
    path("artistas/<int:artista_id>/seguir/", views.seguir_artista, name="seguir_artista"),

    # Playlists del usuario.
    path("playlists/", views.playlists_view, name="playlists"),
    path("playlists/<int:playlist_id>/", views.playlist_detalle, name="playlist_detalle"),
    path("playlists/<int:playlist_id>/canciones/<int:cancion_id>/agregar/", views.agregar_cancion_playlist, name="agregar_cancion_playlist"),
    path("playlists/<int:playlist_id>/canciones/<int:cancion_id>/eliminar/", views.eliminar_cancion_playlist, name="eliminar_cancion_playlist"),
    path("playlists/<int:playlist_id>/canciones/<int:cancion_id>/mover/", views.mover_cancion_playlist, name="mover_cancion_playlist"),
    path("playlists/<int:playlist_id>/eliminar/", views.eliminar_playlist, name="eliminar_playlist"),

    # Suscripciones y pagos.
    path("suscripcion/", views.mi_suscripcion, name="mi_suscripcion"),
    path("suscripcion/pago/", views.simular_pago, name="simular_pago"),
    path("suscripcion/cancelar/", views.cancelar_suscripcion, name="cancelar_suscripcion"),

    # Panel del creador.
    path("creador/albumes/", views.creador_albumes, name="creador_albumes"),
    path("creador/albumes/<int:album_id>/editar/", views.editar_album, name="editar_album"),
    path("creador/albumes/<int:album_id>/eliminar/", views.eliminar_album, name="eliminar_album"),
    path("creador/canciones/", views.creador_canciones, name="creador_canciones"),
    path("creador/canciones/<int:cancion_id>/editar/", views.editar_cancion, name="editar_cancion"),
    path("creador/canciones/<int:cancion_id>/estado/", views.cambiar_estado_cancion, name="cambiar_estado_cancion"),
    path("creador/canciones/<int:cancion_id>/eliminar/", views.eliminar_cancion, name="eliminar_cancion"),

    # Panel administrativo y reportes globales.
    path("admin-panel/usuarios/", views.admin_usuarios, name="admin_usuarios"),
    path("admin-panel/usuarios/<int:usuario_id>/editar/", views.editar_usuario, name="editar_usuario"),
    path("admin-panel/usuarios/<int:usuario_id>/eliminar/", views.eliminar_usuario, name="eliminar_usuario"),
    path("admin-panel/artistas/", views.gestionar_artistas, name="gestionar_artistas"),
    path("admin-panel/regalias/calcular/", views.calcular_regalias, name="calcular_regalias"),
    path("reportes/", views.reportes_view, name="reportes"),
    path("notificaciones/", views.notificaciones_view, name="notificaciones"),
]
