# Control de asistencia – Proyecto de Integración Continua

Proyecto grupal del módulo **Énfasis Profesional I (Integración Continua)** – Politécnico Grancolombiano.

Aplicación web que registra la **hora de entrada** y la **hora de salida** de una persona junto con la **ubicación** (latitud y longitud) desde la que marcó.

- **Entrega 1 (semana 3):** proyecto en GitHub y dos contenedores Docker comunicados entre sí.
- **Entrega 2 (semana 5):** características requeridas para implementar Jenkins.
- **Entrega 3 (semanas 7 y 8):** plataforma integrada con Jenkins y servicios de integración continua en la nube.

| Contenedor | Imagen base | Función | Puerto |
|---|---|---|---|
| `asistencia_web` | `python:3.12-slim` | Aplicación web Flask (página y API REST) | 5000 (publicado en el 8085 del equipo) |
| `asistencia_db` | `postgres:16-alpine` | Base de datos PostgreSQL | 5432 (solo dentro de la red Docker) |

Los dos contenedores comparten la red `red_asistencia`. La aplicación se conecta a la base usando el nombre del servicio (`db`), que Docker resuelve a la IP interna del contenedor.

## Cómo funciona

1. La persona escribe su documento y su nombre y pulsa **Marcar entrada**. El navegador pide permiso para leer la ubicación y la envía a la aplicación.
2. Al terminar pulsa **Marcar salida**; se guarda la hora y la ubicación de salida en la misma jornada.
3. La página lista las jornadas con hora de entrada, hora de salida, tiempo transcurrido y un enlace al mapa de cada ubicación.

Reglas:

- La hora la pone el servidor (reloj de la base de datos), no el navegador. Se muestra en la zona horaria `America/Bogota` (variable `ZONA_HORARIA`).
- La ubicación es obligatoria en la entrada y en la salida.
- Una persona solo puede tener una jornada abierta: no hay segunda entrada sin salida, ni salida sin entrada.

> Los navegadores solo entregan la ubicación en `localhost` o en sitios con HTTPS. Para usar la aplicación desde un celular hay que publicarla con HTTPS.

## Requisitos

- Docker Desktop (o Docker Engine con el plugin Compose)
- Git

## Cómo ejecutarlo

```bash
git clone https://github.com/andresno21-coder/control-asistencia-ci.git
cd control-asistencia-ci
cp .env.example .env        # opcional: cambie la clave
docker compose up -d --build
```

Abra <http://localhost:8085>.

## API

| Ruta | Método | Cuerpo (JSON) | Respuesta |
|---|---|---|---|
| `/api/entrada` | POST | `documento`, `nombre`, `latitud`, `longitud` | 201 con la hora de entrada; 409 si ya hay una entrada sin salida |
| `/api/salida` | POST | `documento`, `latitud`, `longitud` | 200 con hora de salida y tiempo; 409 si no hay entrada pendiente |
| `/api/registros` | GET | – | Lista de jornadas |
| `/health` | GET | – | Estado de la comunicación con la base de datos |

Ejemplo:

```bash
curl -X POST http://localhost:8085/api/entrada -H "Content-Type: application/json" \
  -d '{"documento":"1020304050","nombre":"Ana Rojas","latitud":4.637012,"longitud":-74.055318}'
```

## Cómo comprobar la comunicación entre contenedores

```bash
docker ps                                                     # los dos contenedores arriba
docker network inspect control-asistencia-ci_red_asistencia   # ambos en la misma red
curl http://localhost:8085/health                             # la web consulta a la base
docker exec asistencia_db psql -U asistencia_user -d asistencia -c "SELECT * FROM registros;"
docker exec asistencia_web python -m pytest -q                # pruebas unitarias
```

`/health` responde `"estado": "ok"` solo si el contenedor web logró consultar al contenedor de base de datos.

## Integración continua

Cada cambio que llega al repositorio se construye y se prueba de forma automática. Todas las herramientas ejecutan los mismos pasos: construir las dos imágenes, ejecutar las pruebas, levantar los dos contenedores y hacer la operación de ejemplo (`ci/verificar.sh`: marca una entrada y una salida por la API y comprueba que la jornada quedó en la base de datos).

