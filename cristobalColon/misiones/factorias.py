from .models import Nave, Rol, Usuario
from .services import REQUISITOS_NAVE, asignar_mision


def crear_mision_de_prueba(nombre, tamano, primer_dni):
    nave = Nave.objects.create(nombre=f"Nave de {nombre}", tamano=tamano)
    minimo_tripulantes, _, numero_capitanes = REQUISITOS_NAVE[tamano]

    capitanes = []
    tripulantes = []

    for indice in range(numero_capitanes + minimo_tripulantes):
        es_capitan = indice < numero_capitanes
        rol = Rol.CAPITAN if es_capitan else Rol.TRIPULANTE

        usuario = Usuario.objects.create(
            dni=f"{primer_dni + indice:08d}T",
            nombre=f"{nombre} - Participante {indice + 1}",
            rol=rol,
            misiones_largas=indice % 5 == 0,
            explorador_cortas_distancias=indice % 5 == 1,
            conflictivo=indice % 5 == 2,
            cocinero=indice % 5 == 3,
            mantenimiento=indice % 5 == 4,
        )

        if es_capitan:
            capitanes.append(usuario.pk)
        else:
            tripulantes.append(usuario.pk)

    return asignar_mision(nombre, nave.pk, capitanes, tripulantes)