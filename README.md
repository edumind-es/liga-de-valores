# Liga de Valores

[![Liga de Valores. Ganan todos los partidos. No van primeros.](docs/capturas/portada.jpg)](https://liga.edumind.es)

Una liga escolar en la que no basta con ganar: también puntúan el juego limpio, el arbitraje y la grada.
Es gratis y se abre en el navegador.

**[Abrir Liga](https://liga.edumind.es)** · [Tus datos](#dónde-están-los-datos) · [Escribir a Luis](mailto:contacto@edumind.es)

## Del marcador a la clasificación

![El alumnado entra con un PIN, apunta el marcador, marca el juego limpio y lo envía; después se ve la clasificación](docs/capturas/pin-marcador-clasificacion.gif)

El alumnado entra con un PIN, apunta el resultado y valora el partido. Tú lo revisas antes de que cuente.
En la imagen va acelerado.

## Así es por dentro

| | |
|---|---|
| [![Clasificación con seis equipos; el que gana todo va segundo](docs/capturas/clasificacion.png)](docs/capturas/clasificacion.png)<br>**Clasificación**<br>Los Halcones ganan los cuatro partidos y van segundos. | [![Partido con marcador y casillas de juego limpio](docs/capturas/alumnado.png)](docs/capturas/alumnado.png)<br>**Lo que ve el alumnado**<br>Marcador y valoración, sin cuenta. |
| [![Notas de juego limpio y de arbitraje de un partido](docs/capturas/evaluacion.png)](docs/capturas/evaluacion.png)<br>**Lo que valoras tú**<br>Juego limpio, arbitraje y grada, partido a partido. | [![Jornada con tres partidos pendientes](docs/capturas/jornadas.png)](docs/capturas/jornadas.png)<br>**Calendario**<br>La app reparte los partidos y quién arbitra. |
| [![Perfil de un equipo con sus puntos deportivos y educativos](docs/capturas/equipo.png)](docs/capturas/equipo.png)<br>**Cada equipo**<br>De dónde salen sus puntos. | [![Marcador de voleibol con sets](docs/capturas/express.png)](docs/capturas/express.png)<br>**Marcador Express**<br>Un partido suelto, sin crear cuenta. |

Los nombres y los datos de las capturas son inventados.

## Qué más hace

- **Fútbol, voleibol, colpbol, ultimate, goalball, boccia…** El marcador cambia según el deporte.
- **Puedes poner tus propios criterios** en lugar de los que trae.
- **Si se corta el wifi a mitad de partido**, sigues apuntando y se envía al volver. Antes, pulsa «Preparar offline» y deja la app abierta. Si la cierras o la recargas, necesitas conexión para volver a entrar. Sin red tampoco se abre un partido con su PIN.
- **Fase final** con los equipos mejor clasificados.
- **Fichas de juegos** que inventa el alumnado, con pictogramas. Te llegan por correo.

## Antes de usarlo en clase

Cuánto vale cada cosa cambia la liga. De salida, un partido da 3 puntos por ganar, 2 por empatar y 1 por perder. El juego limpio suma 1, arbitrar bien suma 2 y animar bien suma 1. Cuéntaselo a los equipos el primer día.

Elige bien si usas los criterios de la app o los tuyos: después de crear la liga no se puede cambiar. Cada cuenta nueva puede tener tres ligas.

Pon nombres de equipo que no identifiquen a nadie. Si en el gimnasio no hay wifi, deja abierto el partido antes de bajar.

## Dónde están los datos

- **Con cuenta de docente**, la liga se guarda en el servidor de quien la ofrece. En liga.edumind.es, ese servidor es el del autor. Guarda tu usuario, tu correo si lo pones, los equipos, los partidos y las valoraciones. No hay cuentas ni lista de alumnado.
- **Con el Marcador Express**, el partido queda en tu navegador. Se pierde al cerrar la pestaña.

El riesgo está en dos sitios:

- **Las fichas de juegos y los compromisos de equipo piden el nombre del alumno.** No se guarda en la app, pero viaja en un correo hasta tu buzón. Si no quieres que circule, que firmen con el nombre del equipo.
- **Las notas que escribe el alumnado sobre un partido llegan al servidor** tal como las escriba. Quedan guardadas hasta que tú las borres.

No hay estadísticas de uso ni anuncios. El detalle está en [Privacidad](PRIVACY.md).

## ¿Qué necesitas?

| Tu caso | Ve aquí |
|---|---|
| Quiero probarlo ahora | [Abre Liga](https://liga.edumind.es) y elige «Marcador Express» |
| Quiero montar mi liga | Regístrate, crea la liga y añade los equipos |
| Quiero verlo aplicado | [Ejemplo didáctico](https://liga.edumind.es/ejemplo-didactico) |
| Quiero los datos en mi centro | [Cómo instalarlo](docs/instalacion-aula.md), para quien lleva la informática |
| Tengo que explicarlo en el centro | [Privacidad](PRIVACY.md) |
| Algo falla o no se entiende | [Cuéntalo aquí](https://github.com/edumind-es/liga-de-valores/issues), sin datos de alumnado |

## ¿Puedo usarla en mi clase?

Sí. Es gratis y no tienes que pedir permiso. Úsala con tu alumnado y compártela con tu claustro y con quien quieras.

**¿Puedo adaptarla?** También. Si publicas tu versión, mantén la misma licencia libre y cita el original.

**¿Y el logo de EDUmind?** Déjalo tal cual. Puedes usar la app y compartirla gratis con su nombre y su logo, sin pedir permiso ni deber nada. Si la modificas y publicas tu versión, ponle [otro nombre y otro logo](TRADEMARKS.md), para que se sepa que es tuya. Si quieres vender algo con la marca EDUmind, escríbeme antes.

Los pictogramas son de ARASAAC y no permiten uso comercial. El resto del material ajeno está en [Créditos](CREDITS.md).

Liga de Valores es un proyecto personal, no un producto oficial de ninguna administración.

**EDUmind® · Luis Vilela Acuña**

<sub>[Software libre](LICENSE): AGPL-3.0 o posterior, o EUPL-1.2, a tu elección. EDUmind® es marca registrada; puedes compartir gratis la app original con su nombre y su logo.</sub>

<details>
<summary><b>Para quien programa</b></summary>

Versión del código: 3.0.2 · [Cambios](CHANGELOG.md) · [Decisiones](DECISIONES.md) · [Privacidad](PRIVACY.md) · [Créditos](CREDITS.md) · [Colaborar](CONTRIBUTING.md)

Backend FastAPI (Python) con PostgreSQL y Redis, y frontend React (Vite). Este repositorio no contiene secretos, bases de datos ni configuración de ningún servidor.

### Qué guarda y con qué se comunica

En corto: el alumnado no tiene cuenta ni tabla; sin analítica; al abrir la app no se conecta con ningún tercero. El servidor guarda ligas, equipos, partidos, evaluaciones y fichas (sin nombre de alumno); el navegador guarda una copia offline y las preferencias de accesibilidad. Servicios opcionales del servidor: correo SMTP (fichas al docente), webhook de Discord (propuestas de deporte) y Nextcloud (copia de PDFs). Detalle completo, plazos y variables en [PRIVACY.md](PRIVACY.md).

### Instalar en un centro educativo (modo aula)

Para usar la liga en un centro sin depender de ningún servidor externo: un
solo comando levanta base de datos, backend, worker de correo y frontend en
cualquier equipo con [Docker](https://docs.docker.com/get-docker/), accesible
desde las tablets y pantallas de la red del centro. Los datos del alumnado no
salen de ese equipo.

```bash
git clone https://github.com/edumind-es/liga-de-valores.git
cd liga-de-valores
./scripts/instalar_aula.sh
```

El instalador genera credenciales locales, aplica las migraciones y ofrece
crear el usuario administrador. Guía completa (Windows, copias de seguridad,
actualizaciones, qué funciona sin internet): [docs/instalacion-aula.md](docs/instalacion-aula.md).

### Arrancar en local

Frontend:

```bash
cd frontend
npm ci
npm run dev        # o npm run build
```

Backend:

```bash
cd backend
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

Copia `.env.example` a `.env` en `backend/` y `frontend/` y rellénalos. Los valores del ejemplo son marcadores: genera secretos nuevos para cualquier despliegue real. También hay `docker-compose.yml` (backend, worker de correo, PostgreSQL, Redis y frontend).

### Pruebas

```bash
cd backend && pytest            # 158 pruebas (pytest-asyncio, SQLite en memoria)
cd frontend && npm run test:run # 10 pruebas Vitest + Testing Library
cd frontend && npm run lint
```

La integración continua (`.github/workflows/ci-cd.yml`) compila el frontend, comprueba el backend, valida que las migraciones de Alembic sean seguras y con una sola cabeza, y pasa `pip-audit`, `bandit` y Trivy sobre la imagen.

### Cómo modificarlo

**Mapa de carpetas**

- `backend/app/api/v1/` — un fichero por recurso de la API (`ligas.py`, `partidos.py`, `public.py` para el acceso por PIN, `tools.py` para las fichas, `tipos_deporte.py`, `criterios.py`…).
- `backend/app/models/` y `schemas/` — tablas SQLAlchemy y esquemas Pydantic.
- `backend/app/services/` — lógica: clasificación (`clasificacion_service.py`), PDF (`pdf_generator.py`), correo, Discord, Nextcloud, limpieza de fichas, PIN, códigos anónimos.
- `backend/app/core/mundos.py` — Los Cinco Mundos y el mapeo pedagógico por defecto.
- `backend/alembic/versions/` — migraciones; el catálogo de deportes vive aquí.
- `frontend/src/` — pantallas en `pages/`, componentes en `components/`, offline en `lib/offline/`, idiomas en `i18n/locales/`. Ver [frontend/README.md](frontend/README.md).

**Añadir un deporte**

1. Copia una migración como `backend/alembic/versions/011_add_new_sports.py` con una revisión nueva (`revises` = la cabeza actual, `alembic heads`).
2. Inserta en `tipos_deporte`: `nombre`, `codigo` (único, sin espacios), `tipo_marcador` (`goles`, `sets`, `puntos`, `tries` o `carreras`), `permite_empate`, `config` (JSON con las reglas del marcador: `puntos_para_ganar`, `sets_para_ganar`, `botones_puntuacion`, `tiempo_posesion_segundos`…), `icono`, `descripcion` y `categoria` (`alternativo`, `popular`, `tradicional`, `convencional`). Usa `ON CONFLICT (codigo) DO UPDATE` para que sea idempotente.
3. `alembic upgrade head`. El frontend lee el catálogo de la API: no hay que tocarlo. Si el deporte necesita un marcador distinto a los cinco tipos existentes, el componente está en `frontend/src/pages/Partidos/`.
4. Si prefieres no programar, propón el deporte en [liga.edumind.es/proponer-deporte](https://liga.edumind.es/proponer-deporte). En el modo aula esa página no existe: las propuestas van al catálogo común de EDUmind.

**Cambiar los criterios de valores o los mundos**

- Los criterios se crean por liga desde la app (`Ligas → Gestión de criterios`) o desde plantillas (`GET /api/v1/criterios/plantillas`, definidas en `backend/app/api/v1/criterios.py`); cada criterio lleva nombre, descripción, escala y mundo.
- Qué dimensión clásica va a qué mundo (deportivo → físico, árbitro → mental, grada → social, juego limpio → interior) se ajusta en `backend/app/core/mundos.py`, pensado para cambiarse sin tocar nada más.

**Añadir un idioma**: copia `frontend/src/i18n/locales/es.json` con el código nuevo y regístralo en `frontend/src/i18n/index.ts`.

**Desactivar servicios opcionales**: deja vacías `DISCORD_WEBHOOK_URL` o `NEXTCLOUD_*`; el SSO se apaga con `VITE_AUTHENTIK_ENABLED=false`; el correo necesita `MAIL_*` (sin él, las fichas no llegan al docente).

**Estilo**: colores solo a través de tokens CSS de `frontend/src/index.css`; tipografías en local; nada de CDN al abrir la app.

### Hecho con IA

Este recurso se ha desarrollado con vibe coding con asistencia de IA (Claude Code y ChatGPT), según la [política de IA de EDUmind](https://edumind.es/es/legal/ia). Lo que ha comprobado el autor:

- Las 158 pruebas automáticas del backend y las 10 del frontend pasan en cada cambio (integración continua en GitHub Actions, con auditoría de dependencias y de la imagen Docker).
- Las licencias del material ajeno, revisadas una a una en [CREDITS.md](CREDITS.md); los sonidos del marcador quedan pendientes de confirmar.
- Los textos que ve el alumnado (acceso por PIN, marcador Express, generador de fichas) y las reglas del catálogo de deportes.
- La ejecución en navegador de escritorio y móvil (375 px), con menú de accesibilidad y comprobación automática con axe.
- La unidad didáctica de ejemplo (`/ejemplo-didactico`) se organizó con IA y fue supervisada por el autor; avisa de que conviene contrastar las referencias curriculares con el decreto vigente.

### Colaborar

Se puede colaborar **sin programar**: contar cómo te ha ido en clase, reportar un fallo, revisar los textos o traducir. Todo el proyecto está en español. Empieza por [CONTRIBUTING.md](CONTRIBUTING.md) y el [código de conducta](CODE_OF_CONDUCT.md).

¿Un fallo de seguridad? No abras un issue público: ver [SECURITY.md](SECURITY.md).

Este repositorio es una *release saneada* para revisión y auditoría: no incluye secretos, configuración de despliegue ni datos de aula. Ver [OPEN_SOURCE_RELEASE.md](OPEN_SOURCE_RELEASE.md).

</details>
