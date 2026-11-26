from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import Mision, Nave, Rol, Usuario
from .services import asignar_mision, finalizar_mision


class ServiciosMisionTests(TestCase):
    def test_ana_puede_cambiar_de_funcion_al_terminar_una_mision(self):
        orion = Nave.objects.create(nombre="Orión", tamano=Nave.Tamano.PEQUENA)
        apolo = Nave.objects.create(nombre="Apolo", tamano=Nave.Tamano.PEQUENA)
        ana = Usuario.objects.create(dni="00000001A", nombre="Ana", rol=Rol.CAPITAN)
        equipo = [
            Usuario.objects.create(
                dni=f"{numero:08d}A",
                nombre=f"Usuario {numero}",
                rol=Rol.TRIPULANTE,
            ).pk
            for numero in range(2, 6)
        ]

        primera = asignar_mision("Misión Orión", orion.pk, [ana.pk], equipo)
        self.assertIsNone(primera.fecha_fin)
        self.assertEqual(primera.participaciones.get(usuario=ana).funcion, Rol.CAPITAN)

        with self.assertRaisesMessage(ValidationError, "ya está en una misión"):
            asignar_mision("Misión Apolo", apolo.pk, [equipo[0]], [ana.pk] + equipo[1:])

        primera = finalizar_mision(primera.pk, True, ["Kepler-22b"])
        self.assertEqual(primera.estado, Mision.Estado.EXITO)
        self.assertIsNotNone(primera.fecha_fin)
        self.assertTrue(primera.exoplaneta_set.filter(nombre="Kepler-22b").exists())

        segunda = asignar_mision(
            "Misión Apolo", apolo.pk, [equipo[0]], [ana.pk] + equipo[1:]
        )
        self.assertEqual(segunda.participaciones.get(usuario=ana).funcion, Rol.TRIPULANTE)