| Herramienta | Tipo | Archivo de configuración | Cuándo se ejecuta |
|---|---|---|---|
| Jenkins | Servidor propio (contenedor) | `Jenkinsfile` y carpeta `jenkins/` | Revisa el repositorio cada dos minutos |
| GitHub Actions | Servicio en la nube | `.github/workflows/ci.yml` | En cada push y pull request |
| Semaphore | Servicio en la nube | `.semaphore/semaphore.yml` | En cada push |

Travis CI y Codeship, las herramientas de referencia del módulo, no se usaron: Codeship fue descontinuado por CloudBees en enero de 2026 y Travis CI exige un plan de pago. Se reemplazaron por GitHub Actions y Semaphore.

### Levantar Jenkins

```bash
cd jenkins
cp .env.example .env        # escriba la clave del administrador; .env no se sube al repositorio
docker compose up -d --build
```

Abra <http://localhost:8080> e ingrese con el usuario y la clave de `jenkins/.env`. La tarea `control-asistencia-ci` ya está creada (configuración como código en `jenkins/casc.yaml`) y construye sola cuando hay un commit nuevo en `main`.

Jenkins usa el motor de Docker del equipo a través del socket, así que los contenedores que levanta son los mismos `asistencia_web` y `asistencia_db`.

### Demostración

1. Haga un cambio pequeño, por ejemplo un texto de la página en `web/app.py`, y súbalo con `git push`.
2. En la pestaña **Actions** de GitHub y en el proyecto de Semaphore aparece una ejecución nueva de inmediato.
3. En Jenkins, antes de dos minutos, aparece una construcción nueva iniciada por «SCM change».
4. Al terminar, la aplicación en <http://localhost:8085> ya tiene el cambio.

Si una prueba falla, la construcción queda en rojo y Jenkins no reemplaza la versión que está funcionando.

## Estructura

```
control-asistencia-ci/
├── docker-compose.yml     # orquesta los dos contenedores y la red
├── Jenkinsfile            # flujo de Jenkins
├── .github/workflows/     # flujo de GitHub Actions
├── .env.example           # variables de entorno de ejemplo
├── ci/                    # verificación común a las herramientas
├── jenkins/               # Jenkins en contenedor (imagen, complementos, configuración)
├── web/                   # contenedor 1: aplicación
│   ├── Dockerfile
│   ├── app.py
│   ├── requirements.txt
│   ├── scripts/operacion_ejemplo.py
│   └── tests/test_app.py
├── db/                    # contenedor 2: base de datos
│   ├── Dockerfile
│   └── init.sql
└── docs/                  # documentos de las entregas y evidencias
```

## Detener y limpiar

```bash
docker compose down        # detiene y elimina los contenedores (conserva los datos)
docker compose down -v     # además borra el volumen con los datos
```

## Datos personales

La ubicación de una persona es un dato personal. Antes de usar la aplicación con datos reales hay que informar para qué se recoge y obtener la autorización del titular (Ley 1581 de 2012, Colombia). El repositorio solo contiene datos ficticios.

## Problemas conocidos

**`CERTIFICATE_VERIFY_FAILED` al construir las imágenes.** Ocurre en equipos donde un antivirus o proxy corporativo inspecciona el tráfico HTTPS: `pip` no reconoce el certificado con el que el antivirus vuelve a firmar la conexión. Solución: indicar la ruta de ese certificado en la variable `CA_CERT_FILE` del archivo `.env` (y de `jenkins/.env` para Jenkins). Los archivos `.env` están en `.gitignore`.

```
CA_CERT_FILE=C:/ruta/al/certificado.pem
```

El certificado se entrega a la construcción como *secret*: solo se usa durante la instalación de dependencias y no queda guardado en la imagen. Si la variable no existe se usa un archivo vacío (`ci/sin-certificado.pem`), que es lo que ocurre en los servicios en la nube.

**Jenkins no inicia la construcción después de recrear su contenedor.** El sondeo compara contra la última rama construida. Ejecute una construcción manual sobre `main`; las siguientes se inician solas.
