<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# Busca la manera de tener una api o tener eventos de la manera más oportuna posible a mi celular iPhone, pero SIN usar apps, ni nada, quiero saber si hay alguna manera de consumir eventos del sistema de Google ShakeAlert, estoy en Colombia Cali

Sí existen formas de consultar eventos sísmicos por API, pero **no puedes consumir directamente ShakeAlert en un iPhone ubicado en Cali**, y tampoco existe una manera de recibir sus alertas nativas sin una app, un servicio intermediario o una integración oficial del operador.

## Por qué ShakeAlert no te sirve en Cali

ShakeAlert es el sistema de alerta temprana de Estados Unidos y está diseñado para California, Oregón y Washington. El USGS no lo opera como una API pública abierta para cualquier usuario: el acceso a sus mensajes de alerta requiere ser un socio técnico autorizado o un operador con licencia.[^1_1][^1_2]

Además, incluso los socios autorizados aparecen con disponibilidad limitada a esos tres estados. En la lista oficial figuran Android Earthquake Alerts, MyShake y otros operadores, pero sus implementaciones de ShakeAlert están limitadas a California, Oregón y Washington.[^1_2]

Por tanto:

- Un evento sísmico en Colombia no generaría una alerta de ShakeAlert.
- No puedes conectar tu iPhone colombiano al sistema estadounidense para recibir esos avisos.
- No hay un endpoint público tipo `shakealert.usgs.gov/events` que puedas consultar libremente.
- Aunque consiguieras una licencia, la red sísmica y los modelos de ShakeAlert no están diseñados para Cali.


## Lo que sí puedes hacer sin instalar apps

En el iPhone revisa:

**Configuración → Notificaciones → parte inferior → Alertas gubernamentales**

Apple indica que esas alertas dependen de que el país y el operador móvil sean compatibles. También aclara que sus alertas sísmicas específicas están documentadas para California, Oregón y Washington, no para Colombia.[^1_3]

En Colombia, esta opción únicamente funcionaría para sismos si las autoridades y los operadores móviles colombianos publican una alerta mediante **Cell Broadcast** o un mecanismo equivalente. Activar el interruptor no crea por sí mismo un sistema de alerta sísmica.

Con las condiciones estrictas que planteas —sin aplicaciones, sin instalar un sitio web, sin servicio externo y sin hardware— esta es la única vía técnicamente posible en el iPhone. Si los operadores colombianos no emiten ese tipo de alerta, el teléfono no tiene de dónde recibirla.

## APIs que sí puedes consumir

### API del USGS

El USGS tiene una API pública de eventos sísmicos y feeds GeoJSON actualizados aproximadamente cada minuto.[^1_4][^1_5]

Por ejemplo:

```text
https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_hour.geojson
```

También existe la API de consulta:

```text
https://earthquake.usgs.gov/fdsnws/event/1/query
```

Pero esto **no es alerta temprana**. Son eventos detectados y publicados después de que el terremoto ya comenzó. La latencia puede ser de segundos a minutos, y no garantiza que recibas el aviso antes de que las ondas lleguen a Cali.

### Datos del Servicio Geológico Colombiano

El SGC publica catálogo sísmico, últimos sismos, boletines y servicios de descarga de datos sísmicos. Su portal oficial presenta consultas de catálogo y “últimos sismos”, pero no encontré un servicio público del SGC equivalente a ShakeAlert que entregue una alerta temprana personalizada directamente a iOS.[^1_6][^1_7]

Estos datos sirven para:

- Consultar sismos ocurridos en Colombia.
- Crear un sistema de monitoreo propio.
- Filtrar eventos cercanos a Cali.
- Generar avisos posteriores al inicio del evento.

No deben presentarse como una alerta de segundos de anticipación.

## Qué tendría que existir para avisarte al iPhone

Una arquitectura práctica sería:

```text
API sísmica → servidor propio → SMS, correo o notificación web → iPhone
```

Pero cada alternativa rompe alguna de tus restricciones:


| Método | ¿Requiere app? | ¿Puede llegar al iPhone? | ¿Es alerta temprana? |
| :-- | --: | --: | --: |
| Alertas gubernamentales del operador | No | Sí, si Colombia las habilita | Potencialmente |
| SMS enviado por un servidor | No | Sí | Depende de la fuente |
| Correo electrónico | No | Sí | Normalmente no |
| Notificación web | Generalmente requiere añadir el sitio a la pantalla de inicio | Sí | Depende del servicio |
| Aplicación iOS | Sí | Sí | Depende de la fuente |
| API directa desde Safari | No | No de forma fiable en segundo plano | No |
| ShakeAlert | No disponible para Cali | No | No aplica a Colombia |

Un iPhone no puede permanecer consultando una API arbitraria en segundo plano y producir una alarma crítica por sí solo. Para eso se necesita una app, una notificación web instalada, un SMS, una alerta del operador o un dispositivo externo.

## La alternativa real para Cali

