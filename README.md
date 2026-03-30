# IDL1 – Análisis de ventas

Proyecto de **análisis exploratorio** sobre datos de ventas con **Jupyter** y un **dashboard interactivo** con **Streamlit** y **Plotly**.

## Contenido del repositorio

| Archivo / carpeta | Descripción |
|-------------------|-------------|
| `analisis_ventas.ipynb` | Notebook: carga de datos, tipado, tablas, gráficos (Página 1: barras y matrices; Página 2: líneas y circulares) e interpretación. |
| `dashboard_streamlit.py` | Aplicación web con filtros, KPIs y las mismas vistas en formato interactivo. |
| `ventas1.csv` | Dataset de ejemplo (CSV con cabecera). |
| `requirements.txt` | Dependencias de Python. |
| `informe.md` | (Si está en el repo) Informe técnico detallado del análisis y del despliegue en Streamlit. |

## Requisitos

- Python 3.10 o superior recomendado.
- Un archivo de datos en la **misma carpeta** desde la que ejecutes el notebook o Streamlit. El código busca, en este orden:

  1. `Sales_Data AVdatos.csv`
  2. `Sales_Data AVdatos.xlsx`
  3. `ventas1.csv`

## Columnas esperadas

Tras normalizar nombres (minúsculas, sin acentos, espacios → `_`), deben existir:

`fecha`, `categoria`, `ventas`, `clientes`, `region`

La columna `clientes` se usa como **proxy de cantidad**; no hay ID de cliente ni producto individual en el dataset de referencia.

## Instalación

```bash
python -m venv tutorial-env
```

**Windows (PowerShell):**

```powershell
.\tutorial-env\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Linux / macOS:**

```bash
source tutorial-env/bin/activate
pip install -r requirements.txt
```

## Uso

### Notebook

Abrir `analisis_ventas.ipynb` en Jupyter, VS Code o Cursor y ejecutar las celdas en orden. El kernel debe usar el entorno donde instalaste las dependencias.

### Dashboard Streamlit

Desde la carpeta del proyecto:

```bash
streamlit run dashboard_streamlit.py
```

Se abre el navegador (por defecto `http://localhost:8501`). En la barra lateral se indica qué archivo de datos se cargó.

## Dependencias principales

- `pandas`, `openpyxl` — datos tabulares y Excel opcional  
- `matplotlib`, `seaborn` — gráficos en el notebook  
- `plotly`, `streamlit` — dashboard web  

## Notas

- No subas al control de versiones entornos virtuales pesados (`tutorial-env/`, etc.); añade esas rutas a `.gitignore` si aplica.
- Si cambias el CSV o Excel, los KPIs y gráficos se recalculan al volver a ejecutar el notebook o al recargar la app (Streamlit usa caché de datos hasta que cambia el código o se limpia la caché).

## Licencia y autoría

Ajusta esta sección según las normas de tu institución o curso (Y02AN1-DDA, etc.).
