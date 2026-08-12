# sismo-monitor (backend)

Motor de monitoreo sismico multi-fuente con alertas sonoras generadas localmente.

```bash
uv sync
uv run sismo serve        # API + monitoreo en vivo  -> http://127.0.0.1:8000
uv run sismo watch        # solo terminal
uv run sismo sfx critica  # probar sonido
uv run sismo alerts       # historico de alertas
```

Ver el README de la raiz del repositorio para la documentacion completa.
