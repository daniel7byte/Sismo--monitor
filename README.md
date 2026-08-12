# Sismo Monitor · Cali y Pacífico colombiano

Monitoreo sísmico propio que corre **en tu computador**: consulta USGS, EMSC y GEOFON cada 30
segundos, filtra por las zonas y radios que configures, **suena una alarma generada localmente**
y guarda el **histórico de alertas** con mapa.

Nació del evento del **10 de agosto de 2026, M7.4 en San José del Palmar (Chocó)**, a 158 km de
Cali y 110 km de profundidad, que se sintió fuerte en la ciudad. Esa zona viene preconfigurada
como zona vigilada, junto con Cali y la subducción del Pacífico.

> **Esto no es alerta temprana.** Los catálogos publican el sismo *después* de detectarlo: la
> latencia real va de decenas de segundos a varios minutos. Sirve para enterarte rápido y para
> llevar registro, no para ganar segundos antes de que llegue la onda. Para alerta temprana real
> haría falta procesar en vivo las estaciones del SGC.

---

## Arranque rápido con Docker (un solo comando)

Necesitas Docker Desktop u OrbStack corriendo. Desde la raíz del repositorio:

```bash
docker compose up --build
```

Eso levanta todo: backend, monitoreo y dashboard.

- Dashboard: <http://localhost:3000>
- API y docs: <http://localhost:8000/docs>

Las siguientes veces basta `docker compose up -d`. Para detenerlo, `docker compose down`.

Comandos útiles con el stack arriba:

```bash
docker compose logs -f backend                      # ver el monitoreo en vivo
docker compose exec backend sismo alerts --days 30  # histórico por terminal
docker compose exec backend sismo backfill --days 365
docker compose exec backend sismo zones
```

Todo el estado (config, base de datos y los WAV) queda en `./data/` de tu máquina, así que
sobrevive a `docker compose down` y se puede editar o respaldar directamente.

> **Sonido en Docker.** Un contenedor Linux no tiene acceso a los parlantes del Mac, así que la
> alarma nativa y la voz quedan desactivadas (`SISMO_LOCAL_AUDIO=0`). El backend igual sintetiza
> los WAV y los sirve en `/api/sfx/<nivel>.wav`: **el dashboard los reproduce en el navegador**,
> con el mismo sonido. Si quieres la alarma por parlantes y el anuncio hablado, corre el backend
> nativo con uv como se explica abajo. En ambos casos hay que dejar el dashboard abierto o el
> proceso corriendo: si nada está encendido, no hay alerta.

---

## Instalación nativa (con alarma por parlantes y voz)

### Requisitos

| Herramienta | Para qué | Verificar |
| :-- | :-- | :-- |
| [uv](https://docs.astral.sh/uv/) | backend Python (instala Python solo) | `uv --version` |
| Node.js 18+ | dashboard Next.js | `node -v` |
| macOS | `afplay` y `say` para sonido y voz | ya incluidos |

En Linux el sonido usa `paplay`/`aplay`/`ffplay` y la voz `spd-say`. En Windows usa el
reproductor de PowerShell y se queda sin voz. Todo lo demás funciona igual.

No se necesitan API keys: todas las fuentes y el mapa (OpenStreetMap / CARTO / OpenTopoMap) son
gratuitos y abiertos.

Son dos procesos. Abre **dos terminales**.

### 1. Backend — monitoreo + API

```bash
cd backend
uv sync            # instala dependencias (la primera vez)
uv run sismo serve # API en http://127.0.0.1:8000
```

Al arrancar: genera los WAV de alarma, descarga el histórico de los últimos 30 días y empieza a
sondear cada 30 segundos. Documentación interactiva de la API en <http://127.0.0.1:8000/docs>.

### 2. Dashboard — mapa y alertas

```bash
cd web
npm install        # la primera vez
npm run dev        # http://localhost:3000
```

Abre <http://localhost:3000>. El dashboard habla con el backend por `/api/*` (Next.js hace el
proxy), así que no hay que configurar CORS ni puertos.

