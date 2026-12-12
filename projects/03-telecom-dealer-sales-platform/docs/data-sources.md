# Data sources and lineage

## What arrives every week

| SharePoint and Lakehouse folder | Comes from | Format |
|---|---|---|
| ArchivoDeActivacionesSistema | Operator system: activations | CSV |
| DetallesComisionesMatrizSistema | Operator ERP: commission details | CSV |
| RecargaPrepago | Prepaid recharges | CSV |
| FechaSimcardRecibido | SIM cards received by each point of sale | CSV |
| ColmadosConSimcard | Points of sale with SIM card stock | CSV |
| ListadoColmados | Master list of points of sale | CSV |
| VentasEquipos | Equipment sales (dealer system) | CSV |
| CostosEquipos | Equipment costs (dealer system) | CSV |
| Promotores, ReporteDePromotores | Field promoters and their reports | CSV |
| Localidades | Branches and locations | CSV |
| Activation events | Internal field sales system, one event per new SIM activation | TXT (complex layout) |

"Colmado" is the Dominican name for the small neighborhood stores that act as points of sale. Folder names are kept as in
production; folders that carried the client's name are shown as `...CONFIDENCIAL`.

## From source to model

The mapping below is the real lineage between the original source tables in the SQL database and the tables of the
star schema.

| Source table | Model table | Type |
|---|---|---|
| ActivacionesSistema | DimActivaciones | Dimension |
| PuntoVentasSimCard | DimExistenciaSimCard | Dimension |
| DetallesComisiones | FactComisiones | Fact |
| DetallesComisiones | DimCargoAplicado | Dimension |
| DetallesComisiones | DimConceptoComision | Dimension |
| DetallesComisiones | DimProducto | Dimension |
| SimcardRecibidos | DimSimCardRecibido | Dimension |
| ListadoPuntoVentas | DimPuntoVenta | Dimension |
| RecargaPrepago | FactRecargas | Fact |
| RecargaPrepago | DimTipoProducto | Dimension |
| RecargaPrepago | DimTipoActivacion | Dimension |
| Localidades | DimSucursal | Dimension |
| Calendario | DimCalendario | Dimension |
| MapaPuntoVentas | DimMapa | Dimension |
| VentaEquipo | FactVentaEquipo | Fact |
| VentaEquipo | DimArticulos | Dimension |
| VentaEquipo | DimTipoFactura | Dimension |
| VentaEquipo | DimTipoNCF | Dimension |
| VentaEquipo | DimTipoPrecio | Dimension |
| CostosEquipos | FactCostoEquipo | Fact |
| Promotores | DimPromotores | Dimension |
| ReportePromotores | DimReportePromotores | Dimension |

> **Confidential.** By agreement with the client, only table names are published. Columns, keys, transformation rules
> and calculations are not shown because they contain business rules that cannot be disclosed.

## The activation events file

The internal field system writes one TXT file per batch of SIM activations, in a block layout mixed with noise. Python
turns each file into a flat CSV (one row per activation, validated coordinates), the pipeline loads it into staging, and
`pre.usp_Prod_PointOfSaleLocation` keeps the latest valid coordinates per point of sale. That is what draws every point
on the map, and the seller and point of sale ids are what link each activation to sales, commissions and inventory.
Code: `../python/activation_events_cleaner.py` (with a synthetic sample and a test) and `../sql/05_pos_locations.sql`.
