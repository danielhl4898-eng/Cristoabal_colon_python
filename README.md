## Datos de prueba

Desde la carpeta `cristobalColon`, donde está `manage.py`, ejecuta:

```powershell
python manage.py migrate
python manage.py generar_datos_prueba
```

El comando crea tres misiones: Orión en curso, Kepler exitosa con el
exoplaneta Kepler-22b y Apolo fallida. También crea las naves y sus
participantes. Ejecuta la carga una vez por base de datos local.

## Pruebas de las reglas de misión

```powershell
python manage.py test misiones.tests
```

Las pruebas comprueban los límites de tripulación, el número de capitanes,
la disponibilidad de los usuarios y el cambio de función entre misiones.
También verifican que una misión fallida no admite exoplanetas y que una
misión cerrada no puede finalizarse de nuevo.

## Aportación de Adri

Implementación de los servicios de asignación y finalización de misiones,
migración para permitir que la fecha de fin quede vacía mientras la misión
está en curso, factoría de datos de prueba y pruebas de las reglas de misión.