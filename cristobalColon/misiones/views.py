import json

from django.forms import model_to_dict
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt

from .services import asignar_mision, finalizar_mision

from misiones.models import Usuario, Mision, Nave, Rol


def listar_usuarios(request):
    if request.method != "GET":
        return JsonResponse("METODO EQUIVOCADO CABRONAZO")

    usuarios = Usuario.objects.all().values()
    if usuarios.count() == 0:
        return JsonResponse("No hay usuarios", status = 404, safe = False)
    return JsonResponse(list(usuarios), safe=False)

@csrf_exempt
def crear_usuario(request):
    if request.method != "POST":
        return JsonResponse("METODO EQUIVOCADO CABRONAZO")
    try:
        datos =json.loads(request.body)
        usuarioNuevo = Usuario.objects.create(
            dni=datos["dni"],
            nombre=datos["nombre"],
            rol=datos["rol"],
        )
        return JsonResponse({
            "mensaje": "Se ha creado correctamente",
            "usuario": usuarioNuevo.id
        }, status = 201)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status = 500)

def mostrar_usuario_id(request, id):
    if request.method != "GET":
        return JsonResponse("METODO EQUIVOCADO CABRONAZO")
    try:
        usuario = Usuario.objects.get(id=id)

    except Usuario.DoesNotExist:
        return JsonResponse("Usuario no encontrado", status = 404)

    return JsonResponse({"USUARIO": model_to_dict(usuario)}, status=200)

@csrf_exempt
def actualizar_usuario_id(request, id):
    if request.method != "PATCH":
        return JsonResponse("METODO EQUIVOCADO CABRONAZO")
    try:
        usuario = Usuario.objects.get(id=id)
        datos =json.loads(request.body)
        for campo in datos:
            usuario.__setattr__(campo, datos[campo])
        usuario.save()
    except Usuario.DoesNotExist:
        return JsonResponse("Usuario no encontrado", status = 404)
    except Exception as e:
        return JsonResponse({"error": str(e),"comprueba" : "datos del body"}, status = 500)
    return JsonResponse({"Mensaje" : "Usuario actualizado correctamente"}, status=200)

@csrf_exempt
def eliminar_usuario_id(request, id):
    if request.method != "DELETE":
        return JsonResponse("METODO EQUIVOCADO CABRONAZO")
    try:
        usuarioAEliminar = Usuario.objects.get(id=id)
        usuarioAEliminar.delete()
    except Usuario.DoesNotExist:
        return JsonResponse({"Error":"Usuario no encontrado"}, status = 404)
    return JsonResponse({"Mensaje": "Usuario eliminado correctamente"}, status=200)

@csrf_exempt
def crear_mision(request):#En teoría da error hasta que haga merge de lo de adri, asi que de momento god (?)
    if request.method != "POST":
        return JsonResponse("METODO EQUIVOCADO CABRONAZO",safe=False)
    try:
        datos =json.loads(request.body)

        misionNueva = asignar_mision(
            nombre=datos["nombre"],
            nave_id=datos["nave_id"],
            capitanes=datos["capitanes"],
            tripulantes=datos["tripulantes"]
        )
        return JsonResponse({"Mensaje": "Se ha creado la misión correctamente","id mision": misionNueva.id}, status = 201)
    except Nave.DoesNotExist:
        return JsonResponse("Nave no encontrada", status = 404, safe=False)
    except Exception as e:
        return JsonResponse("Error al crear mision", status = 500, safe=False)

@csrf_exempt
def finalizar_mision_en_vista(request, id): #En teoría da error hasta que haga merge de lo de adri, asi que de momento god (?)
    if request.method != "POST":
        return JsonResponse("METODO EQUIVOCADO CABRONAZO",safe=False)
    try:
        datos = json.loads(request.body)
        exoplanetas = datos.get("exoplanetas", [])
        mision = finalizar_mision(mision_id=id,exito=datos["exito"],exoplanetas=exoplanetas)
    except Mision.DoesNotExist:
        return JsonResponse("Mision no existe", status = 404, safe=False)
    except Exception as e:
        return JsonResponse("Error al finalizar mision", status = 500, safe=False)
    return JsonResponse("Misión finalizada correctamente", status=200, safe=False)

def listar_participantes_mision(request, id):
    if request.method != "GET":
        return JsonResponse("METODO EQUIVOCADO CABRONAZO",safe=False)
    try:
        mision = Mision.objects.get(id=id)
        participaciones = mision.participaciones.all()
        usuarios = []
        for participacion in participaciones:
            usuario = participacion.usuario
            usuarios.append({"id":usuario.id, "nombre": usuario.nombre, "funcion": participacion.funcion})
        return JsonResponse({"mision": mision.nombre, "participantes": list(usuarios)}, status=200)
    except Mision.DoesNotExist:
        return JsonResponse("Mision no existe", status=404, safe=False)
    except Exception as e:
        return JsonResponse("Error al listar los participantes de la mision", status=500, safe=False)

def listar_planetas_descubiertos_capi(request, id):
    if request.method != "GET":
        return JsonResponse("METODO EQUIVOCADO CABRONAZO",safe=False)
    try:
        usuario = Usuario.objects.get(id=id)

        participaciones = usuario.participaciones.filter(funcion=Rol.CAPITAN, mision__estado=Mision.Estado.EXITO)
        planetas_descubiertos = []

        for participacion in participaciones:
            exoplanetas = participacion.mision.exoplaneta_set.all()
            for planeta in exoplanetas:
                planetas_descubiertos.append({"id": planeta.id, "nombre": planeta.nombre})

        return JsonResponse({"capitan": usuario.nombre, "planetas": planetas_descubiertos}, status=200)
    except Usuario.DoesNotExist:
        return JsonResponse("Usuario no encontrado", status=404, safe=False)
    except Exception as e:
        return JsonResponse("Error al conseguir los planetas", status=500, safe=False)