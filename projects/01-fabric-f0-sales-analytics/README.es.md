# 01. Análisis de ventas en una capacidad F0 de Microsoft Fabric

[Read in English](README.md)

Una solución completa de análisis de ventas en Microsoft Fabric, sobre la capacidad **F0** de pago por uso: archivos
crudos en Azure, un shortcut de OneLake, transformaciones con Spark SQL, un modelo semántico en Direct Lake, un
reporte de Power BI, Copilot, cargas diarias automáticas y CI/CD con GitHub.

![Arquitectura](images/architecture.png)

## El problema de negocio

Northpeak Outdoor Supply, un distribuidor ficticio de equipo para actividades al aire libre en Estados Unidos, Canadá
y México, envía sus ventas en archivos Parquet mensuales. La gerencia quiere un solo reporte confiable con ventas,
margen, productos, regiones y equipo comercial, y quiere hacer preguntas sobre los números en lenguaje natural.

La empresa es pequeña. Quiere todo lo que ofrece Fabric, pero no puede justificar una capacidad encendida todo el mes.
La pregunta que responde este proyecto: **¿se puede montar una solución profesional de Fabric en F0, pagando solo lo
que corre, y cuánto cuesta de verdad?**

## Qué se construyó

| Capa | Qué hace | Dónde |
|---|---|---|
| Datos demo | Generador con semilla fija, 1.899 filas en 5 tablas, un archivo de ventas por mes | [data-generator](data-generator/) |
| Almacenamiento crudo | Cuenta ADLS Gen2 sin acceso público, solo Entra ID, desplegada con Bicep | [infra](infra/) |
| Ingesta | Shortcut de OneLake: Fabric lee los archivos donde están, sin copiarlos | [paso 4](docs/step-by-step.md#4-create-the-lakehouse-and-the-onelake-shortcut) |
| Silver | Spark SQL, tipos y limpieza, ventas cargadas de forma incremental con `MERGE` | [nb_01_silver](fabric/notebooks/nb_01_silver.ipynb) |
| Gold | Modelo estrella: una tabla de hechos y cuatro dimensiones | [nb_02_gold](fabric/notebooks/nb_02_gold.ipynb) |
| Calidad de datos | Siete controles registrados en cada corrida; si uno falla, el pipeline se detiene | [nb_03_quality](fabric/notebooks/nb_03_quality.ipynb) |
| Modelo semántico | Direct Lake, medidas DAX, inteligencia de tiempo, seguridad por región | [semantic-model](fabric/semantic-model/) |
| Reporte | Páginas de resumen y de equipo comercial en Power BI | [report.md](docs/report.md) |
| IA | Copilot en Power BI y un data agent de Fabric sobre las tablas gold | [report.md](docs/report.md#copilot) |
| Orquestación | Pipeline diario con refresco del modelo y alerta por correo si falla | [pipeline.md](fabric/pipeline/pipeline.md) |
| CI/CD | Integración con GitHub, deployment pipeline de Dev a Prod y validación automática | [cicd.md](docs/cicd.md) |

## Resultados con los datos demo

El generador usa una semilla fija, así que tu implementación debe mostrar exactamente estos números:

| Métrica | Valor |
|---|---|
| Líneas de pedido cargadas | 1.692 (enero de 2025 a noviembre de 2026) |
| Pedidos | 1.003 |
| Ventas netas | 563.987,19 |
| Margen | 45,4 % |
| Región principal | Central |
| Categoría principal | Camping |
| Controles de calidad | 7 de 7 aprobados |
| Carga incremental | Al agregar noviembre, silver pasa de 1.616 a 1.692 filas; correrla otra vez no agrega nada |

## Costo

En F0 no hay cuota fija mensual. Se pagan las unidades de capacidad que consume cada proceso, más el almacenamiento.
El histórico crudo se queda en tu propia cuenta de ADLS Gen2 y en OneLake solo viven las tablas limpias.
Cómo medirlo y los números reales de este proyecto están en [cost-control.md](docs/cost-control.md).

## Decisiones principales

- **F0 en vez de un tamaño reservado:** sin costo fijo para una carga ligera, con límites de gasto por categoría.
- **Datos crudos en ADLS Gen2 con shortcut:** se guardan una sola vez, bajo tu control, y se leen donde están.
- **Un lakehouse y Spark SQL:** un solo motor y menos piezas que asegurar y desplegar.
- **Silver incremental y gold reconstruido completo:** simple y siempre consistente a este tamaño.
- **Direct Lake:** velocidad de modo Import sin copiar los datos al modelo.

El razonamiento completo y los trade-offs están en [decisions.md](docs/decisions.md).

## Constrúyelo tú mismo

1. [Crear y configurar la capacidad F0](docs/f0-capacity-setup.md)
2. [Seguir la guía paso a paso](docs/step-by-step.md)
3. [Revisar la arquitectura](docs/architecture.md)

Requisitos: una suscripción de Azure, una cuenta de Microsoft Entra ID con Fabric habilitado, Azure CLI y Python 3.10
o superior. La documentación detallada está en inglés.

## Video

La construcción completa está en el canal de YouTube de OneCore Data:
[Proyectos de Microsoft Fabric](https://www.youtube.com/playlist?list=PLVFcgPUzk-WI) (español) y
[Microsoft Fabric Projects](https://www.youtube.com/playlist?list=PLN_xEmlF6Bbk) (inglés).

---

Hecho por Erickson Figueroa, [OneCore Data](https://www.youtube.com/@onecoredata). Microsoft Fabric Architecture, AI-Ready.
