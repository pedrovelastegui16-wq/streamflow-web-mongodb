from datetime import date, datetime

from django.core.management.base import BaseCommand

from core.mongo import get_collection
from core.mongo_repository import mongo_list_artists, mongo_list_users
from core.utils import create_notification


def _to_date(value):
    if isinstance(value, datetime):
        return value.date()
    return value


class Command(BaseCommand):
    help = "Actualiza popularidad diaria y notifica a creadores usando MongoDB."

    def handle(self, *args, **options):
        today = date.today()
        playbacks = list(get_collection("Reproduccion").find({}))
        albums = {row.get("albumId"): row for row in get_collection("Album").find({})}
        songs = {row.get("cancionId"): row for row in get_collection("Cancion").find({})}
        creators = {
            user.nombre: user
            for user in mongo_list_users()
            if user.tipousuario == "Creador" and user.estado == "Activo"
        }

        notified = 0
        for artista in mongo_list_artists(active_only=True):
            reproducciones = 0
            for playback in playbacks:
                song = songs.get(playback.get("cancionId"))
                album = albums.get(song.get("albumId")) if song else None
                if album and album.get("artistaId") == artista.artistaid and _to_date(playback.get("fechaHora")) == today:
                    reproducciones += 1

            creator = creators.get(artista.nombre)
            if not creator:
                continue
            create_notification(
                creator.usuarioid,
                "Metricas actualizadas",
                f"Las metricas del artista {artista.nombre} fueron actualizadas. Reproducciones del dia: {reproducciones}.",
                "info",
                "artista",
                artista.artistaid,
            )
            notified += 1

        self.stdout.write(self.style.SUCCESS(f"Creadores notificados: {notified}"))
