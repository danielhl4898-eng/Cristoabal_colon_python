from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import Exoplaneta, Mision, Nave, Participacion, Rol, Usuario


# Cada tamaño indica: mínimo de tripulantes, máximo de tripulantes y capitanes.
REQUISITOS_NAVE = {
    Nave.Tamano.PEQUENA: (4, 4, 1),
    Nave.Tamano.MEDIANA: (8, 10, 1),
    Nave.Tamano.GRANDE: (11, 30, 2),
}


@transaction.atomic
def asignar_mision(nombre, nave_id, capitanes, tripulantes):
    nave = Nave.objects.get(pk=nave_id)
    minimo, maximo, capitanes_requeridos = REQUISITOS_NAVE[nave.tamano]

    if len(capitanes) != capitanes_requeridos:
        raise ValidationError(f"La nave requiere {capitanes_requeridos} capitán(es).")

    if not minimo <= len(tripulantes) <= maximo:
        raise ValidationError(f"La nave requiere entre {minimo} y {maximo} tripulantes.")

    ids_usuarios = capitanes + tripulantes

    if len(ids_usuarios) != len(set(ids_usuarios)):
        raise ValidationError("Hay usuarios repetidos en la misión.")

    usuarios = list(
        Usuario.objects.select_for_update().filter(pk__in=ids_usuarios).order_by("pk")
    )
    if len(usuarios) != len(ids_usuarios):
        raise ValidationError("Alguno de los usuarios no existe.")

    usuarios_ocupados = Participacion.objects.filter(
        usuario_id__in=ids_usuarios,
        mision__estado=Mision.Estado.EN_CURSO,
    ).exists()

    if usuarios_ocupados:
        raise ValidationError("Alguno de los usuarios ya está en una misión en curso.")

    mision = Mision(
        nombre=nombre,
        nave=nave,
        estado=Mision.Estado.EN_CURSO,
        fecha_inicio=timezone.now(),
    )
    mision.full_clean()
    mision.save()

    for usuario_id in capitanes:
        Participacion.objects.create(
            mision=mision, usuario_id=usuario_id, funcion=Rol.CAPITAN
        )

    for usuario_id in tripulantes:
        Participacion.objects.create(
            mision=mision, usuario_id=usuario_id, funcion=Rol.TRIPULANTE
        )

    return mision


@transaction.atomic
def finalizar_mision(mision_id, exito, exoplanetas=()):
    mision = Mision.objects.select_for_update().get(pk=mision_id)

    if mision.estado != Mision.Estado.EN_CURSO:
        raise ValidationError("La misión ya ha finalizado.")

    if not exito and exoplanetas:
        raise ValidationError("Solo se pueden registrar exoplanetas en una misión exitosa.")

    mision.estado = Mision.Estado.EXITO if exito else Mision.Estado.FRACASO
    mision.fecha_fin = timezone.now()
    mision.save(update_fields=["estado", "fecha_fin"])

    for nombre in exoplanetas:
        planeta = Exoplaneta(nombre=nombre, mision=mision)
        planeta.full_clean()
        planeta.save()

    return mision