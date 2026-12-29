# Lo que la fábrica deja en Microsoft Fabric

[English version](fabric-deployment.md)

Todo lo que sigue lo creó `desplegar.py` desde código, sin clics en el portal. Las capturas son del workspace real del
ensayo de Altamar, tomadas el 29 dic 2026 después del despliegue completo.

La regla detrás del diseño: el trabajo pesado se hace en el taller local (Spark en Docker, dbt sobre SQL Server,
Polars) y Fabric recibe código que ya pasó todas las pruebas. Fabric es el destino, no el laboratorio.

## 1. Workspace

![Workspace](../images/fabric/01_workspace.png)

Un workspace por cliente y ambiente: `ws-altamar-dev`. Tiene 6 items y nada más:

| Item | Tipo | Qué hace |
|---|---|---|
| `lh_altamar` | Lakehouse | Archivos de aterrizaje y tablas Delta de bronze |
| `lh_altamar` | SQL analytics endpoint | T-SQL de solo lectura sobre bronze; Fabric lo crea junto con el Lakehouse |
| `sjd_01_bronze` | Spark Job Definition | Carga landing a bronze |
| `wh_altamar` | Warehouse | Silver, gold y auditoría, construidos con dbt |
| `sm_altamar` | Modelo semántico | Modelo Direct Lake sobre las tablas gold |
| `rpt_altamar` | Reporte | El reporte de Power BI para el cliente |

Sin notebooks: cada transformación es un archivo versionado (`.py` o `.sql`) que primero corrió en local.

## 2. Linaje

![Linaje](../images/fabric/02_lineage.png)

Fabric dibuja las dependencias solo. Se ven dos caminos:

- **Lakehouse → endpoint SQL y job de Spark.** El job escribe en el Lakehouse; dbt lee bronze por el endpoint.
- **Warehouse → modelo semántico → reporte.** El modelo lee solo tablas gold y el reporte lee solo el modelo.

## 3. Lakehouse: tablas bronze

![Tablas bronze](../images/fabric/03_lakehouse_bronze_tables.png)

9 tablas Delta, una por tabla de origen, con las mismas columnas de la fuente más 2 columnas de auditoría
(`source_file`, `ingested_at`). Bronze guarda el dato como llegó: los duplicados y las tasas malas se quedan aquí para
poder rastrearlos después.

El job convierte las columnas `timestamp_ntz` a `timestamp` antes de escribir. Sin eso, el endpoint SQL oculta esas
columnas y dbt falla con «invalid column».

## 4. Lakehouse: archivos de aterrizaje

![Archivos landing](../images/fabric/04_lakehouse_landing_files.png)

`Files/landing` guarda los archivos crudos en 3 carpetas, una por fuente: `erp` (Parquet exportado de SQL Server),
`inventario` (CSV de los almacenes) y `tipo_cambio` (las tasas USD a CAD, en JSON). El despliegue los sube por la API de
OneLake, así que Fabric procesa los mismos archivos que usó el taller local.

## 5. Monitor: las corridas

![Monitor](../images/fabric/05_monitor_runs.png)

El Monitor muestra cada corrida con su estado y su hora. Aquí: 2 corridas de `sjd_01_bronze` (la segunda después de
corregir `timestamp_ntz`, 112 segundos) y el refresco de `sm_altamar`. El script de despliegue espera a que cada corrida
termine y se detiene si una falla.

## 6. Warehouse: los esquemas de dbt

![Esquemas del Warehouse](../images/fabric/06_warehouse_schemas.png)

dbt crea 4 esquemas, uno por capa:

| Esquema | Se materializa como | Contenido |
|---|---|---|
| `staging` | vistas | Una vista limpia por fuente: nombres, tipos, sin duplicados |
| `intermediate` | vistas | Reglas del negocio: líneas validadas, tasa diaria, calendario |
| `marts` | tablas | El modelo estrella para Power BI: 4 dimensiones y 3 hechos |
| `audit` | tabla | Resultados de calidad de datos que el cliente puede leer |

`dbo`, `INFORMATION_SCHEMA`, `queryinsights` y `sys` vienen con todo Warehouse de Fabric.

El Warehouse distingue mayúsculas (collation `Latin1_General_100_BIN2_UTF8`). La base local de SQL Server usa la misma,
así que un error de mayúsculas falla en el taller y nunca en Fabric.

## 7. Warehouse: una tabla gold

![fct_ventas](../images/fabric/07_warehouse_fct_ventas.png)

`marts.fct_ventas`: 29.120 líneas de venta, 13 columnas, montos en la moneda original y en CAD. Las 60 pruebas de dbt
corrieron aquí con el mismo resultado que en local: 60 de 60.

## 8. Modelo semántico

![Modelo semántico](../images/fabric/08_semantic_model.png)

`sm_altamar` está escrito en TMDL por `generar_tmdl.py` y se publica con fabric-cicd. Modo Direct Lake: el reporte lee
los archivos Delta del Warehouse sin importar una copia. 7 tablas, 8 relaciones y 11 medidas DAX. Después del refresco
se consultaron 9 medidas clave por la API de Power BI y las 9 dieron igual que en local.

## 9. Reporte

![Reporte](../images/fabric/09_report.png)

`rpt_altamar` también es código: `generar_reporte.py` escribe la definición del reporte (3 páginas, 23 visuales, el
tema de OneCore Data) y el despliegue lo conecta al modelo y lo publica. El mismo paso exporta un PDF para revisar los
números.

## Cómo se despliega

Un solo script despliega todo en orden (workspace, Lakehouse, archivos, job de Spark, dbt, modelo semántico y
reporte) por la API REST de Fabric, OneLake y fabric-cicd. Cada paso se puede correr solo y repetir: si el item ya
existe, lo reutiliza. El código fuente es privado.
