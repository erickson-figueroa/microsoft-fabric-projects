# Metrics dictionary

Business definitions of the measures in the report. Names are kept in Spanish, as the users see them. The exact DAX,
filters and commission rules are confidential; what is described here is what each number means and how it is read.

## Money

| Measure | Meaning |
|---|---|
| **$ Monto Positivo** | Income for the dealer: commissions + salvage + recharge commissions |
| $ Comisiones | Commissions paid by the operator for activations and services sold |
| $ Salvamentos | Salvage payments the operator recognizes to the dealer |
| $ Comisión Recargas (Monto Comisión Recarga Prepago) | Commission earned on prepaid recharges sold through the network |
| **$ Monto Negativo** | Outflows: activation cost + SIM card cost + point of sale commission + charge back |
| $ Costo Activación | Cost charged for each activation |
| $ Costo Sim Card (Costo Sim Card Activado) | Cost of the SIM cards that were activated |
| $ Comisión Punto Venta (Comisión Colmado) | Commission the dealer pays out to the authorized points of sale and distributors |
| $ Charge Back | Commissions the operator takes back when a line does not meet the conditions after activation |
| **Diferencia** | Monto Positivo minus Monto Negativo: the net result, shown green with a check when positive |
| % Montos | Share of positive and negative amounts over the total |
| Ingresos Positivos por Provincia | Monto Positivo by province |

## Activations and inventory

| Measure | Meaning |
|---|---|
| # Activaciones totales (Total Act.) | SIM cards activated in the period |
| # Activaciones en Alta (Act. en Alta) | Activations that reached the active status the operator requires ("alta") |
| # No en Alta | Activations that did not reach that status |
| % en Alta (Porcentaje en Alta) | Activations en alta over total activations |
| Inventario (# Inventario Sim Card) | SIM cards in stock at the points of sale |
| % Activadas vs Inventario | Activations over inventory: how fast stock turns into lines |
| % Altas vs Inventario | Activations en alta over inventory |
| Activaciones Altas vs No Altas | Side by side count of both groups |
| Activadas y Altas (mismo período) | Activations of the month that reached alta within the same month |

## Points of sale

| Measure | Meaning |
|---|---|
| # Puntos de Venta con Sim Card (# Colmados con Sim Card) | Points of sale holding SIM card stock |
| % Puntos de Venta con Sim Card | Points of sale with stock over all points of sale |
| # Puntos de Venta Activos | Points of sale with activity in the period |
| Total Punto Venta | Points of sale on the map after filters |

## Point of sale status (map colors and alerts)

| Status | Color | Meaning |
|---|---|---|
| Saludable | Blue | Activates regularly and has stock |
| Nuevo | Yellow | Recently opened |
| Nunca ha Vendido | Purple | Has received SIM cards and never activated one |
| No Saludable | Red | Activity fell below the expected level |
| Bajo Stock | Orange | Stock below the minimum |
| Cerrado | Black | No longer operating |

Thresholds behind each status are part of the client's rules and are not published.
