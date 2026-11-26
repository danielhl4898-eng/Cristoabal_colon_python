import json

from django.forms import model_to_dict
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt

from misiones.models import Usuario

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