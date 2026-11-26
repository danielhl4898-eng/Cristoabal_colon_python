"""
URL configuration for cristobalColon project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path

from misiones import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path("listarUsuarios/", views.listar_usuarios, name="listar_usuarios"),
    path("crearUsuario/", views.crear_usuario, name="crear_usuario"),
    path("mostrarUsuario/<int:id>", views.mostrar_usuario_id, name="mostrar_usuario_id"),
    path("actuUsuario/<int:id>", views.actualizar_usuario_id, name="actualizar_usuario_id"),
    path("elimUsuario/<int:id>", views.eliminar_usuario_id, name="eliminar_usuario_id"),
    path("crearMision/", views.crear_mision, name="crear_mision"),
    path("finalizarMision/<int:id>", views.finalizar_mision_en_vista, name="finalizar_mision"),
    path("listarParticipantesMision/<int:id>", views.listar_participantes_mision, name="listar_participantes_mision"),
    path("planetasDescubiertos/<int:id>", views.listar_planetas_descubiertos_capi, name="listar_planetas_descubiertos_capi"),
]
