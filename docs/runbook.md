# Runbook: ejecutar y desplegar la API

Cómo ejecutar la API en local, cómo se despliega en Render y qué hacer si algo falla. Desplegamos directamente en Render como servicio de Python, sin Docker.

## Qué hace falta

- **Python 3.12.** El modelo es un pickle de fairnight y solo se ha comprobado con Python 3.12 y las versiones fijadas en `requirements.txt`. La versión está fijada en `.python-version`.
- **Git** y una copia del repositorio.
- **La carpeta `artifacts/`** con `final-model.pkl`, `SHA256SUMS`, `prediction-range.json` y `app-metadata.json`. Viene en el repositorio, así que no hay que descargar nada.
- Para desplegar: acceso a la cuenta de Render del equipo (las credenciales están en el canal de Slack, nunca en el repositorio).

## Ejecutar en local

Desde la raíz del repositorio:

```bash
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # opcional, los valores por defecto ya sirven
```

Servidor de desarrollo de Flask:

```bash
flask --app "src.api.main:create_app()" run
```

El mismo comando que usa Render, con gunicorn (macOS y Linux):

```bash
PORT=5000 gunicorn "src.api.main:create_app()" --bind 0.0.0.0:$PORT
```

La API queda en `http://127.0.0.1:5000`.

## Ejecutar los tests

```bash
python -m pytest -v
```

GitHub Actions ejecuta lo mismo en cada push y en cada pull request (`.github/workflows/ci.yml`): instala los requisitos en Python 3.12, comprueba que `artifacts/final-model.pkl` pesa menos de 100 MB (el límite de GitHub para un archivo) y lanza `pytest`.

## Variables de entorno

| Variable | Por defecto | Para qué sirve |
| --- | --- | --- |
| `ARTIFACTS_DIR` | `artifacts` | Carpeta con el modelo y sus metadatos |
| `PORT` | `5000` en local | Puerto de gunicorn. En Render lo define Render, no hay que tocarlo |

En local se pueden poner en un archivo `.env` (copia de `.env.example`). El archivo `.env` está en `.gitignore` y no se sube.

## Despliegue en Render

El repositorio incluye `render.yaml` con toda la configuración. Hay dos formas de crear el servicio; usad solo una.

### Opción A: Blueprint (recomendada)

1. Entrar en [Render](https://dashboard.render.com) con la cuenta del equipo.
2. **New** → **Blueprint** y elegir el repositorio `arman-mygits/proyecto-productivization-grupo-4`.
3. Render lee `render.yaml` y muestra el servicio `proyecto-productivization-grupo-4`. Pulsar **Apply**.

### Opción B: Web Service a mano

1. **New** → **Web Service** → conectar el repositorio de GitHub.
2. Rellenar los ajustes:

| Ajuste | Valor |
| --- | --- |
| Language / Runtime | Python 3 |
| Branch | `main` |
| Root Directory | vacío (la raíz del repositorio) |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn "src.api.main:create_app()" --bind 0.0.0.0:$PORT` |
| Instance Type | Free |
| Health Check Path (en Advanced) | `/health` |
| Variable de entorno | `ARTIFACTS_DIR` = `artifacts` |

3. **Create Web Service.**

En los dos casos, Render toma Python 3.12 del archivo `.python-version`. Con **Auto-Deploy** activado, cada fusión en `main` vuelve a desplegar. El primer build tarda unos minutos porque instala lightgbm, scikit-learn y pandas.

**URL pública:** `https://<nombre-del-servicio>.onrender.com` (aparece arriba en la página del servicio). Apuntadla en el README cuando esté desplegada.

## Comprobar que funciona

1. Health check:

   ```bash
   curl https://<servicio>.onrender.com/health
   ```

   Debe devolver `{"status": "ok"}` con HTTP 200.

2. Una predicción:

   ```bash
   curl -X POST https://<servicio>.onrender.com/predict \
     -H "Content-Type: application/json" \
     -d '{"neighbourhood": "Sol", "guests": 2}'
   ```

   Devuelve algo como `{"price_eur": 150, "range_eur": {"low": 98, "high": 215}}`.

3. El smoke test completo (comprueba `/health`, un `POST /predict` válido, uno inválido y un barrio desconocido):

   ```bash
   BASE_URL=https://<servicio>.onrender.com python scripts/smoke_test.py
   ```

## Fallos habituales

| Síntoma | Causa probable | Solución |
| --- | --- | --- |
| El build falla instalando paquetes, o el log dice que usa Python 3.13/3.14 | Render no está usando Python 3.12 | Comprobar que `.python-version` está en la raíz de `main` y contiene `3.12`. También se puede añadir la variable `PYTHON_VERSION` = `3.12.8` en **Environment** (tiene prioridad sobre el archivo). Después, **Manual Deploy** → **Clear build cache & deploy**. |
| `ModuleNotFoundError`, `AttributeError` o un aviso de versión al cargar el modelo | Versiones de paquetes distintas de las fijadas | Instalar exactamente `requirements.txt` en Python 3.12. No subir versiones sin comprobar que el modelo sigue cargando. |
| `final-model.pkl does not match its checksum` | El pickle y `SHA256SUMS` vienen de commits distintos, o el archivo se ha modificado | Copiar los dos archivos juntos desde fairnight o desde `main`. |
| `SHA256SUMS is missing` o `No such file` en `artifacts/` | `ARTIFACTS_DIR` apunta a otra carpeta, o falta un archivo | Dejar `ARTIFACTS_DIR=artifacts` y comprobar que los cuatro archivos están en `main`. |
| `Failed to find attribute 'create_app'` o `No module named 'src'` | El comando de inicio no se ejecuta desde la raíz, o la API aún no está en `main` | Dejar vacío el Root Directory y comprobar que `src/api/main.py` define `create_app()`. |
| Render marca el deploy como fallido aunque la app arranca | El health check no llega a `/health` | Comprobar que el Health Check Path es `/health` y que gunicorn usa `--bind 0.0.0.0:$PORT`. |
| La primera petición tarda 30-60 segundos | El plan gratuito duerme el servicio tras 15 minutos sin tráfico | Es normal. Antes de la demo, abrir `/health` un par de minutos antes para despertarlo. |
| HTTP 400 en `/predict` | La entrada está fuera de los valores permitidos | Ver `GET /options` o el contrato de la API en `docs/project_plan_es.md`. |
