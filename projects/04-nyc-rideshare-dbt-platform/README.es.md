# 04. Analítica del mercado de viajes por aplicación con dbt en Microsoft Fabric

[Read in English](README.md)

Todos los viajes de Uber y Lyft en la ciudad de Nueva York, unos 20 millones al mes, cargados con Spark, modelados y
probados con **dbt** en un Fabric Warehouse, y servidos a Power BI en Direct Lake. Spark Job Definitions en Python,
T-SQL en dbt, 33 pruebas de datos, una tabla de hechos incremental, un pipeline mensual y CI/CD con GitHub Actions.

![Arquitectura](images/architecture.png)

## El problema de negocio

Un equipo de analítica de movilidad necesita una respuesta confiable a preguntas que mueven dinero: cómo se reparte
el mercado entre Uber y Lyft, cuánto de cada tarifa va al conductor y cuánto se queda la plataforma, dónde esperan
más los pasajeros y a qué hora sube la demanda.

Los datos son reales y públicos: la Comisión de Taxis y Limusinas de Nueva York (TLC) publica cada mes todos los
viajes de servicios de alto volumen. También son grandes y sucios: unos 20 millones de filas al mes, archivos que
llegan con dos meses de retraso y a veces se vuelven a publicar, viajes sin tarifa, taxímetros que marcaron cero
millas y solicitudes registradas después de la recogida.

La pregunta que responde este proyecto: **¿cómo conviertes un archivo mensual crudo de 20 millones de viajes en
tablas de negocio probadas y documentadas, en las que un equipo puede confiar y que puede cambiar sin miedo?**

## Qué se construyó

| Capa | Qué hace | Dónde |
|---|---|---|
| Ingesta | Spark Job Definition en Python. Descarga solo los meses que todavía no están en el lakehouse | [sjd_01_ingest](fabric/spark-jobs/sjd_01_ingest.py) |
| Bronze | Spark Job Definition en PySpark. Tabla Delta particionada por mes; un mes se reemplaza, nunca se agrega dos veces | [sjd_02_bronze](fabric/spark-jobs/sjd_02_bronze.py) |
| Silver | Modelos dbt de staging e intermediate en T-SQL: nombres, tipos, nueve reglas de calidad y medidas de negocio | [dbt/models](dbt/models/) |
| Gold | Marts de dbt: hechos de viajes incremental, resumen por hora y dimensiones de fecha, zona y empresa | [dbt/models/marts](dbt/models/marts/) |
| Calidad de datos | 33 pruebas en cada build y una tabla de auditoría con cada viaje rechazado y su motivo | [dbt-project.md](docs/dbt-project.md#tests) |
| Modelo semántico | Direct Lake sobre el warehouse, medidas DAX de cuota de mercado, parte del conductor, comisión y espera | [semantic-model](fabric/semantic-model/) |
| Reporte | Páginas de mercado, economía del conductor, servicio y calidad de datos, más Copilot | [report.md](docs/report.md) |
| Orquestación | Pipeline mensual: jobs de Spark, dbt job, actualización del modelo y correo si falla | [pipeline.md](fabric/pipeline/pipeline.md) |
| CI/CD | Cada pull request corre todo el proyecto dbt en DuckDB con 6.000 viajes reales; el código probado se publica para el dbt job de Fabric; deployment pipeline de dev a prod | [cicd.md](docs/cicd.md) |

## Resultados con los datos reales

Agosto y septiembre de 2026, construidos con los mismos modelos y pruebas que corren en Fabric:

| Métrica | Septiembre de 2026 |
|---|---|
| Viajes en el archivo de TLC | 20.987.681 |
| Viajes que pasan las reglas de calidad | 20.967.144 (99,9 %) |
| Cuota de mercado | Uber 73,5 %, Lyft 26,5 % |
| Pagado por los pasajeros (tarifa, impuestos, cargos y propinas) | 750,1 millones de USD |
| Recibido por los conductores | 465,2 millones de USD, 77,6 % de la tarifa base |
| Lo que se quedan las plataformas de la tarifa base (estimado) | 134,0 millones de USD, 22,4 % |
| Comisión por empresa | Uber 21,8 %, Lyft 24,2 % |
| Pasajeros que dejan propina | Uber 17,6 %, Lyft 22,8 % |
| Hora pico | 18:00 |
| Zonas de recogida con más viajes | Aeropuerto LaGuardia, Aeropuerto JFK |
| Espera mediana por el carro | Manhattan 4,3 min, Staten Island 5,5 min |

| Verificación | Resultado |
|---|---|
| dbt build | 44 nodos, 33 pruebas, todas pasan |
| Carga incremental | Al agregar septiembre, agosto se queda en 20.487.846 viajes y se suman 20.967.144; una tercera corrida no cambia nada |
| Tabla de viajes vs tabla por hora | 41.454.990 viajes vs 728.655 filas, mismos totales |

## Decisiones clave

- **Spark para cargar, dbt con T-SQL para transformar:** cada motor hace lo que mejor hace, y la lógica de negocio
  queda en el lenguaje que la mayoría de los equipos de datos ya conoce.
- **Warehouse con `dbt-fabric`:** T-SQL completo y modelos incrementales `delete+insert` fáciles de entender.
- **Cada viaje se guarda con su motivo de rechazo:** los problemas de la fuente se ven, y una prueba detiene la
  corrida si llega un archivo roto.
- **Pruebas de pull request en DuckDB:** los modelos corren en los dos motores, así que cada cambio se prueba sin
  tocar la capacidad.
- **Resumen por hora para el reporte:** 57 veces menos filas, así Direct Lake sigue rápido en una capacidad pequeña.

El razonamiento completo y los trade-offs están en [decisions.md](docs/decisions.md).

## Constrúyelo tú

1. [Sigue la guía paso a paso](docs/step-by-step.md)
2. [Entiende el proyecto dbt](docs/dbt-project.md)
3. [Revisa la arquitectura](docs/architecture.md)

Requisitos: una capacidad de Fabric (con un trial o F2 basta), una cuenta de Microsoft Entra ID con Fabric
habilitado, una cuenta de GitHub y Python 3.10 o superior.

## Fuente de datos

[NYC Taxi & Limousine Commission, Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page),
registros de viajes High Volume For-Hire Vehicle, publicados como datos abiertos por la ciudad de Nueva York. Los
registros listan los viajes por zona y no contienen datos personales de pasajeros ni conductores. Revisa los
términos de uso de la ciudad antes de usar los datos en tus propios productos.

## Video

La construcción completa está en el canal de YouTube de OneCore Data:
[Proyectos de Microsoft Fabric](https://www.youtube.com/playlist?list=PLVFcgPUzk-WI) (español) y
[Microsoft Fabric Projects](https://www.youtube.com/playlist?list=PLN_xEmlF6Bbk) (inglés).

---

Hecho por Erickson Figueroa, [OneCore Data](https://www.youtube.com/@onecoredata). Microsoft Fabric Architecture, AI-Ready.
