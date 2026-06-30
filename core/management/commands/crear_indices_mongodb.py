from django.core.management.base import BaseCommand

from core.mongo import ensure_mongo_indexes


class Command(BaseCommand):
    help = "Crea los indices MongoDB recomendados para StreamFlow."

    def handle(self, *args, **options):
        ensure_mongo_indexes()
        self.stdout.write(self.style.SUCCESS("Indices MongoDB creados o verificados correctamente."))