> Si el backend corre en otro puerto o máquina: `SISMO_API=http://otra-ip:8000 npm run dev`.

### Producción local (opcional)

```bash
cd web && npm run build && npm start
```

---

## Qué ves en el dashboard

- **Mapa** con los sismos (tamaño = magnitud, color = magnitud, opacidad = antigüedad) y los
  círculos de cada radio vigilado. Tres mapas base gratuitos: oscuro, calles y relieve.
- **Tarjetas de conteo** por nivel; se pueden usar como filtro.
- **Alertas**: histórico filtrable por zona y por ventana de tiempo (24 h a 10 años), con
  distancia, intensidad estimada, profundidad y latencia de detección.
- **Configuración**: zonas, coordenadas, radios, umbrales, fuentes activas, sonido y voz. Se
  aplica al monitor en caliente, sin reiniciar.
- **Franja de alerta en vivo** por SSE cuando entra un sismo nuevo, con pitido en el navegador.

---

## Uso desde la terminal

Todo desde `backend/`:

```bash
uv run sismo serve                 # API + monitoreo (lo que usa el dashboard)
uv run sismo watch                 # monitoreo en la terminal, sin dashboard
uv run sismo watch --once          # un solo ciclo y salir

uv run sismo events --hours 72     # sismos recientes en la base local
uv run sismo alerts --days 30      # histórico de alertas
uv run sismo alerts --zone cali    # solo una zona
uv run sismo backfill --days 365   # traer histórico del catálogo USGS

uv run sismo zones                 # zonas vigiladas
uv run sismo add-zone bogota "Bogotá" 4.7110 -74.0721 --radio-km 300
uv run sismo sfx critica           # probar la alarma
uv run sismo sfx alerta --regenerar
uv run sismo info                  # rutas y voces disponibles
```

---

## Cómo decide que algo es una alerta

Para cada zona se calcula la distancia al epicentro (haversine), la distancia hipocentral
(incluye profundidad) y la **intensidad Mercalli estimada** con la ecuación de
Allen, Wald & Worden (2012), que se comporta bien con sismos profundos como los del nido del
Chocó. Después se aplica la tabla de umbrales:

| Nivel | Cuándo (por defecto, zona Cali) | Sonido |
| :-- | :-- | :-- |
| `info` | M2.5+ dentro de 600 km | blip corto |
| `aviso` | M3.5+ a 150 km · M4+ a 300 km · M5+ a 600 km | campanada doble |
| `alerta` | M4.5+ a 150 km · M5+ a 300 km · M6+ a 600 km | triple pitido, 3 rondas |
| `critica` | M6+ a 150 km · M6.5+ a 300 km | sirena, 3 barridos |

Además, la intensidad estimada puede subir el nivel: MMI ≥ 5.5 fuerza `alerta` y MMI ≥ 7 fuerza
`critica`, aunque la magnitud no llegue al umbral. Todos estos valores son operativos, no
umbrales oficiales de peligro, y se editan desde la pestaña Configuración.

El evento del 10 de agosto se clasifica así: **crítica** para Cali (M7.4 a 158 km, intensidad
estimada V) y **crítica** para la zona del Chocó (intensidad VI en el epicentro).

---

## Sonido: se genera en este computador

No se descarga ningún audio. Los WAV se sintetizan con la librería estándar de Python
(`wave` + `math`): tonos con armónicos, envolvente para evitar chasquidos y barrido de frecuencia
para la sirena. Quedan en `data/sfx/` y se reproducen con `afplay`. La voz usa `say` con una voz
en español del sistema (por defecto *Mónica*); `uv run sismo info` lista las disponibles.

Los mismos archivos se sirven en `/api/sfx/<nivel>.wav` para que el dashboard pueda sonar por el
navegador cuando el backend no tiene salida de audio (Docker) o cuando lo tienes abierto en otra
máquina.

Para rehacerlos después de tocar la síntesis: `uv run sismo sfx alerta --regenerar`.

---

## Fuentes de datos

