from collections import Counter, defaultdict
from datetime import datetime

from django.core.management.base import BaseCommand

from core.mongo import get_collection, next_collection_sequence
from core.mongo_repository import mongo_list_users
from core.utils import create_notification


class Command(BaseCommand):
    help = "Genera recomendaciones automaticas diarias segun el historial en MongoDB."

    def handle(self, *args, **options):
        song_genres = defaultdict(list)
        for row in get_collection("CancionGenero").find({}):
            song_genres[row.get("cancionId")].append(row.get("generoId"))

        active_songs = list(get_collection("Cancion").find({"estado": "Activa"}))
        total = 0

        usuarios = [
            user
            for user in mongo_list_users()
            if user.tipousuario == "Usuario" and user.estado == "Activo"
        ]
        for usuario in usuarios:
            history = list(get_collection("Reproduccion").find({"usuarioId": usuario.usuarioid}))
            heard_song_ids = {row.get("cancionId") for row in history}
            genre_counter = Counter()
            for playback in history:
                for genero_id in song_genres.get(playback.get("cancionId"), []):
                    genre_counter[genero_id] += 1

            genre_ids = [genre_id for genre_id, _ in genre_counter.most_common(3)]
            if not genre_ids:
                continue

            songs = [
                song
                for song in active_songs
                if song.get("cancionId") not in heard_song_ids
                and set(song_genres.get(song.get("cancionId"), [])).intersection(genre_ids)
            ][:3]

            for song in songs:
                exists = get_collection("Recomendacion").find_one(
                    {"usuarioId": usuario.usuarioid, "cancionId": song.get("cancionId")}
                )
                if exists:
                    continue
                recommendation_id = next_collection_sequence(
                    "recomendaciones.recomendacionId",
                    "Recomendacion",
                    "recomendacionId",
                )
                get_collection("Recomendacion").insert_one(
                    {
                        "_id": recommendation_id,
                        "recomendacionId": recommendation_id,
                        "usuarioId": usuario.usuarioid,
                        "cancionId": song.get("cancionId"),
                        "motivo": "Recomendacion automatica diaria por historial",
                        "fechaGeneracion": datetime.utcnow(),
                    }
                )
                total += 1

            if songs:
                create_notification(
                    usuario.usuarioid,
                    "Recomendaciones actualizadas",
                    "Tus recomendaciones musicales personalizadas fueron actualizadas automaticamente.",
                    "info",
                    "recomendacion",
                    usuario.usuarioid,
                )

        self.stdout.write(self.style.SUCCESS(f"Recomendaciones generadas: {total}"))
