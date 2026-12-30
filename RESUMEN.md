# Resumen · Curso Hermes Agent (de cero a producción)

## General

Se resolvieron y verificaron en Ubuntu los módulos ejecutables localmente del **Curso Hermes Agent (`curso-hermes-agent`)** —incluyendo la integración del servidor MCP del módulo 7 con **Antigravity (`agy`)**— sin necesidad de instalar Hermes (~2,2 GB) ni Docker.

- [x] **Módulo 04 (`04-automatizacion`):** verificado `scripts/espacio_disco.sh` (watchdog sin LLM, coste cero).
- [x] **Módulo 06 (`06-programador/demo-app`):** corregidos ambos bugs en `src/inventario/core.py` (descuento sobre base imponible + validación `[0, 1]` y comparación estricta `<` en `productos_bajo_minimo`) y añadidos 3 tests nuevos → **6/6 PASS** (`uv run pytest -v`).
- [x] **Módulo 07 (`07-mcp`):** registrado `servidor_tienda.py` (MCP 2.x + SQLite + PEP 723 `uv run`) en **Antigravity (`agy mcp add tienda ...`)** y probado en vivo con `agy -p` (`stock_bajo`, `registrar_pedido` de `2 x TEC-01`, `listar_productos`) verificando persistencia real en `tienda.db`.
- [x] **Módulo 09 (`09-equipo-de-agentes/app-web`):** resuelto el ticket **TIENDA-12** (búsqueda insensible a mayúsculas con `casefold()`, resaltado rojo `.stock-bajo` y contador `"N productos con stock bajo"`) → **7/7 PASS** (`uv run pytest -v`).
- [x] **Módulos dependientes de Hermes/Docker (`00–03`, `05`, `08`, `10`):** documentados en detalle con sus requisitos, arquitectura y comandos exactos para ejecutar cuando se instale `hermes` / `docker`.

## Servicios, tests y remotos

| Pieza | Valor |
|---|---|
| Tests `06-programador/demo-app` | **6/6 PASS** (`uv run pytest -v`) |
| Tests `09-equipo-de-agentes/app-web` | **7/7 PASS** (`uv run pytest -v`) |
| MCP `tienda` en Antigravity (`agy`) | `uv run /home/herni/master/cci/curso-hermes-agent/07-mcp/servidor_tienda.py` (`enabled`) |
| Remotos sincronizados | `origin` (GitHub `hernick/curso-hermes-agent`) · `gitlab` (`gitlab.codecrypto.academy/figueroa.hernan/curso-hermes-agent`) · `upstream` (`noelserdna`) |

Detalle completo: [RESUMEN-DETALLADO.md](./RESUMEN-DETALLADO.md) · [arquitectura.html](./arquitectura.html).
