from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import Mision, Nave, Rol, Usuario
from .services import asignar_mision, finalizar_mision
from .factorias import crear_mision_de_prueba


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

    def test_acepta_los_limites_de_tripulacion(self):
        casos = [
            (Nave.Tamano.MEDIANA, 1, 8),
            (Nave.Tamano.MEDIANA, 1, 10),
            (Nave.Tamano.GRANDE, 2, 11),
            (Nave.Tamano.GRANDE, 2, 30),
        ]
        usuarios = [
            Usuario.objects.create(
                dni=f"{numero:08d}T",
                nombre=f"Usuario {numero}",
                rol=Rol.TRIPULANTE,
            ).pk
            for numero in range(1, 33)
        ]

        for tamano, numero_capitanes, numero_tripulantes in casos:
            with self.subTest(tamano=tamano, tripulantes=numero_tripulantes):
                nave = Nave.objects.create(nombre="Nave de prueba", tamano=tamano)
                capitanes = usuarios[:numero_capitanes]
                tripulantes = usuarios[
                              numero_capitanes:numero_capitanes + numero_tripulantes
                              ]

                mision = asignar_mision("Exploración", nave.pk, capitanes, tripulantes)

                self.assertEqual(
                    mision.participaciones.filter(funcion=Rol.CAPITAN).count(),
                    numero_capitanes,
                )
                self.assertEqual(
                    mision.participaciones.filter(funcion=Rol.TRIPULANTE).count(),
                    numero_tripulantes,
                )

                finalizar_mision(mision.pk, False)

    def test_rechaza_una_nave_grande_con_un_solo_capitan(self):
        nave = Nave.objects.create(nombre="Nave grande", tamano=Nave.Tamano.GRANDE)

        with self.assertRaisesMessage(ValidationError, "La nave requiere 2"):
            asignar_mision("Exploración", nave.pk, [1], list(range(2, 13)))

        self.assertFalse(Mision.objects.filter(nave=nave).exists())

    def test_rechaza_tripulaciones_fuera_de_los_limites(self):
        casos = [
            (Nave.Tamano.MEDIANA, 1, 7),
            (Nave.Tamano.MEDIANA, 1, 11),
            (Nave.Tamano.GRANDE, 2, 10),
            (Nave.Tamano.GRANDE, 2, 31),
        ]

        for tamano, numero_capitanes, numero_tripulantes in casos:
            with self.subTest(tamano=tamano, tripulantes=numero_tripulantes):
                nave = Nave.objects.create(nombre="Nave de prueba", tamano=tamano)
                capitanes = list(range(1, numero_capitanes + 1))
                tripulantes = list(range(100, 100 + numero_tripulantes))

                with self.assertRaisesMessage(ValidationError, "La nave requiere entre"):
                    asignar_mision("Exploración", nave.pk, capitanes, tripulantes)

                self.assertFalse(Mision.objects.filter(nave=nave).exists())

    def test_rechaza_exoplanetas_en_una_mision_fallida(self):
        mision = crear_mision_de_prueba("Orión", Nave.Tamano.PEQUENA, 90000000)

        with self.assertRaisesMessage(ValidationError, "misión exitosa"):
            finalizar_mision(mision.pk, False, ["Kepler-22b"])

        mision.refresh_from_db()
        self.assertEqual(mision.estado, Mision.Estado.EN_CURSO)
        self.assertIsNone(mision.fecha_fin)
        self.assertFalse(mision.exoplaneta_set.exists())

    def test_no_permite_finalizar_una_mision_dos_veces(self):
        mision = crear_mision_de_prueba("Orión", Nave.Tamano.PEQUENA, 90000000)
        finalizar_mision(mision.pk, False)

        with self.assertRaisesMessage(ValidationError, "ya ha finalizado"):
            finalizar_mision(mision.pk, True, ["Kepler-22b"])

        mision.refresh_from_db()
        self.assertEqual(mision.estado, Mision.Estado.FRACASO)
        self.assertIsNotNone(mision.fecha_fin)
        self.assertFalse(mision.exoplaneta_set.exists())