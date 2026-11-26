from django.db import models

# Create your models here.

class Rol(models.TextChoices):
    CAPITAN = "capitan"
    TRIPULANTE = "tripulante"

class Usuario(models.Model):

    dni = models.CharField(max_length=10, unique=True)
    nombre = models.CharField(max_length=100)
    rol = models.CharField(choices=Rol.choices, max_length=10)
    misiones_largas = models.BooleanField(default=False)
    explorador_cortas_distancias = models.BooleanField(default=False)
    conflictivo = models.BooleanField(default=False)
    cocinero = models.BooleanField(default=False)
    mantenimiento = models.BooleanField(default=False)
    def __str__(self):
        return self.nombre


class Nave(models.Model):
    class Tamano(models.TextChoices):
        PEQUENA = "pequena"
        MEDIANA = "mediana"
        GRANDE = "grande"
    nombre = models.CharField(max_length=100)
    tamano = models.CharField(choices=Tamano.choices, max_length=10)
    def __str__(self):
        return self.nombre

class Mision(models.Model):
    class Estado(models.TextChoices):
        EN_CURSO = "en_curso"
        EXITO = "exito"
        FRACASO = "fracaso"
    nombre = models.CharField(max_length=100)
    nave = models.ForeignKey(Nave, on_delete=models.CASCADE)
    estado = models.CharField(choices=Estado.choices, max_length=10, default=Estado.EN_CURSO)
    fecha_inicio = models.DateTimeField(auto_now_add=True) #el auto_now_add es para que se indique el inicio en el momento de crear
    fecha_fin = models.DateTimeField(null=True, blank=True) #el null = True es para que el campo pueda ser null, porque una mision que acaba de iniciar aun no tiene fecha de fin y esas cosas
    def __str__(self):
        return self.nombre


class Participacion(models.Model):
    mision = models.ForeignKey(Mision, on_delete=models.CASCADE, related_name="participaciones")
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name="participaciones")
    funcion = models.CharField(max_length=10, choices=Rol.choices)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["mision", "usuario"], name="usuario_solo_en_una_mision")]

class Exoplaneta(models.Model):
    nombre = models.CharField(max_length=100)
    mision = models.ForeignKey(Mision, on_delete=models.CASCADE)
    def __str__(self):
        return self.nombre



