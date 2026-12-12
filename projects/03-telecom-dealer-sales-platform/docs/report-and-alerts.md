# Power BI report and alerts

Four pages, one navigation bar: **Punto Venta**, **Mapa**, **Equipos** and **Promotores**. A date range, a status filter,
a general or detail view, and light and dark themes.

## Punto Venta (overview)

![Overview](../images/screenshots/report-overview.jpg)

- % Montos, Diferencia and the history of positive versus negative amounts.
- Monto Positivo and Monto Negativo, each broken down into its parts.
- Inventory with total activations, en alta and not en alta; Porcentaje en Alta.
- Cost composition and trend by month; activations en alta versus not; activations and altas in the same period.
- **Alerts** panel (bottom left): points of sale low on stock, without sales and not healthy. Each alert opens the list
  of points of sale behind it, with code, stock, province, municipality, seller and coordinates, ready to act on.
- **Top 100** lists: highest activations, highest positive amount, lowest positive amount and lowest inventory.

The **Detalle** button swaps the charts for a table by province:

![Detail](../images/screenshots/report-detail-panel.jpg)

Every visual can be opened on its own:

| | |
|---|---|
| ![](../images/screenshots/report-detail-by-province.jpg) | ![](../images/screenshots/report-commissions-by-province.jpg) |
| ![](../images/screenshots/report-net-difference.jpg) | ![](../images/screenshots/report-cost-trend.jpg) |
| ![](../images/screenshots/report-history.jpg) | ![](../images/screenshots/report-activations-by-month.jpg) |

## Mapa (status of every point of sale)

![Map](../images/screenshots/report-map-status.jpg)

Each bubble is a point of sale, placed with the coordinates of its activations and colored by status (healthy, new,
never sold, not healthy, low stock, closed). Selecting a point opens its panel: SIM cards received, stock, positive and
negative amounts, activations versus altas and the net difference.

![Point of sale panel](../images/screenshots/report-map-point-of-sale.jpg)

## Alerts

| Alert | Who acts | What they do |
|---|---|---|
| Bajo en Stock | Logistics | Send SIM cards before the point of sale runs out |
| Sin Ventas | Sales supervisors | Visit or call points of sale that hold stock and do not activate |
| No Saludables | Sales management | Review points of sale whose activity dropped |
| Nunca ha Vendido | Promoters | Train or recover points of sale that received stock and never sold |
| Top and bottom 100 | Management | Recognize the best performers and focus support on the weakest |

Alerts are measures in the semantic model, so the panel, the map colors and the drill through lists always agree.
