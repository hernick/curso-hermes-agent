# Resumen detallado · Curso Hermes Agent (de cero a producción)

## Resumen general

Se resolvió y verificó en Ubuntu el repositorio **Curso Hermes Agent (`curso-hermes-agent`)** en todos los módulos ejecutables localmente sin instalar `hermes` ni `docker` (`uv`, `python3`, `jq`, `node` y **Antigravity `agy`**), manteniendo documentado el mapa completo de los 11 módulos (`00` a `10`).

- [x] **Módulo 04 (`04-automatizacion`):** inspeccionado y probado `scripts/espacio_disco.sh` (watchdog sin LLM).
- [x] **Módulo 06 (`06-programador/demo-app`):** corregidos los 2 bugs (`total_pedido` y `productos_bajo_minimo`) + validación de rango de descuento y 3 tests nuevos (**6/6 PASS**).
- [x] **Módulo 07 (`07-mcp/servidor_tienda.py`):** registrado como servidor MCP `tienda` en Antigravity (`agy mcp add`) y validado de extremo a extremo contra SQLite (`tienda.db`).
- [x] **Módulo 09 (`09-equipo-de-agentes/app-web`):** implementado el ticket **TIENDA-12** completo (bug de búsqueda + feature visual de stock bajo) con tests (**7/7 PASS**).
- [x] **Módulo 10 (`10-sdd-con-puertas`):** documentado el arnés SDD (`hermes-sdd`), el Artículo 13 (ejecutor / notario / orquestador) y la práctica sin coste (`practicar.sh` con `replay`).

---

## Detallado

### 1. Mapa de los 11 módulos y estado en este entorno Ubuntu

| # | Módulo | Tipo | Estado en este entorno |
|---|---|---|---|
| `00` | `00-instalacion` | Instalación CLI Hermes (~2,2 GB) | Documentado (`hermes` no instalado; `uv`, `jq`, `node`, `python3` sí disponibles) |
| `01` | `01-primeros-pasos` | TUI, slash commands, `-z` | Requiere `hermes` + API key |
| `02` | `02-ofimatica` | CSV→Excel, acta `.docx`, ordenar carpeta | Incluye entradas y `salida-ejemplo/` para comparar |
| `03` | `03-memoria-y-skills` | Memoria + skill `email-seguimiento` | Incluye skill y `salida-ejemplo/` |
| `04` | `04-automatizacion` | Cron con/sin LLM, blueprints | **Probado localmente** (`espacio_disco.sh`) |
| `05` | `05-mensajeria` | Gateway Telegram | Requiere `hermes` + token bot Telegram |
| `06` | `06-programador` | `AGENTS.md`, bugs + tests (`demo-app`) | **Resuelto y verificado: 6/6 PASS** |
| `07` | `07-mcp` | Servidor MCP propio (`servidor_tienda.py`) | **Conectado a Antigravity (`agy`) y verificado en vivo** |
| `08` | `08-entornos` | Docker, worktrees, CI review | Requiere `docker` (no instalado) |
| `09` | `09-equipo-de-agentes` | Kanban + 4 perfiles + `app-web` (`TIENDA-12`) | **`app-web` resuelto y verificado: 7/7 PASS** |
| `10` | `10-sdd-con-puertas` | Arnés SDD (`hermes-sdd`) + puertas humanas | Documentado (requiere `hermes` + `hermes-sdd`) |

### 2. Módulo 06 · `demo-app` (`06-programador`) — **6/6 PASS**

#### Bugs encontrados y corregidos en `src/inventario/core.py`
1. **`total_pedido(lineas, descuento=0.0)`**:
   - *Antes:* `base * (1 + IVA) - descuento` (restaba el porcentaje como si fueran euros; `120.9` en lugar de `108.9`).
   - *Después:* valida `0.0 <= descuento <= 1.0` (lanza `ValueError` fuera de rango) y calcula `round(base * (1 - descuento) * (1 + IVA), 2)`.