La opción más cercana al sistema de Google en Colombia es **Android Earthquake Alerts**, pero corresponde a Android y no a ShakeAlert. Google documenta esta función dentro de los servicios de seguridad y emergencia de Android; se configura buscando “Alertas de sismos” en los ajustes del dispositivo.[^1_8]

En un iPhone en Colombia, la conclusión práctica es:

1. Activa las **Alertas gubernamentales** del iPhone.
2. Pregunta a tu operador —Claro, Movistar, Tigo o WOM— si soporta alertas Cell Broadcast en Colombia.
3. Consulta al SGC si dispone de un canal oficial de alerta temprana para Cali.
4. Si necesitas monitoreo por API, usa los feeds del SGC o USGS, pero asume que serán avisos de detección, no de prevención.
5. Para recibir alertas sísmicas automáticas de Google sin instalar una app de terceros, necesitarías un dispositivo Android compatible; no es una función disponible en el iPhone colombiano.

**Respuesta corta:** para Cali no puedes consumir ShakeAlert directamente ni recibir sus eventos nativos en un iPhone sin intermediarios. Sin apps, la única opción sería una alerta oficial transmitida por el operador móvil; actualmente no hay evidencia de un servicio público colombiano equivalente a ShakeAlert que puedas conectar directamente a tu iPhone.
<span style="display:none">[^1_10][^1_11][^1_12][^1_13][^1_14][^1_15][^1_16][^1_17][^1_18][^1_19][^1_20][^1_21][^1_22][^1_23][^1_24][^1_25][^1_26][^1_27][^1_28][^1_29][^1_30][^1_31][^1_32][^1_33][^1_34][^1_35][^1_36][^1_37][^1_38][^1_39][^1_40][^1_41][^1_42][^1_43][^1_44][^1_45][^1_46][^1_47][^1_48][^1_49][^1_50][^1_51][^1_52][^1_53][^1_54][^1_55][^1_56][^1_57][^1_58][^1_59][^1_60][^1_61][^1_62][^1_63][^1_64][^1_65][^1_66][^1_67][^1_68][^1_69][^1_70][^1_71][^1_72][^1_73][^1_74][^1_9]</span>

<div align="center">⁂</div>

[^1_1]: https://earthquake.usgs.gov/data/shakealert/

[^1_2]: https://www.shakealert.org/system-information/license-to-operate-lto-technical-partners/

[^1_3]: https://support.apple.com/es-co/102516

[^1_4]: https://earthquake.usgs.gov/fdsnws/event/1/

[^1_5]: https://earthquake.usgs.gov/earthquakes/feed/

[^1_6]: https://www2.sgc.gov.co/Paginas/aplicaciones-sismos.aspx

[^1_7]: http://sismo.sgc.gov.co:8080/fdsnws/dataselect/1/builder

[^1_8]: https://support.google.com/android/answer/12464968?hl=es-419

[^1_9]: https://www.usgs.gov/news/entire-us-west-coast-now-has-access-shakealert-earthquake-early-warning

[^1_10]: https://en.wikipedia.org/wiki/ShakeAlert

[^1_11]: https://en.wikipedia.org/wiki/Earthquake_early_warning_system

[^1_12]: https://www.congress.gov/crs_external_products/R/PDF/R47121/R47121.13.pdf

[^1_13]: https://earthquake.usgs.gov/data/comcat/contributor/ew/

[^1_14]: https://www.congress.gov/crs-product/R47121

[^1_15]: https://www.gao.gov/assets/gao-21-129.pdf

[^1_16]: https://www.usgs.gov/programs/earthquake-hazards/science/earthquake-early-warning-overview

[^1_17]: https://pubs.usgs.gov/of/2021/1026/ofr20211026.pdf

[^1_18]: https://pubs.usgs.gov/of/2014/1097/pdf/ofr2014-1097.pdf

[^1_19]: https://content.govdelivery.com/accounts/USDOI/bulletins/2d790dd

[^1_20]: https://www.shakealert.org/

[^1_21]: https://rallen.berkeley.edu/pub/2024Lux/Lux-ShakeAlertPerformance-BSSA-2024.pdf

[^1_22]: https://www.shakealert.org/wp-content/uploads/2023/08/ShakeAlert_PLA_Template_September_2022_For_Distribution-1.docx

[^1_23]: https://www2.sgc.gov.co/Noticias/Paginas/En-el-SGC-cumplimos-30-anos-monitoreando-sin-pausa-la-actividad-sismica-del-pais.aspx

[^1_24]: http://portal.gestiondelriesgo.gov.co/Documents/Conocimiento/satreps.html

[^1_25]: https://www2.sgc.gov.co/sgc/mapas/Geoservicio/Paginas/geoservicios.aspx

[^1_26]: https://www.infobae.com/colombia/2025/05/17/en-vivo-sismos-en-colombia-del-sabado-17-de-mayo-de-2025-con-fuerte-temblor-se-despertaron-en-santander/

