from django.contrib import admin

# Register your models here.
from .models import Usuario, Nave, Mision, Participacion, Exoplaneta

admin.site.register(Usuario)
admin.site.register(Nave)
admin.site.register(Mision)
admin.site.register(Participacion)
admin.site.register(Exoplaneta)