2. **`productos_bajo_minimo(productos)`** *(bug oculto sin test previo)*:
   - *Antes:* `p.stock <= p.stock_minimo` (contradecía el docstring «por debajo (estrictamente)»).
   - *Después:* `p.stock < p.stock_minimo`.

#### Suite de pruebas (`uv run pytest -v`)

| Test | Estado | Qué verifica |
|---|---|---|
| `test_total_sin_descuento` | **PASS** | `2 x 50 € + 21% IVA = 121.0` |
| `test_total_con_descuento_del_10_por_ciento` | **PASS** | `100 € - 10% = 90 € + 21% IVA = 108.9` |
| `test_reponer_rechaza_cantidades_no_positivas` | **PASS** | `reponer(..., 0)` lanza `ValueError` |
| `test_total_rechaza_descuento_fuera_de_rango` | **PASS** | Rechaza `descuento=-0.1` y `descuento=1.5` |
| `test_productos_bajo_minimo_es_estricto` | **PASS** | `stock == stock_minimo` no entra; solo `stock < stock_minimo` |
| `test_reponer_suma_stock` | **PASS** | Suma unidades correctamente (`3 + 4 = 7`) |

### 3. Módulo 07 · Servidor MCP `tienda` integrado en Antigravity (`agy`)

- **Registro en Antigravity:**
  ```bash
  agy mcp add tienda uv run /home/herni/master/cci/curso-hermes-agent/07-mcp/servidor_tienda.py
  ```
- **Prueba real ejecutada con `agy -p`:**
  - Petición: *«Usando exclusivamente las herramientas del servidor MCP tienda: dime qué productos hay que reponer y registra un pedido de 2 teclados TEC-01. Luego confirma el stock restante.»*
  - Herramientas llamadas por `agy`:
    1. `stock_bajo()` → detectó `RAT-01` (stock `3`, mínimo `5`) y `AUR-BT` (stock `1`, mínimo `3`).
    2. `registrar_pedido(sku="TEC-01", unidades=2)` → registró el pedido y descontó stock.
    3. `listar_productos()` → confirmó `TEC-01` con **`10` unidades restantes**.
- **Verificación directa en SQLite (`07-mcp/tienda.db`):**
  - Tabla `pedidos`: `[(1, 'TEC-01', 2, '2026-12-30')]`
  - Tabla `productos`: `('TEC-01', 10)`

### 4. Módulo 09 · Ticket `TIENDA-12` en `app-web` — **7/7 PASS**

#### Cambios realizados
- **`src/tienda/datos.py`:** `buscar(texto)` usa `casefold()` para búsqueda insensible a mayúsculas/minúsculas.
- **`src/tienda/app.py`:**
  - Añadido estilo `.stock-bajo` (fondo rojo suave `#fde8e8`, texto `#9b1c1c`).
  - Añadido `<p id="resumen-stock-bajo"></p>` sobre la tabla con el texto `"N productos con stock bajo"`.
  - `cargar(q)` consulta `/api/productos` y `/api/stock-bajo` en paralelo y aplica `class="stock-bajo"` a las filas con stock `< 5`.
- **`tests/test_tienda.py`:** añadidos tests para `/api/productos?q=teclado`, `/api/stock-bajo` y el marcado HTML de stock bajo.

#### Suite de pruebas (`uv run pytest -v`) — **7/7 PASS**
`test_listar_devuelve_todo_el_catalogo`, `test_buscar_no_distingue_mayusculas`, `test_stock_bajo`, `test_api_productos`, `test_pagina_principal`, `test_api_buscar_sin_distinguir_mayusculas`, `test_api_stock_bajo`.

### 5. Comandos para repetir en Ubuntu

```bash
cd /home/herni/master/cci/curso-hermes-agent

# Módulo 06
(cd 06-programador/demo-app && uv run pytest -v)

# Módulo 07 (MCP tienda en Antigravity)
agy mcp add tienda uv run "$PWD/07-mcp/servidor_tienda.py"
agy mcp list

# Módulo 09
(cd 09-equipo-de-agentes/app-web && uv run pytest -v)

# Sincronizar ambos remotos
git push origin main && git push gitlab main
```