[^1_27]: https://www.sgc.gov.co/

[^1_28]: https://www.sgc.gov.co/?lang=en-US

[^1_29]: http://sismo.sgc.gov.co:8080/

[^1_30]: https://www.sgc.gov.co/sismos

[^1_31]: https://amenazasismica.sgc.gov.co/portal/sites/

[^1_32]: https://x.com/sgcol

[^1_33]: https://sismo.sgc.gov.co/

[^1_34]: https://sismosentido.sgc.gov.co/

[^1_35]: https://datos.sgc.gov.co/

[^1_36]: https://support.apple.com/en-us/102516

[^1_37]: https://support.apple.com/es-co/118609

[^1_38]: https://support.apple.com/es-co/guide/iphone/iph7c3d96bab/ios

[^1_39]: https://www.eltiempo.com/opinion/columnistas/alerta-sismica-3569505

[^1_40]: https://www.elpais.com.co/tecnologia/como-prepararse-para-un-sismo-apps-y-recomendaciones-para-mantener-la-calma-en-una-situacion-extrema.html

[^1_41]: https://www.swissinfo.ch/spa/alerta-de-terremoto-de-google-avisa-a-los-colombianos-antes-del-temblor/48351672

[^1_42]: https://andyinventor.com/iphone/activar-alertas-sismos-iphone-colombia/

[^1_43]: https://www.prensa.com/politica/proponen-crear-panama-alerta-un-sistema-para-avisar-a-tiempo-ante-sismos-y-emergencias/

[^1_44]: https://communities.apple.com/es/thread/254701657

[^1_45]: https://discussions.apple.com/thread/256098292

[^1_46]: https://discussions.apple.com/thread/252293765

[^1_47]: https://discussions.apple.com/thread/254997693

[^1_48]: https://sci.org.co/wp-content/uploads/file/XXXVCongreso/sistemas_alerta_temprana%20.pdf

[^1_49]: https://www.reddit.com/r/iphone/comments/1m8p9kw/no_government_alert_setting_why/

[^1_50]: https://research.google/blog/android-earthquake-alerts-a-global-system-for-early-warning/

[^1_51]: https://pubs.usgs.gov/publication/cir1561/full

[^1_52]: https://9to5google.com/2024/09/03/android-earthquake-alerts-us/

[^1_53]: https://www.elcolombiano.com/tecnologia/alerta-sismo-android-como-activar-HL39766364

[^1_54]: https://www.caloes.ca.gov/wp-content/uploads/Earthquake-Tsunami-Volcano/Documents/USGS_EEW_Advisory_Board_20221103_v2_ADA.pdf

[^1_55]: https://www.infobae.com/tecno/2026/08/10/por-que-no-se-pueden-activar-alertas-de-sismos-de-google-en-un-iphone-en-colombia-y-que-alternativas-existen/

[^1_56]: https://www.shakealert.org/technical-partner-resources/shakealert-licensing-center/

[^1_57]: https://www.shakealert.org/wp-content/uploads/2026/03/ShakeAlert_PLA_Template_March_2026_For_Distribution-1.docx

[^1_58]: https://crisisresilience.google/android-early-earthquake-warnings

[^1_59]: https://piepc.org/wp-content/uploads/2024/04/1_Start-Up-Guide-for-Prospective-Technical-Partners_August-2022.pdf

[^1_60]: https://www.shakealert.org/technical-partner-resources/

[^1_61]: https://piepc.org/wp-content/uploads/2024/04/List-of-Licensed-Vendors-Link.pdf

[^1_62]: https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php

[^1_63]: https://earthquake.usgs.gov/data/comcat/

[^1_64]: https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_hour.geojson

[^1_65]: https://earthquake.usgs.gov/earthquakes/search/

[^1_66]: https://www.usgs.gov/sciencebase-instructions-and-documentation/api-and-web-services

[^1_67]: https://earthquake.usgs.gov/ws/

[^1_68]: https://github.com/doojin/usgs-earthquake-api

[^1_69]: https://github.com/LordBramster/USGS-GeoJSON-API-Discord

[^1_70]: https://github.com/dev-magdy/OpenAPI-specs/blob/main/usgs-earthquake.yaml

[^1_71]: https://apis.io/apis/u-s-geological-survey/u-s-geological-survey-reference-data-api/

[^1_72]: https://ifrcgo.org/monty-stac-extension/model/sources/USGS/

[^1_73]: https://freeapihub.com/apis/usgs-earthquake-api

[^1_74]: https://apis.io/json-structure/us-geological-survey/usgs-earthquake-feature-structure/


---

# Revisa todas las fuentes más oportunas que se puedan usar en Colombia, o a nivel internacional que midan la zona de Colombia. Quiero que me des las apis y com consumirlas

Para Colombia, la mejor combinación es **SGC como fuente principal**, **USGS y EMSC como fuentes internacionales de respaldo**, y **datos de estaciones del SGC** si quieres construir tu propio detector. Ninguna de estas APIs equivale a ShakeAlert: entregan eventos detectados después o durante el inicio del sismo, no una garantía de aviso previo.

