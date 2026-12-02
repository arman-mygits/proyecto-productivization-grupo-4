# Grupo 4 - Plan del proyecto: API Flask + modelo de ML

English version: [project_plan.md](project_plan.md)

Entregamos una API en Flask que sirve el modelo de precios preentrenado de [fairnight](https://github.com/mpartovifar/fairnight), desplegada en Render con una URL pública, para la presentación del miércoles 9 de diciembre. Cada persona presenta la parte que ha construido.

Entregables del enunciado: el repositorio, `requirements.txt`, instrucciones paso a paso para ejecutar en local y desplegar, la URL del servicio, ejemplos de peticiones y respuestas, una breve documentación técnica, el documento de Git y la presentación (10 minutos más 5 de preguntas).

> Si usáis un asistente de IA, dadle este archivo, la estructura del repositorio y `docs/fairnight_usage_guide.md`. Ejecutad los tests y la app en local antes de abrir una PR.

## Empieza aquí

1. Busca tu nombre en la tabla de roles y lee solo tu propia sección de abajo.
2. Crea tu rama desde un `main` actualizado (mira las reglas de trabajo con Git).
3. Haz tus tareas en orden y ejecuta los tests antes de cada push.
4. Abre una pull request cuando se cumpla tu línea "Terminado cuando" y pide la revisión a tu revisor (mira quién revisa la PR de quién).
5. Cuando se fusione tu PR, escribe tu sección de `docs/git_workflow.md`.

## Cómo encajan las piezas

Una petición va del usuario, pasa por la API de Beatriz, llega al modelo de Arman y vuelve:

`usuario` → **Beatriz: API** (comprueba la entrada, devuelve errores) → **Arman: modelo** (`predict`, calcula un precio) → **Beatriz: API** (envía la respuesta JSON) → `usuario`

| | Arman: parte del modelo | Beatriz: parte de la API |
| --- | --- | --- |
| **Archivos** | `artifacts/`, `src/features/build_features.py`, `src/models/predict.py` | `config/settings.py`, `src/api/main.py`, `src/api/schemas.py` |
| **Qué hace** | Comprueba el archivo del modelo y lo carga una vez; convierte un listing en las columnas del modelo; calcula el precio y el rango | Recibe la petición HTTP; valida la entrada; devuelve errores 400 y 404 claros; envía la respuesta JSON |
| **Qué entrega al otro** | `predict(listing)` devuelve `{"price_eur": 150, "range_eur": {"low": 98, "high": 215}}`; `get_options()` devuelve los barrios válidos (con su puntuación de ubicación), tipos de propiedad y servicios | Un diccionario `listing` validado con las claves `neighbourhood`, `studio`, `guests`, `beds`, `bathrooms`, `min_nights`, `property_type`, `amenities` |
| **Qué necesita del otro** | Un diccionario `listing` validado | `predict()` y `get_options()` |

Configuración compartida: `config/settings.py` lee `ARTIFACTS_DIR` del entorno (por defecto `artifacts`) y la API arranca con `gunicorn "src.api.main:create_app()"`.

Solo `predict.py` abre el archivo del modelo. Docker y Render solo ejecutan la API con la carpeta `artifacts/` incluida, así que nadie más necesita cargar el modelo.

David y Ameerah trabajan alrededor de esas dos partes:

| | David: Docker, CI, despliegue | Ameerah: documentación y código de apoyo |
| --- | --- | --- |
| **Archivos** | `requirements.txt`, `.env.example`, `docker/`, `.github/workflows/ci.yml`, `docs/runbook.md` | `src/utils/logging.py`, `scripts/smoke_test.py`, `README.md`, `docs/architecture.md`, `docs/git_workflow.md`, presentación |
| **Qué hace** | Empaqueta la API con `artifacts/` en una imagen Docker; ejecuta los tests en CI; despliega en Render | Comprueba la API en marcha con el smoke test; escribe el README, el documento de arquitectura, el documento de Git y la presentación |
| **Qué usa de los demás** | El `create_app()` de Beatriz y los `artifacts/` de Arman | Las rutas del contrato de la API; el trabajo terminado de Arman y Beatriz para documentarlo |
| **Qué entrega a los demás** | El `requirements.txt` fijado, la comprobación de CI en cada PR y la URL pública | El smoke test que David ejecuta contra la URL desplegada y los documentos de la entrega |

Hasta que se fusione la PR de Arman, Beatriz usa un `predict` falso que devuelve la forma de respuesta de arriba.

## Roles

| Rol | Responsable | Rama |
| --- | --- | --- |
| 1. Modelo y features | Arman | `feat/modelo` |
| 2. API | Beatriz | `feat/api` |
| 3. Docker, CI, despliegue | David | `feat/docker` |
| 4. Documentación y código de apoyo | Ameerah | `feat/docs` |

**Arman, modelo y features** (rama `feat/modelo`)

1. Copiar `final-model.pkl`, `SHA256SUMS`, `prediction-range.json` y `app-metadata.json` de la carpeta `models/` de fairnight a `artifacts/`.
2. Escribir `src/features/build_features.py`: convertir un diccionario `listing` en una tabla de una fila con las columnas del modelo, en el orden de `app-metadata.json` (`feature_columns`). `location_score` sale del barrio, `bedrooms` e `is_studio` de `studio`, `accommodates` de `guests` y `minimum_nights` de `min_nights`. La función `build_row` de `examples/flask-api/app.py` en fairnight muestra la correspondencia.
3. Escribir `src/models/predict.py`: comprobar el checksum del archivo con `SHA256SUMS`, cargar el modelo una sola vez con `joblib` y exponer `predict(listing)` y `get_options()` como en la tabla de arriba. Limitar el precio a 20-300 EUR y añadir el rango de `prediction-range.json`, como en la guía de fairnight.
4. Escribir `tests/test_features.py` y `tests/test_predict.py`.
5. Escribir `docs/model_card.md`: qué hace el modelo, sus límites, crédito a fairnight e Inside Airbnb.

Terminado cuando `predict(...)` devuelve precio y rango para una entrada válida y los tests pasan.

Estado: hecho y subido en `feat/modelo`; a la espera de la revisión de Beatriz.

**Beatriz, API** (rama `feat/api`)

1. Escribir `config/settings.py`: leer `ARTIFACTS_DIR` (por defecto `artifacts`) y construir rutas con `pathlib`.
2. Escribir `src/api/main.py` con `create_app()` y las rutas del contrato de la API de abajo. Usar un `predict` falso hasta que se fusione el `predict.py` de Arman.
3. Escribir `src/api/schemas.py`: validar las entradas, devolver errores 400 y 404 claros como `{"error": "mensaje"}` y rechazar lo que quede fuera del alcance del modelo (otros barrios, más de 2 huéspedes).
4. Escribir los tests de los endpoints en `tests/` con el cliente de pruebas de Flask.
5. Escribir `docs/api_examples.md`: para cada ruta, una petición `curl` y su respuesta, más un ejemplo de error 400 y otro de 404.

Terminado cuando todas las rutas responden en local con `flask --app "src.api.main:create_app()" run` y los tests pasan.

**Ameerah, documentación y código de apoyo** (rama `feat/docs`)

1. Escribir `src/utils/logging.py`: una función que fija el formato y el nivel de los logs.
2. Escribir `scripts/smoke_test.py`: tomar la URL base de `BASE_URL` (por defecto `http://127.0.0.1:5000`) y comprobar que `/health` devuelve 200, `POST /predict` con datos válidos devuelve 200, con datos inválidos devuelve 400 y con un barrio desconocido devuelve 404.
3. Escribir `README.md`, detallado y desde cero hasta el despliegue (borrador ahora, completar al final). Secciones: el problema y qué hace el modelo (con crédito a fairnight); instalación (Python 3.12, entorno virtual, `pip install -r requirements.txt`); ejecutar la API en local; ejecutar los tests; cada ruta con un ejemplo `curl` (enlace a `docs/api_examples.md`); ejecutar con Docker; desplegar en Render (enlace a `docs/runbook.md`); los límites del modelo.
4. Escribir `docs/architecture.md`: el flujo petición, API, `build_features`, `predict`, modelo, respuesta, con un diagrama sencillo; las carpetas principales; las decisiones técnicas (modelo preentrenado, comprobación del checksum, Render).
5. Preparar la presentación (10 minutos), con español en todas las diapositivas, una diapositiva cada una: el problema, el modelo y sus límites, las rutas con una demo en directo, la arquitectura, el despliegue, el flujo de Git del equipo. Cada persona presenta su parte.
6. Al final, crear `docs/git_workflow.md`: una sección por persona con su rama, los mensajes de commit (de `git log`), los enlaces a las pull requests, quién revisó y capturas de las PRs. Cada persona escribe primero su propia sección.

Terminado cuando los pasos del README funcionan en un clon limpio y la presentación está lista.

**David, Docker, CI y despliegue** (rama `feat/docker`)

Tú no cargas el modelo. Lo carga la API al arrancar, desde la carpeta `artifacts/`, así que tu imagen debe contener `artifacts/`, `src/` y `config/`.

1. Escribir `requirements.txt`: partir del `examples/flask-api/requirements.txt` de fairnight, con versiones fijadas, añadir `gunicorn` y `pytest` si faltan y mantener Python 3.12. Otras versiones pueden impedir que el modelo cargue.
2. Escribir `.env.example` con `ARTIFACTS_DIR=artifacts`.
3. Escribir `docker/Dockerfile`: `python:3.12-slim`, instalar los requisitos, copiar `src/`, `config/` y `artifacts/` y ejecutar `gunicorn "src.api.main:create_app()" --bind 0.0.0.0:$PORT`.
4. Escribir `docker/docker-compose.yml`: un servicio que construye esa imagen y mapea el puerto.
5. Escribir `.github/workflows/ci.yml`: en cada push y PR, usar Python 3.12, instalar los requisitos y ejecutar `pytest`.
6. Escribir `docs/runbook.md`: qué hace falta (Python 3.12, Docker); cómo ejecutar con `docker compose up --build`; las variables de entorno; el despliegue en Render paso a paso con los ajustes usados; cómo comprobar que funciona (`/health` y `scripts/smoke_test.py`); soluciones a fallos habituales (el modelo no carga, versión de Python incorrecta, servicio dormido).
7. Al final, cuando `main` tenga el modelo y la API: crear un Web Service en Render desde el repositorio de GitHub. Comando de build `pip install -r requirements.txt`, comando de inicio `gunicorn "src.api.main:create_app()"` y fijar Python 3.12 en los ajustes de Render. Los servicios gratuitos se duermen, así que la primera petición puede tardar.

Terminado cuando la URL pública responde a `/health` con HTTP 200.

**Todos:** escribir vuestra propia sección del documento de Git (vuestras ramas, commits y PRs) y presentar la parte que habéis construido.

Si David y Ameerah no se incorporan: Arman asume también las tareas de David y Beatriz las de Ameerah.

**Orden de trabajo**

1. Todos empiezan ya, cada uno en su propia rama.
2. La PR de Arman se fusiona primero, para que Beatriz sustituya su predicción falsa por la real.
3. La PR de la API de Beatriz se fusiona a continuación.
4. David despliega en Render cuando `main` tenga el modelo y la API.
5. Ameerah termina al final el README, la presentación y el documento de Git.

## Contrato de la API (propuesta)

| Ruta | Requisito del enunciado | Devuelve |
| --- | --- | --- |
| `GET /health` | Estado del servicio | `{"status": "ok"}`, HTTP 200 |
| `GET /options` | Extra | Barrios, tipos de propiedad y servicios válidos |
| `GET /neighbourhood/<name>` | Parámetro en el path | Puntuación de ubicación del barrio, 404 si no existe |
| `GET /predict?neighbourhood=Sol&guests=2` | Parámetros en la query | Precio y rango con los campos de la query, 400 si no son válidos |
| `POST /predict` (cuerpo JSON) | Cuerpo JSON | Precio y rango con el cuerpo, 400 si no es válido |

Entradas: `neighbourhood` (obligatorio: Embajadores, Universidad, Palacio, Sol, Cortes o Justicia), `guests` (1 o 2), `beds` (1 o 2), `bathrooms` (1, 1.5 o 2), `studio` (true o false), `min_nights` (1 a 30), `property_type`, `amenities` (indicadores true/false). Respuesta: `{"price_eur": 150, "range_eur": {"low": 98, "high": 215}}`. Errores: HTTP 400 o 404 con `{"error": "mensaje"}`. Se rechaza todo lo que quede fuera de los seis barrios del modelo o con más de 2 huéspedes.

## Reglas de trabajo con Git

1. Clonar una vez y configurar vuestra identidad: `git clone https://github.com/arman-mygits/proyecto-productivization-grupo-4.git`, luego `git config user.name "Tu Nombre"` y `git config user.email "tu@email"`.
2. Actualizar `main` antes de empezar: `git checkout main` y `git pull`.
3. Crear vuestra propia rama y no subir nunca a `main`: `git checkout -b feat/<tu-area>`.
4. Hacer commits pequeños y frecuentes: `git add -A` y `git commit -m "Mensaje claro"`.
5. Subir la rama: `git push -u origin feat/<tu-area>`.
6. Abrir una pull request hacia `main` en GitHub; otra persona la aprueba y la fusiona.
7. Tras la fusión, volver al paso 2.

**Quién revisa la pull request de quién**

| Autor | Revisor |
| --- | --- |
| Arman | Beatriz |
| Beatriz | Arman |
| David | Ameerah |
| Ameerah | David |

El revisor lee los cambios, comprueba que se cumple la línea "Terminado cuando" de esa tarea, ejecuta los tests si la PR tiene código y aprueba o pide cambios. Si David y Ameerah no se incorporan, Arman y Beatriz siguen revisándose entre ellos.

## Acceso a Render

Las credenciales de Render no se guardan en el repositorio ni en ningún documento. Se comparten en privado dentro del canal de Slack del equipo.

## Decisiones por confirmar

- [ ] Roles: Arman en modelo y features, Beatriz en API; quién cubre Docker/CI y documentación.
- [ ] Desplegar en Render.
- [x] Idioma: documentos en inglés y español; todas las diapositivas incluyen español.
- [ ] Fecha de entrega: el enunciado dice "9 de mayo", probablemente un error por 9 de diciembre; confirmar con el profesor.
