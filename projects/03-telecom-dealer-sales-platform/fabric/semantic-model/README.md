# Semantic models

Two semantic models sit on top of the Warehouse star schema. Both are refreshed by the last step of
`pl_IngestDataToPresentation`, so the report always shows the week that just loaded.

| Model | Purpose | Screenshot |
|---|---|---|
| `sm_PuntoVenta` | Points of sale, activations, inventory, amounts, map, alerts and top 100 | `../../images/screenshots/semantic-model-point-of-sale.jpg` |
| `sm_ComisionesCuentas` | Commissions by account: what the operator paid and what was paid out to distributors | `../../images/screenshots/semantic-model-commissions.jpg` |

> **Confidential.** Only table names and relationships are published. Columns, keys and DAX formulas include the
> client's business rules and are not shown. Field lists in the screenshots are blurred on purpose.

## Tables

**Fact tables (4):** FactComisiones, FactCostoEquipo, FactRecargas, FactVentaEquipo
(plus FactComisionesCuentas in `sm_ComisionesCuentas`).

**Dimensions (22):** DimActivaciones, DimArticulos, DimCalendario, DimCargoAplicado, DimConceptoComision,
DimFiltroBurbuja, DimProducto, DimPromotores, DimProvincia, DimPuntoVenta, DimPuntoVentaConSimCard,
DimPuntoVentaLocalidad, DimPuntoVentaTipo, DimReportePromotores, DimSimcardRecibido, DimSucursal, DimTipoActivacion,
DimTipoFactura, DimTipoNCF, DimTipoPrecio, DimTipoProducto, DimZona.

**Helper tables in the model:** Top100Activaciones, Top100MayorMontoPositivo, Top100MenorMontoPositivo (ranked lists for
the top 100 pages), TiposDeMonto (colors and icons for the positive versus negative cards), FiltroBurbuja (map bubble
legend), Parámetro Fila (field parameters for the detail table).

## Modeling rules followed

- Star schema: facts only relate to dimensions, one direction, many to one.
- One calendar (`DimCalendario`) with role playing relationships for activation, cancellation and commission dates;
  only one is active, the others are used with `USERELATIONSHIP` in the measures.
- Surrogate keys from the SQL database (`...SK`) instead of source codes, so a code reused by a source system does not
  break history.
- Measures live in the model, not in the visuals, so every page and every alert uses the same definition. See
  `../../docs/metrics-dictionary.md`.