| Fuente | Cobertura | Rol |
| :-- | :-- | :-- |
| USGS (feed GeoJSON de la última hora + catálogo ComCat) | mundial | principal y para el histórico |
| EMSC / seismicportal.eu | mundial | confirmación, suele publicar rápido |
| GEOFON / GFZ Potsdam | mundial | respaldo |

El mismo sismo reportado por varias fuentes se agrupa en un solo registro (±45 s y ~1.5° de
distancia), así que no suena dos veces. Un sismo cuya magnitud sea corregida al alza solo vuelve
a sonar si el nivel escala. Y un evento con más de una hora de antigüedad se guarda en el
histórico sin sonar: es historia que acabamos de conocer, no una emergencia en curso.

El SGC (Servicio Geológico Colombiano) es la fuente oficial del país, pero su servicio FDSN
público expone formas de onda y estaciones, no un endpoint de eventos ya procesados. Por eso el
sistema usa USGS/EMSC/GEOFON, que sí cubren Colombia, y conviene contrastar con
<https://www.sgc.gov.co/sismos> para la información oficial.

---

## Estructura

```
backend/
  sismo_monitor/
    config.py    zonas, radios y umbrales (persistidos en data/config.json)
    sources.py   adaptadores USGS / EMSC / GEOFON, todos al mismo formato
    geo.py       haversine, distancia hipocentral, tiempos P/S, MMI estimada
    rules.py     decide nivel de alerta y redacta el anuncio hablado
    sfx.py       sintetiza los WAV y los reproduce
    db.py        SQLite: eventos y alertas
    monitor.py   bucle de sondeo, deduplicación y notificación
    api.py       FastAPI + stream SSE
    cli.py       comandos de terminal
  Dockerfile
web/
  app/           dashboard Next.js (App Router)
  components/    mapa Leaflet, lista de alertas, configuración
  Dockerfile
docker-compose.yml
data/            se crea sola: config.json, sismos.db, sfx/*.wav
```

`data/` guarda todo el estado. Borrarla reinicia el sistema (se vuelve a crear con las zonas por
defecto y hay que correr `uv run sismo backfill` para recuperar el histórico).

---

## Dejarlo corriendo siempre

Con Docker ya queda cubierto: `restart: unless-stopped` hace que los contenedores vuelvan a
levantarse solos, y si activas "Start at login" en Docker Desktop u OrbStack, el monitoreo
arranca con el Mac.

Si prefieres la versión nativa (con alarma por parlantes y voz), crea
`~/Library/LaunchAgents/com.sismo.monitor.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict>
  <key>Label</key><string>com.sismo.monitor</string>
  <key>ProgramArguments</key>
  <array>
    <string>/Users/TU_USUARIO/.local/bin/uv</string>
    <string>run</string><string>sismo</string><string>serve</string>
  </array>
  <key>WorkingDirectory</key>
  <string>/Users/TU_USUARIO/Documents/GitHub/Sismo--monitor/backend</string>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
</dict></plist>
```

```bash
launchctl load ~/Library/LaunchAgents/com.sismo.monitor.plist
```

---

## Problemas comunes

| Síntoma | Causa y arreglo |
| :-- | :-- |
| El dashboard no muestra nada | El backend no está arriba. `curl localhost:8000/api/health` o `docker compose ps` |
| `docker compose` no conecta | El daemon no está corriendo: abre OrbStack o Docker Desktop |
| No suena nada (Docker) | El sonido sale por el navegador: revisa el interruptor "🔔 pitido web" y haz clic en la página |
| No suena nada (nativo) | Prueba `uv run sismo sfx alerta`. Revisa volumen y que `sound_enabled` esté activo |
| El pitido del navegador no suena | Chrome bloquea audio hasta que interactúes con la página; haz clic en cualquier parte |
| El mapa aparece gris | Sin internet no cargan los tiles. Los datos sí siguen guardándose |
| Puerto 8000 ocupado | `uv run sismo serve --port 8010` y arranca el web con `SISMO_API=http://127.0.0.1:8010 npm run dev` |
