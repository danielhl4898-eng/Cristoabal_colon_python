from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from misiones.factorias import crear_mision_de_prueba
from misiones.models import Nave, Usuario
from misiones.services import finalizar_mision


class Command(BaseCommand):
    help = "Genera tres misiones espaciales de prueba."

    @transaction.atomic
    def handle(self, *args, **options):
        if Usuario.objects.filter(dni="90000000T").exists():
            raise CommandError("El primer DNI de prueba ya existe en esta base de datos.")

        orion = crear_mision_de_prueba("Orión", Nave.Tamano.PEQUENA, 90000000)
        kepler = crear_mision_de_prueba("Kepler", Nave.Tamano.MEDIANA, 90000100)
        apolo = crear_mision_de_prueba("Apolo", Nave.Tamano.GRANDE, 90000200)

        finalizar_mision(kepler.pk, True, ["Kepler-22b"])
        finalizar_mision(apolo.pk, False)

        self.stdout.write(self.style.SUCCESS(
            f"Misiones creadas. Orión ({orion.pk}) en curso, "
            f"Kepler ({kepler.pk}) exitosa y Apolo ({apolo.pk}) fallida."
        ))