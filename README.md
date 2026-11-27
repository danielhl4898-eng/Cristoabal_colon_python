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

## Aportación de Daniel

### 1. CRUD de usuarios

Se ha implementado un CRUD de usuarios con los siguientes endpoints:

**GET: `/listarUsuarios/`**

Obtiene todos los usuarios registrados. Si no existen usuarios, devuelve el mensaje `"No existen usuarios"`.

**GET: `/mostrarUsuario/{id}`**

Recibe mediante la URL el ID del usuario que se desea consultar y devuelve toda su información. Si no se encuentra, devuelve un código HTTP 404.

**POST: `/crearUsuario/`**

Permite registrar un nuevo usuario mediante un cuerpo JSON como el siguiente:

```json
{
    "dni": "12345678A",
    "nombre": "Daniel",
    "rol": "capitan"
}
```

Los campos restantes tienen el valor `false` por defecto.

**PATCH: `/actuUsuario/{id}`**

Recibe mediante la URL el ID del usuario que se desea actualizar.

Ejemplo de cuerpo JSON:

```json
{
    "nombre": "soslasisisaas",
    "rol": "tripulante",
    "misiones_largas": true,
    "explorador_cortas_distancias": true,
    "conflictivo": true,
    "cocinero": true,
    "mantenimiento": true
}
```

Se pueden modificar únicamente los campos deseados. Los campos que no se incluyan en el cuerpo de la petición conservarán sus valores anteriores.

**DELETE: `/elimUsuario/{id}`**

Recibe mediante la URL el ID del usuario que se desea eliminar.

### 2. Endpoints de misiones

**GET: `/listarParticipantesMision/{id}`**

Recibe mediante la URL el ID de una misión y devuelve sus participantes, indicando sus nombres, identificadores y funciones dentro de la misión (capitán o tripulante).

**GET: `/planetasDescubiertos/{id}`**

Recibe mediante la URL el ID de un usuario y devuelve los exoplanetas descubiertos en las misiones exitosas en las que haya participado como capitán.

**POST: `/crearMision/`**

Permite crear y asignar una misión a una nave, indicando sus capitanes y tripulantes.

Ejemplo de cuerpo JSON:

```json
{
    "nombre": "Nombre de ejemplo para la misión",
    "nave_id": 1,
    "capitanes": [1],
    "tripulantes": [2, 3, 4, 5]
}
```

Los números representan los identificadores de los registros que se quieren asignar. En este ejemplo, el capitán es el usuario con ID 1 y los tripulantes son los usuarios con IDs 2, 3, 4 y 5.

**POST: `/finalizarMision/{id}`**

Permite finalizar una misión indicando si ha terminado con éxito o ha fracasado.

En caso de éxito, se pueden registrar los exoplanetas descubiertos:

```json
{
    "exito": true,
    "exoplanetas": [
        "Kepler-22b",
        "Proxima Centauri b"
    ]
}
```

En caso de fracaso, no se pueden registrar exoplanetas:

```json
{
    "exito": false,
    "exoplanetas": []
}
```