## Fuentes recomendadas

| Prioridad | Fuente | Cobertura | Tipo de acceso | Utilidad |
| :-- | :-- | :-- | :-- | :-- |
| 1 | SGC / RSNC | Colombia | FDSN, formas de onda y catálogo web | Fuente oficial nacional |
| 2 | USGS ComCat | Mundial | API REST, GeoJSON, feeds | Muy estable y sencilla |
| 3 | EMSC Seismic Portal | Mundial | FDSN, JSON, CSV, QuakeML | Respaldo internacional rápido |
| 4 | GEOFON/GFZ | Mundial | FDSN, eventos y formas de onda | Respaldo científico |
| 5 | SGC en tiempo real | Estaciones colombianas | MiniSEED/FDSN | Para detección propia, no para principiantes |

El SGC mantiene la Red Sismológica Nacional de Colombia y ofrece servicios FDSN para descargar formas de onda y metadatos de estaciones.[^2_1][^2_2][^2_3]

## 1. SGC: fuente principal

### Formas de onda

El servicio oficial de datos del SGC utiliza la red `CM` y permite descargar registros en formato MiniSEED:

[Servicio FDSN del SGC](https://sismo.sgc.gov.co:8443/fdsnws/)

Ejemplo de consulta de una estación:

```text
https://sismo.sgc.gov.co:8443/fdsnws/dataselect/1/query?starttime=2026-08-12T18:00:00&endtime=2026-08-12T18:10:00&network=CM&sta=BRJC&cha=*&loc=*&format=miniseed&nodata=404
```

Ese ejemplo descarga diez minutos de datos de la estación `BRJC`. Debes cambiar:

- `starttime`: hora inicial en UTC.
- `endtime`: hora final en UTC.
- `network=CM`: Red Sismológica Nacional de Colombia.
- `sta`: código de la estación.
- `cha=*`: todos los canales.
- `format=miniseed`: formato sísmico estándar.

El propio SGC documenta este tipo de consulta directa y también ofrece el servicio de estaciones para conocer los códigos disponibles.[^2_2][^2_4]

Para obtener las estaciones:

```text
https://sismo.sgc.gov.co:8443/fdsnws/station/1/query?network=CM&level=channel&format=text
```

Para obtener únicamente estaciones cercanas a Cali, puedes usar una consulta geográfica:

```text
https://sismo.sgc.gov.co:8443/fdsnws/station/1/query?network=CM&latitude=3.4516&longitude=-76.5320&maxradius=5&level=station&format=text
```

La unidad de `maxradius` en FDSN normalmente es grados, no kilómetros. Cinco grados cubren aproximadamente 550 km alrededor de Cali.

### Importante sobre el SGC

El SGC tiene un **catálogo oficial de sismos**, pero no encontré publicado un endpoint REST/JSON de eventos recientes equivalente al de USGS. El portal público del catálogo permite consultar eventos localizados desde 1993 hasta la actualidad, mientras que el servicio FDSN documentado claramente está orientado a formas de onda y estaciones.[^2_5][^2_2]

Por eso, para recibir eventos ya procesados del SGC tienes tres opciones:

1. Consultar periódicamente el [visor de sismos del SGC](https://www.sgc.gov.co/sismos).
2. Usar los boletines y canales oficiales del SGC.
3. Procesar directamente las formas de onda MiniSEED de la RSNC.

La tercera opción puede ser más rápida, pero exige implementar detección de ondas $P$, asociación de estaciones y estimación de magnitud. No es simplemente leer un JSON.

## 2. USGS: API sencilla y global

La API del USGS permite filtrar por coordenadas, radio, magnitud y tiempo. El USGS recomienda usar sus feeds GeoJSON para aplicaciones automáticas y ofrece además el servicio FDSN de consulta de eventos.[^2_6][^2_7]

### Consulta alrededor de Cali

Cali está aproximadamente en:

```text
latitud: 3.4516
longitud: -76.5320
```

Consulta de sismos dentro de 500 km, magnitud 2.5 o superior, ocurridos en las últimas 24 horas:

[Consulta USGS para Cali](https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&latitude=3.4516&longitude=-76.5320&maxradiuskm=500&minmagnitude=2.5&orderby=time-asc&limit=200)

La URL equivalente, para usarla en código, es:

```text
https://earthquake.usgs.gov/fdsnws/event/1/query
```

Parámetros:

```text
format=geojson
latitude=3.4516
longitude=-76.5320
maxradiuskm=500
minmagnitude=2.5
orderby=time-asc
limit=200
```

Para limitar por tiempo:

```text
https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&latitude=3.4516&longitude=-76.5320&maxradiuskm=500&starttime=2026-08-12T00:00:00&endtime=2026-08-12T23:59:59&orderby=time-asc
```


### Feed rápido

El feed mundial de la última hora es:

[USGS GeoJSON de la última hora](https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_hour.geojson)

El feed se actualiza aproximadamente cada minuto, pero no permite filtrar directamente por radio desde la URL. Debes descargarlo y filtrar las coordenadas localmente.[^2_8]

### Ejemplo en Python

```python
import requests
from datetime import datetime, timezone

URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"

params = {
    "format": "geojson",
    "latitude": 3.4516,
    "longitude": -76.5320,
    "maxradiuskm": 500,
    "minmagnitude": 2.5,
    "orderby": "time-asc",
    "limit": 200,
}

respuesta = requests.get(URL, params=params, timeout=20)
respuesta.raise_for_status()

datos = respuesta.json()

for evento in datos["features"]:
    propiedades = evento["properties"]
    coordenadas = evento["geometry"]["coordinates"]

    print({
        "id": evento["id"],
        "hora": propiedades.get("time"),
        "magnitud": propiedades.get("mag"),
        "lugar": propiedades.get("place"),
        "longitud": coordenadas[^2_0],
        "latitud": coordenadas[^2_1],
        "profundidad_km": coordenadas[^2_2],
        "detalle": propiedades.get("detail"),
    })
```

Para consultar automáticamente:

```python
import time

eventos_vistos = set()

while True:
    try:
        respuesta = requests.get(URL, params=params, timeout=20)
        respuesta.raise_for_status()

        for evento in respuesta.json()["features"]:
            if evento["id"] not in eventos_vistos:
                eventos_vistos.add(evento["id"])
                print("NUEVO EVENTO:", evento["properties"]["place"])

    except Exception as error:
        print("Error:", error)

    time.sleep(30)
```

En producción conviene guardar `eventos_vistos` en una base de datos, porque el proceso puede reiniciarse y recibir nuevamente los mismos sismos.

## 3. EMSC: respaldo internacional

El Centro Sismológico Euro-Mediterráneo ofrece un servicio FDSN para consultar su catálogo mundial. A diferencia de una página web, permite obtener los resultados en JSON, CSV o QuakeML.[^2_9]

### Consulta para Colombia

[Consulta EMSC alrededor de Cali](https://www.seismicportal.eu/fdsnws/event/1/query?format=json&lat=3.4516&lon=-76.5320&maxradius=5&minmag=2.5&orderby=time-asc&limit=200)

Endpoint base:

```text
https://www.seismicportal.eu/fdsnws/event/1/query
```

Parámetros principales:

```text
format=json
lat=3.4516
lon=-76.5320
maxradius=5
minmag=2.5
orderby=time-asc
limit=200
```

Ejemplo en Python:

```python
import requests

URL = "https://www.seismicportal.eu/fdsnws/event/1/query"

params = {
    "format": "json",
    "lat": 3.4516,
    "lon": -76.5320,
    "maxradius": 5,
    "minmag": 2.5,
    "orderby": "time-asc",
    "limit": 200,
}

respuesta = requests.get(URL, params=params, timeout=20)
respuesta.raise_for_status()

print(respuesta.json())
```

El EMSC documenta que sus resultados pueden incluir información de origen, magnitud y localización, y que el servicio acepta filtros geográficos, temporales y de magnitud.[^2_9]

## 4. GEOFON/GFZ

GEOFON, del Centro Alemán de Investigación de Geociencias, ofrece servicios FDSN para eventos, estaciones y formas de onda.[^2_10][^2_11]

Endpoint de eventos:

```text
https://geofon.gfz.de/fdsnws/event/1/query
```

Ejemplo:

[Consulta GEOFON para Colombia](https://geofon.gfz.de/fdsnws/event/1/query?format=json&latitude=3.4516&longitude=-76.5320&maxradius=5&minmagnitude=2.5&orderby=time-asc)

Consulta equivalente:

```text
https://geofon.gfz.de/fdsnws/event/1/query?format=json&latitude=3.4516&longitude=-76.5320&maxradius=5&minmagnitude=2.5&orderby=time-asc
```

GEOFON es útil como segunda o tercera opinión, pero normalmente no conviene usarlo solo para una alerta. Lo recomendable es comparar dos fuentes y confirmar que el evento tenga:

- Identificador.
- Hora de origen.
- Magnitud.
- Profundidad.
- Distancia a Cali.
- Estado de revisión o calidad.


## 5. Arquitectura recomendada

Para una solución propia, usaría este orden:

```text
SGC / RSNC
   ├── formas de onda nacionales
   └── catálogo oficial colombiano

USGS
   └── API GeoJSON mundial

EMSC
   └── confirmación internacional

GEOFON
   └── respaldo adicional

Servidor propio
   ├── consulta cada 30–60 segundos
   ├── elimina duplicados
   ├── calcula distancia a Cali
   └── envía SMS, correo o alerta web
```

Una implementación básica podría consultar USGS y EMSC cada 30 segundos y aceptar solamente eventos que cumplan:

```text
distancia a Cali <= 500 km
magnitud >= 3.5
profundidad <= 200 km
evento no notificado anteriormente
```

Para un sismo fuerte que pueda sentirse en Cali, puedes usar:

```text
magnitud >= 4.0 dentro de 300 km
magnitud >= 5.0 dentro de 500 km
magnitud >= 6.0 dentro de 1.000 km
```

Estos valores son filtros operativos, no umbrales oficiales de peligro.

## Cómo hacer que llegue al iPhone

Las APIs anteriores no “empujan” por sí mismas una alarma al iPhone. Necesitas un proceso intermedio ejecutándose en:

- Un VPS.
- Cloudflare Workers.
- GitHub Actions programado.
- Un Raspberry Pi.
- Un computador encendido.
- Un servidor doméstico.

Después puedes enviar:

- **Correo electrónico:** no requiere instalar una app adicional, pero puede tardar.
- **SMS:** requiere un proveedor como Twilio, Vonage o un operador con API.
- **Webhook:** útil para integrarlo con otro sistema.
- **Notificación web:** requiere aceptar notificaciones y, en iPhone, normalmente añadir el sitio a la pantalla de inicio.
- **Aplicación iOS:** la opción más fiable para notificaciones rápidas, pero contradice tu requisito de no usar apps.

Mi recomendación concreta sería:

1. **USGS** para comenzar porque tiene la API más simple y documentada.
2. **EMSC** para confirmar eventos.
3. **SGC** como fuente nacional oficial y para obtener formas de onda.
4. Un servidor que consulte cada 30 segundos.
5. SMS o correo si quieres mantener el iPhone sin instalar una aplicación.

La limitación fundamental es que estos servicios informan de un sismo cuando ya ha sido detectado. Para conseguir segundos de anticipación real en Cali habría que procesar en tiempo real las estaciones del SGC y construir un sistema de alerta temprana propio; eso no está disponible como una API pública equivalente a ShakeAlert.
<span style="display:none">[^2_12][^2_13][^2_14][^2_15][^2_16][^2_17][^2_18][^2_19][^2_20][^2_21][^2_22][^2_23][^2_24][^2_25][^2_26][^2_27][^2_28][^2_29][^2_30][^2_31][^2_32][^2_33][^2_34][^2_35][^2_36][^2_37]</span>

<div align="center">⁂</div>

[^2_1]: https://sismo.sgc.gov.co:8443/fdsnws/

[^2_2]: http://sismo.sgc.gov.co:8080/fdsnws/dataselect/1/builder

[^2_3]: https://www.fdsn.org/networks/detail/CM/

[^2_4]: https://sismo.sgc.gov.co:8443/fdsnws/station/1/query

[^2_5]: https://www.sgc.gov.co/catalogo

[^2_6]: https://earthquake.usgs.gov/fdsnws/event/1/

[^2_7]: https://earthquake.usgs.gov/earthquakes/feed/

[^2_8]: https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php

[^2_9]: https://www.seismicportal.eu/fdsn-wsevent.html

[^2_10]: https://geofon.gfz.de/waveform/webservices/fdsnws.php

[^2_11]: https://www.fdsn.org/datacenters/detail/GEOFON/

[^2_12]: https://www.usgs.gov/news/entire-us-west-coast-now-has-access-shakealert-earthquake-early-warning

[^2_13]: https://earthquake.usgs.gov/data/shakealert/

[^2_14]: https://www2.sgc.gov.co/Direcciones-Tecnicas/Geoamenazas/amenaza-sismica/Paginas/default.aspx

[^2_15]: http://sismo.sgc.gov.co:8080/fdsnws/station/1/

[^2_16]: https://sgc.gov.co/sismos?fbclid=IwY2xjawTmzQlwZG9mBWV4dG4DYWVtAjEwAGJyaWQRMWFBSW1ZdUNNRWxMZkF6ZmNzcnRjBmFwcF9pZBAyMjIwMzkxNzg4MjAwODkyAAEen1ur1IDtq0oOP3KVqjwpzX5NWIo_J_G4IrHAqL8deqNFF3VqYQ8SpycbrHo_aem_TtfjczdP-AltpTTf-0NhCw

[^2_17]: https://ds.iris.edu/ds/nodes/dmc/manuals/iris-ws/

[^2_18]: https://www.geonet.org.nz/data/access/FDSN

[^2_19]: https://search.r-project.org/CRAN/refmans/IRISSeismic/html/getEvent.html

[^2_20]: https://erde.geophysik.uni-muenchen.de/fdsnws/event/

[^2_21]: https://www.fdsn.org/ws/

[^2_22]: https://www.fdsn.org/webservices/

[^2_23]: http://www.seis.sc.edu/SOD/ingredients/fdsnEvent.html

[^2_24]: http://service.iris.edu/fdsnws/event/docs/1/builder/

[^2_25]: https://docs.gempa.de/seiscomp/4.9.3/_sources/apps/fdsnws.rst.txt

[^2_26]: https://service.scedc.caltech.edu/

[^2_27]: https://geofon.gfz.de/

[^2_28]: https://www.sgc.gov.co/sismos/

[^2_29]: https://catalogosismico.sgc.gov.co/visor/index.html

[^2_30]: https://sish.sgc.gov.co/visor/sesionServlet?metodo=irAIntensidadesSismo\&idSismo=21

[^2_31]: https://www2.sgc.gov.co/Paginas/aplicaciones-sismos.aspx

[^2_32]: https://www.sgc.gov.co/?lang=en-US

[^2_33]: https://www.sgc.gov.co/

[^2_34]: https://sismo.sgc.gov.co/

[^2_35]: https://www.sgc.gov.co/sismos

[^2_36]: https://x.com/sgcol

[^2_37]: https://sismosentido.sgc.gov.co/


---

# Cada cuando se actualiza y con cuanto delay y cada cuanto se puede consumir: [https://earthquake.usgs.gov/](https://earthquake.usgs.gov/)

La página principal de [earthquake.usgs.gov](https://earthquake.usgs.gov/) no es la API en sí; carga principalmente eventos significativos de los últimos 30 días. Para automatización debes usar los **feeds GeoJSON** o la **API FDSN** del catálogo.[^3_1][^3_2]

## Frecuencia de actualización

Los feeds GeoJSON oficiales del USGS indican:

- **Actualización nominal:** cada 1 minuto.
- **Coberturas disponibles:** última hora, último día, últimos 7 días y últimos 30 días.
- **Magnitudes:** significativos, M4.5+, M2.5+, M1.0+ y todos los eventos.
- **Formato recomendado:** GeoJSON para aplicaciones automáticas.[^3_3]

Por ejemplo:

- [Todos los sismos de la última hora](https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_hour.geojson)
- [M2.5+ de la última hora](https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/2.5_hour.geojson)
- [M4.5+ del último día](https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.geojson)

El archivo GeoJSON incluye:

```json
{
  "metadata": {
    "generated": 177...
  },
  "features": [
    {
      "id": "us...",
      "properties": {
        "time": 177...,
        "updated": 177...,
        "mag": 4.2,
        "place": "...",
        "status": "automatic"
      }
    }
  ]
}
```

Los campos importantes son:

- `properties.time`: hora estimada de origen del sismo.
- `properties.updated`: última actualización del registro.
- `metadata.generated`: momento en que se generó el feed.
- `properties.status`: `automatic` o `reviewed`.
- `id`: identificador del evento para evitar duplicados.


## Cuánto delay tiene

El USGS no publica una latencia fija garantizada del tipo “siempre 20 segundos”. La secuencia real es:

```text
Sismo
→ estaciones detectan ondas
→ USGS recibe y procesa datos
→ crea evento automático
→ feed se actualiza
→ tu sistema consulta el feed
```

El retraso total depende de:

- Distancia del sismo a las estaciones.
- Calidad y cantidad de estaciones.
- Magnitud.
- Tiempo de procesamiento automático.
- Correcciones posteriores del USGS.
- Momento de tu siguiente consulta.

Por eso, para un evento automático, el retraso práctico puede ser de **decenas de segundos a varios minutos**. Los eventos pequeños o lejanos pueden tardar más. El feed está diseñado para informar de terremotos **después de que ocurren**, no como sistema de alerta temprana. El propio USGS describe sus servicios como información “justo después” del terremoto y no como ShakeAlert para Colombia.[^3_4]

Además, el primer resultado puede cambiar:

```text
M 4.1 automático
→ M 4.3 automático
→ M 4.4 revisado
```

Por eso no debes avisar únicamente porque apareció un evento nuevo; también debes revisar si `updated` cambió.

## Cada cuánto consumirlo

Para tu caso —Cali y alrededores— recomiendo:


| Frecuencia de consulta | Uso |
| :-- | :-- |
| Cada 60 segundos | Suficiente y alineado con la actualización nominal del feed |
| Cada 30 segundos | Mejor equilibrio para reducir el retraso adicional |
| Cada 10–15 segundos | Poco beneficio, porque el feed normalmente cambia cada minuto |
| Cada 1–5 segundos | No recomendable; genera consultas innecesarias y no hace que USGS procese antes el evento |

La configuración que usaría es:

```text
Consulta: cada 30 segundos
Feed: all_hour.geojson o all_day.geojson
Filtro local: radio de 500 km desde Cali
Deduplicación: por event.id
Revisión: volver a consultar el evento hasta que se estabilice
```

El USGS recomienda utilizar sus feeds GeoJSON en vez de hacer consultas complejas continuamente contra la API FDSN, porque tienen mejor rendimiento y disponibilidad para ese uso.[^3_2]

## API filtrada para Cali

Si quieres que el USGS filtre directamente por distancia, utiliza la API FDSN:

[Consulta USGS de 500 km alrededor de Cali](https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&latitude=3.4516&longitude=-76.5320&maxradiuskm=500&minmagnitude=2.5&orderby=time-asc&limit=200)

Parámetros:

```text
format=geojson
latitude=3.4516
longitude=-76.5320
maxradiuskm=500
minmagnitude=2.5
orderby=time-asc
limit=200
```

Esta API permite consultas geográficas, temporales y por magnitud.[^3_2]

Para obtener solamente eventos recientes, agrega una ventana de tiempo:

```text
starttime=2026-08-12T00:00:00Z
endtime=2026-08-12T23:59:59Z
```

La URL completa sería:

[Consulta USGS de hoy alrededor de Cali](https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&latitude=3.4516&longitude=-76.5320&maxradiuskm=500&minmagnitude=2.5&starttime=2026-08-12T00:00:00Z&endtime=2026-08-12T23:59:59Z&orderby=time-asc&limit=200)

## Código recomendado

Este ejemplo consulta cada 30 segundos y evita notificar dos veces el mismo evento:

```python
import time
import requests
from datetime import datetime, timezone

URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_hour.geojson"

CALI_LAT = 3.4516
CALI_LON = -76.5320
RADIO_KM = 500
MAGNITUD_MINIMA = 2.5

eventos_vistos = {}

def distancia_aproximada(lat, lon):
    # Para un filtro rápido; en producción usa haversine.
    lat_km = (lat - CALI_LAT) * 111
    lon_km = (lon - CALI_LON) * 111
    return (lat_km ** 2 + lon_km ** 2) ** 0.5

def consultar():
    respuesta = requests.get(URL, timeout=20)
    respuesta.raise_for_status()

    datos = respuesta.json()

    print("Feed generado:",
          datetime.fromtimestamp(
              datos["metadata"]["generated"] / 1000,
              tz=timezone.utc
          ))

    for evento in datos["features"]:
        propiedades = evento["properties"]
        coordenadas = evento["geometry"]["coordinates"]

        lon = coordenadas[^3_0]
        lat = coordenadas[^3_1]
        profundidad = coordenadas[^3_2]
        magnitud = propiedades.get("mag")

        if magnitud is None or magnitud < MAGNITUD_MINIMA:
            continue

        distancia = distancia_aproximada(lat, lon)

        if distancia > RADIO_KM:
            continue

        evento_id = evento["id"]
        updated = propiedades.get("updated")

        # Notificar solo eventos nuevos o modificados
        if eventos_vistos.get(evento_id) == updated:
            continue

        eventos_vistos[evento_id] = updated

        print({
            "id": evento_id,
            "magnitud": magnitud,
            "lugar": propiedades.get("place"),
            "latitud": lat,
            "longitud": lon,
            "profundidad_km": profundidad,
            "distancia_aprox_km": round(distancia, 1),
            "estado": propiedades.get("status"),
            "hora_sismo": propiedades.get("time"),
            "actualizado": updated,
        })

while True:
    try:
        consultar()
    except Exception as error:
        print("Error:", error)

    time.sleep(30)
```

Para mayor exactitud, sustituye `distancia_aproximada()` por la fórmula de Haversine. El filtro anterior es solo una aproximación porque un grado de longitud no mide exactamente lo mismo en todas las latitudes.

## Feed o API FDSN

Para monitorear continuamente, elegiría el **feed GeoJSON**, no la consulta FDSN:

```text
Feed GeoJSON:
más sencillo para polling, menor carga y recomendado por USGS.

API FDSN:
mejor para búsquedas históricas y filtros específicos.
```

La API FDSN acepta formatos GeoJSON, CSV, QuakeML, XML y texto, además de filtros por radio, magnitud, profundidad y tiempo.[^3_2]

### Configuración final recomendada

```text
Endpoint:
https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_hour.geojson

Intervalo:
30 segundos

Zona:
500 km alrededor de Cali

Magnitud:
M2.5+ para monitoreo
M4.0+ para posible notificación

Identificación:
properties.id o feature.id

Confirmación:
comparar properties.updated

Tiempo esperado:
normalmente decenas de segundos a minutos después del origen

Naturaleza:
detección sísmica, no alerta temprana
```

Para que esto genere una alerta en tu iPhone, el script debe ejecutarse en un servidor y enviarte un SMS, correo o notificación web. Consultar la URL directamente desde Safari no permite que el iPhone la revise de forma fiable en segundo plano.
<span style="display:none">[^3_5][^3_6]</span>

<div align="center">⁂</div>

[^3_1]: https://earthquake.usgs.gov/

[^3_2]: https://earthquake.usgs.gov/fdsnws/event/1/

[^3_3]: https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson.php

[^3_4]: https://earthquake.usgs.gov/earthquakes/feed/

[^3_5]: https://www.usgs.gov/news/entire-us-west-coast-now-has-access-shakealert-earthquake-early-warning

[^3_6]: https://earthquake.usgs.gov/data/shakealert/

