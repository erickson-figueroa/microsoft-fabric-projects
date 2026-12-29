# DE Factory: una fábrica de ingeniería de datos agéntica sobre Microsoft Fabric

**[Ver la animación](https://erickson-figueroa.github.io/de-factory/?lang=es)** · [Read in English](README.md)

Así llevo hoy los proyectos de ingeniería de datos. Un proyecto de cliente recorre 9 departamentos, cada uno a cargo
de un agente de IA con un trabajo claro. **Claude Code** es el jefe de planta: planifica, delega en los agentes de
cada departamento e integra el trabajo. **Codex** es un auditor independiente que revisa lo que construyó otro
agente. Yo soy el director: hablo con el cliente, tomo las decisiones y apruebo 4 puertas. Nada pasa a la siguiente
fase sin mi aprobación.

El trabajo pesado se hace en un **taller local** (Spark, SQL Server, dbt y Airflow en Docker) 100 % compatible con
Microsoft Fabric. Fabric es el destino final: los datos llegan listos, probados y conciliados, y la capacidad del
cliente no se gasta en prueba y error.

![Arquitectura de la DE Factory](images/architecture_es.png)

## Los 9 departamentos

| # | Departamento | Agente | Qué entrega | Puerta |
|---|---|---|---|---|
| 1 | Descubrimiento | `de-discovery` | Requisitos medibles, cada uno con la prueba que lo comprueba | Alcance |
| 2 | Arquitectura | `de-architect` | ADR, diagrama y costo de la capacidad | Arquitectura |
| 3 | Ingesta | `de-ingestion` | Landing con Polars y la capa bronze con Spark Job Definitions | |
| 4 | Transformación | `de-transform` | Modelos dbt en T-SQL: staging, intermediate y marts | |
| 5 | Calidad | `de-quality` | Pruebas dbt, conciliación con la fuente y el verificador de T-SQL para Fabric | |
| 6 | Semántica y BI | `de-bi` | Modelo semántico Direct Lake, medidas DAX y el reporte de Power BI como código | |
| 7 | Despliegue CI/CD | `de-release` | Despliegue a Fabric por API, validado contra los números locales | Producción |
| 8 | Operación y FinOps | `de-ops` | Alertas de presupuesto, capacidad en pausa sin uso, runbook | |
| 9 | Entrega | `de-docs` | Informe del director, guía paso a paso, documentación | Entrega |

Cada agente es un subagente de Claude Code con sus propias skills: dbt en Fabric, el patrón medallion, Power BI por
MCP, modernización de T-SQL y las puertas.

## El ensayo: un proyecto completo de la fuente a Power BI

Para comprobar que la fábrica funciona de punta a punta, corrí un proyecto completo para un cliente ficticio,
**Altamar Distribución**, una distribuidora de Toronto con almacenes en Toronto, Montreal y Vancouver. Las ventas
viven en un ERP en SQL Server, el inventario en CSV que exporta el almacén y la tasa USD a CAD se copiaba a mano: cada
cierre de mes tomaba 3 días de Excel y nadie confiaba en el margen. Los datos son generados y traen los problemas que
traen los datos reales.

| Paso | Dónde | Resultado |
|---|---|---|
| Perfil de 3 fuentes | Polars, local | Duplicados, contradicciones y tasas faltantes encontrados antes de modelar |
| Bronze | Spark 4.1 en Docker y luego el mismo `.py` como Spark Job Definition de Fabric | 112 s en Fabric |
| Silver, gold y auditoría | dbt con T-SQL en SQL Server y luego en el Warehouse de Fabric | 60 de 60 pruebas en los dos |
| Modelo semántico | TMDL generado como código, Direct Lake | 7 tablas, 8 relaciones, 11 medidas DAX |
| Validación | Consultas DAX por la API de Power BI | 9 de 9 indicadores iguales a los locales |
| Reporte | Reporte de Power BI generado como código, publicado con fabric-cicd | 3 páginas, 23 visuales |
| Revisión independiente | Codex, 3 rondas sobre dbt y el job de Spark | Aprobado |

El primer despliegue encontró 3 diferencias entre SQL Server y Fabric Warehouse: el endpoint SQL del Lakehouse oculta
las columnas `timestamp_ntz`, Fabric distingue mayúsculas y no resuelve un CTE dentro de `OUTER APPLY`. Las 3 quedaron
corregidas y el taller local ahora las detecta solo, antes de que algo llegue a Fabric.

| Ventas y margen | Metas por vendedor | Inventario |
|---|---|---|
| ![Ventas](images/report_page_1.png) | ![Metas](images/report_page_2.png) | ![Inventario](images/report_page_3.png) |

**[Descargar el reporte ejecutivo (PDF)](docs/altamar_executive_report.pdf)**, exportado de Fabric después del despliegue.

## Cómo se ve en Fabric

El despliegue crea un workspace con 6 items, todos desde código: un Lakehouse con los archivos de aterrizaje y las
tablas bronze, el Spark Job Definition, un Warehouse con los esquemas de dbt, un modelo semántico Direct Lake y el
reporte. [Cada componente explicado con capturas](docs/despliegue-fabric.md).

| Linaje | Esquemas del Warehouse | Modelo semántico |
|---|---|---|
| ![Linaje](images/fabric/02_lineage.png) | ![Esquemas](images/fabric/06_warehouse_schemas.png) | ![Modelo](images/fabric/08_semantic_model.png) |

## Sobre el código fuente

El código fuente de la fábrica (agentes, skills, plantillas, servicios de Docker y el proyecto del ensayo) es privado.
Esta página, la animación, las capturas y el reporte ejecutivo muestran lo que hace y los resultados que da. Si quieres
verla funcionando con tus datos, [escríbeme por LinkedIn](https://www.linkedin.com/in/erickson-figueroa).

## Límites que tengo presentes

- Los agentes se equivocan con seguridad. Por eso hay pruebas automáticas, la revisión de otro agente y 4 puertas
  donde decide una persona.
- El MCP de Power BI está en solo lectura y con versiones fijas. La escritura es solo para desarrollo, nunca contra
  la producción de un cliente.
- El ensayo corre en una capacidad trial de Fabric. El costo de una capacidad de pago se mide desde el primer día con
  alertas de presupuesto.
- El cliente del ensayo es ficticio y los datos son generados. Nunca se publican datos de un cliente.

---

© 2026 Erickson Figueroa, OneCore Data. Todos los derechos reservados. Este proyecto no está cubierto por la licencia
MIT del resto del repositorio.


Erickson Figueroa · [OneCore Data](https://www.youtube.com/@onecoredata) ·
[LinkedIn](https://www.linkedin.com/in/erickson-figueroa)
