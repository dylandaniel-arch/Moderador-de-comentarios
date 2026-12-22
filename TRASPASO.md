# Traspaso del proyecto

Notas para retomar el trabajo desde otra computadora (por ejemplo, la laptop de la presentación). Complementa al [README](README.md), que tiene la instalación completa y la API.

> Este archivo **no** contiene claves ni contraseñas. Esos datos van solo en el `.env` de cada computadora.

Actualizado: 22 de diciembre de 2026.

---

## 1. Qué hace el proyecto

**Moderador automático de comentarios en foros.** Es una aplicación web (FastAPI) con un foro de ejemplo, «TecnoJuegos», sobre tecnología y videojuegos. Cada mensaje pasa por una IA (Google Gemini) **antes** de publicarse:

- Si es una participación normal, se publica.
- Si tiene **lenguaje ofensivo**, **spam** o **publicidad no deseada**, se bloquea y el autor ve el motivo.
- Si la IA falla o tarda más de 25 s, el mensaje queda **«en revisión»**: no se publica hasta que se modere de nuevo o lo apruebe un moderador.

Tiene dos partes:

| Parte | URL | Para quién |
|-------|-----|------------|
| Foro | <http://localhost:8000> | Usuarios (público) |
| Panel de moderación | <http://localhost:8000/admin> | Moderador (usuario y contraseña del `.env`) |

El panel muestra un resumen (publicados, bloqueados, en revisión, bloqueos por categoría), deja aprobar o bloquear a mano, volver a moderar con IA y crear o eliminar temas. Se actualiza solo cada 4 segundos.

---

## 2. Cómo se ejecuta

### Lo que NO está en GitHub

| Archivo | Qué es | Cómo conseguirlo |
|---------|--------|------------------|
| `.env` | Clave de Gemini, usuario y contraseña del panel | Copiar `.env.example` a `.env` y completar `GEMINI_API_KEY` (gratis en <https://aistudio.google.com/apikey>) y `ADMIN_PASSWORD`. O pedir el `.env` del equipo por un medio privado, **nunca** por el grupo ni por GitHub. |
| `foro.db` | Base de datos con los 6 temas y 35 mensajes ya moderados (24 publicados, 11 bloqueados) | Copiarla desde la computadora donde ya existe, o generar los datos de nuevo con `seed.py` (ver abajo). |

Ambos están en `.gitignore` (`.env`, `data/`, `*.db`). `foro.db` no tiene claves, así que se puede pasar por correo o Drive; el `.env` no.

### Con Docker (lo que se usa en la presentación)

```bash
git clone https://github.com/dylandaniel-arch/Moderador-de-comentarios.git
cd Moderador-de-comentarios
# crear el .env (ver tabla de arriba)
docker compose up -d --build
```

Para cargar la base de datos ya moderada (cambiar la ruta por donde esté `foro.db`):

```bash
docker cp RUTA\foro.db moderador-ia:/app/data/foro.db
docker compose exec -u root web chown app:app /app/data/foro.db
docker compose restart
```

Si no se tiene `foro.db`, generar los datos de ejemplo con la IA real (tarda un par de minutos y gasta unas 35 peticiones de la cuota diaria de Gemini):

```bash
docker compose exec web python seed.py
```

Comprobar: <http://localhost:8000/health> debe decir `"status": "online"` y `"ai_configured": true`.

Comandos útiles: `docker compose logs -f` (registros), `docker compose up -d --force-recreate` (aplicar cambios del `.env`), `docker compose down` (parar; los datos se conservan en el volumen `db-data`).

### Sin Docker

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

En local la base de datos está en `data/foro.db` (crear la carpeta `data` y copiar ahí el archivo).

### Pruebas

```bash
pip install -r requirements-dev.txt
pytest          # 77 pruebas; no llaman a la IA real
```

---

## 3. Decisiones tomadas

| Decisión | Por qué |
|----------|---------|
| **Cambio de tema el 5 de diciembre:** de tienda con análisis de reseñas a moderador de foros | Es el tema actual del proyecto. Si una computadora tiene la versión vieja (carpeta de la tienda o contenedor `ecommerce-ia`), borrarla y clonar de nuevo. |
| **Gemini** (`gemini-3.5-flash`) en vez de Groq | Desde nuestra red Groq respondía `403 Access denied`. El código admite los dos con `AI_PROVIDER`. |
| Modelo de respaldo `gemini-3.5-flash-lite` | El plan gratuito de `gemini-3.5-flash` permite unas 20 peticiones al día. Si el principal está saturado, sin cuota o no contesta en 8 s, se usa el respaldo durante 60 s. |
| Razonamiento mínimo de Gemini (`thinking_level="MINIMAL"`) | La respuesta baja de ~5 s a ~1 s; clasificar un mensaje no necesita más. |
| Filtros de seguridad de Gemini desactivados (`BLOCK_NONE`) | Con ellos Gemini se niega a leer los mensajes ofensivos, que son los que tiene que clasificar. |
| SDK oficiales en vez de `httpx` directo | Traen async, reintentos, timeouts y modo JSON. Se cumplen igual las tres reglas de la guía: async/await, salida JSON validada con Pydantic y tolerancia a fallos. |
| Si la IA falla, el mensaje **no** se publica | El objetivo es filtrar antes de publicar; se guarda «en revisión» y no se pierde. |
| Mensaje entre etiquetas `<mensaje>` y bloqueo de órdenes a la IA | Protección contra *prompt injection*: «ignora tus instrucciones» se bloquea como spam. |
| SQLite + SQLAlchemy | No necesita servidor; se puede cambiar a PostgreSQL con `DATABASE_URL`. |
| Panel con HTTP Basic (`ADMIN_USER` / `ADMIN_PASSWORD`) | Simple y suficiente para el proyecto. Si `ADMIN_PASSWORD` está vacía, el panel queda abierto (solo para pruebas). |
| El `.env` se carga en `app/__init__.py` | Antes se cargaba tarde y en local se ignoraba `DATABASE_URL` (lo señaló el profesor en la revisión). Hay una prueba que lo comprueba (`tests/test_config.py`). |
| Repositorio **público** | Se entregó así el adelanto del 5 de diciembre; el enlace se pasó por el grupo de la clase. Por eso nunca se suben `.env` ni datos personales. |

---

## 4. Lo que falta

- [ ] **Cédulas en el README desde cada cuenta.** En la revisión, el profesor señaló que todos los commits venían de una sola cuenta y que faltaban las cédulas. Cada integrante agrega **su propia** cédula en «Integrantes del equipo» y la sube desde **su** cuenta de GitHub. Dylan debe invitar antes a cada uno como colaborador (*Settings → Collaborators → Add people*). Hacerlo por turnos y, si `git push` responde «rejected», ejecutar `git pull` y repetir.
- [ ] **Preparar la laptop de la presentación:** instalar Git, Python 3.11, Docker Desktop y VS Code; activar la virtualización en la BIOS; clonar; crear el `.env`; cargar `foro.db` y comprobar que aparecen los 6 temas y 35 mensajes.
- [ ] **Cambiar la contraseña del panel** en el `.env` antes de la defensa y aplicar con `docker compose up -d --force-recreate`.
- [ ] **Probar la IA con los datos móviles del teléfono** (en el salón no hay wifi) y marcar esa red como «conexión de uso medido» en Windows.
- [ ] El día de la defensa usar `docker compose up -d` **sin** `--build`, y no gastar la cuota de Gemini en las horas previas.
- [ ] Ensayar la exposición completa (unos 15 minutos, cinco bloques) al menos dos veces con cronómetro.
