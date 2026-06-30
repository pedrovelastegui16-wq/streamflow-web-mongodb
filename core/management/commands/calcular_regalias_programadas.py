from datetime import date, timedelta

from django.core.management.base import BaseCommand

from core.mongo_repository import mongo_calculate_royalties, mongo_find_artist_by_id, mongo_list_users
from core.utils import create_notification


class Command(BaseCommand):
    help = "Calcula regalias del mes anterior y notifica a creadores usando MongoDB."

    def handle(self, *args, **options):
        first_day_current_month = date.today().replace(day=1)
        periodo_fin = first_day_current_month - timedelta(days=1)
        periodo_inicio = periodo_fin.replace(day=1)
        rows = mongo_calculate_royalties(periodo_inicio, periodo_fin, 0.0100)

        creators = {
            user.nombre: user
            for user in mongo_list_users()
            if user.tipousuario == "Creador" and user.estado == "Activo"
        }
        notified = 0
        notified_artists = set()

        for row in rows:
            artista = mongo_find_artist_by_id(row["artistaId"])
            if not artista or artista.artistaid in notified_artists:
                continue
            creator = creators.get(artista.nombre)
            if not creator:
                continue
            create_notification(
                creator.usuarioid,
                "Regalias generadas",
                f"Se generaron tus regalias del periodo {periodo_inicio} al {periodo_fin}.",
                "success",
                "regalia",
                artista.artistaid,
            )
            notified += 1
            notified_artists.add(artista.artistaid)

        self.stdout.write(self.style.SUCCESS(f"Regalias calculadas y creadores notificados: {notified}"))
