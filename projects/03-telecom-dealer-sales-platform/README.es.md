<p align="center"><img src="images/architecture.png" alt="Arquitectura" width="100%"></p>

# 03 · Plataforma de ventas, activaciones y comisiones para un dealer de telecomunicaciones a nivel nacional

**Proyecto real con un cliente, entregado como freelance en 2025. Nombre del cliente confidencial.**
[Read in English](README.md)

El dealer autorizado más grande de la principal operadora de telecomunicaciones de República Dominicana recibía cada semana archivos
crudos de **9 sistemas**, incluido el ERP de la operadora, en un sitio de SharePoint. Algunas tablas pesaban **entre 10 y
20 GB por semana**. Las personas los descargaban a mano, guardaban respaldos, borraban los viejos y vigilaban cada
corrida, hasta que el sitio se quedó sin espacio y el proceso dejó de ser manejable.

Este proyecto automatizó todo el proceso en **Microsoft Fabric**, desde que un archivo llega a SharePoint hasta el
reporte de Power BI con el que el departamento de ventas gestiona decenas de miles de puntos de venta.

## Resultados

- Proceso semanal **100 % automatizado**: llegada, respaldo, retención, limpieza, carga, actualización del modelo y
  notificaciones.
- **Costo cerca de un 85 % menor** que el proceso anterior.
- Corre en una capacidad **F2**.
- Una sola versión de la verdad en una base de datos **Azure SQL** que comparten los reportes y otras aplicaciones.
- Alertas de bajo inventario, puntos de venta sin ventas o no saludables, y listas de los 100 mejores y peores, para
  actuar la misma semana en que llegan los datos.

Lista completa en [docs/results.md](docs/results.md).

## Tecnologías

Microsoft Fabric (Lakehouse, SQL database con el motor de Azure SQL, Warehouse, pipelines de Data Factory, modelos
semánticos) · SharePoint · Power Automate · Python · T-SQL · Power BI

## Cómo funciona

| Paso | Qué pasa | Dónde |
|---|---|---|
| 1 | Nueve sistemas dejan archivos CSV y TXT en SharePoint, una carpeta por origen | [docs/data-sources.md](docs/data-sources.md) |
| 2 | Power Automate los detecta, guarda un respaldo con fecha y borra los respaldos de más de 30 días | [power-automate/](power-automate/README.md) |
| 3 | Python quita columnas que no se usan, duplicados y filas vacías, procesa los archivos de eventos de activación y sube a OneLake | [python/](python/) |
| 4 | El Lakehouse mantiene la misma estructura de carpetas que SharePoint | [docs/architecture.md](docs/architecture.md) |
| 5 | `pl_IngestFilesToStaging` copia cada carpeta a staging, guiado por `etl.SourceConfig` | [fabric/pipelines/](fabric/pipelines/README.md) |
| 6 | Procedimientos en T-SQL cargan `stg → tmp → pre` con `MERGE`, bitácora y reglas de negocio encriptadas | [sql/](sql/README.md) |
| 7 | `pl_IngestDataToPresentation` los corre en orden, avisa por correo de fallos y del resumen, borra los archivos procesados y carga el Warehouse | [fabric/pipelines/](fabric/pipelines/README.md) |
| 8 | Esquema estrella con 22 dimensiones y 4 tablas de hechos, dos modelos semánticos | [fabric/semantic-model/](fabric/semantic-model/README.md) |
| 9 | Reporte de Power BI: puntos de venta, mapa, equipos, promotores, comisiones y alertas | [docs/report-and-alerts.md](docs/report-and-alerts.md) |

![Patrón de carga](images/pipeline-pattern.png)

## El reporte

![Resumen](images/screenshots/report-overview.jpg)

![Mapa](images/screenshots/report-map-status.jpg)

## Confidencialidad

Cliente real y confidencial. El nombre y el logo se reemplazan por **CONFIDENCIAL**. Del modelo de datos solo se muestran
los nombres de las tablas y sus relaciones; los campos, las llaves y las reglas de cálculo no se publican porque contienen
reglas de negocio que no se pueden divulgar. El código de esta carpeta es una versión de referencia del marco usado en
producción, escrita con tablas de ejemplo. Detalle en [docs/confidentiality.md](docs/confidentiality.md).

La documentación técnica completa está en inglés, en [docs/](docs/).
