from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Comando retirado: StreamFlow ahora usa MongoDB como unica fuente de datos."

    def handle(self, *args, **options):
        raise CommandError(
            "La migracion desde SQL Server fue retirada. "
            "Carga o administra los datos directamente en MongoDB."
        )
