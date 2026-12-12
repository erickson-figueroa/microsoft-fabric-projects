"""Generate the demo data for Northpeak Outdoor Supply, a fictional company.

Writes Parquet files that follow the layout the Fabric lakehouse expects:

    output/regions/regions.parquet
    output/salespeople/salespeople.parquet
    output/customers/customers.parquet
    output/products/products.parquet
    output/sales/sales_YYYY_MM.parquet      one file per month

The whole dataset stays under 2,000 rows so it runs comfortably on an F0 capacity.
The data is random but reproducible: the same seed always gives the same files.

Usage:
    python generate_sales_data.py                       # Jan 2025 to Nov 2026
    python generate_sales_data.py --until 2026-10       # stop earlier, to show an incremental load later
"""
from __future__ import annotations

import argparse
import random
from datetime import date, timedelta
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

SEED = 42
START = date(2025, 1, 1)
DEFAULT_END = "2026-11"
MAX_ROWS = 2000

REGIONS = [
    (1, "West", "United States"),
    (2, "Central", "United States"),
    (3, "East", "United States"),
    (4, "Canada", "Canada"),
    (5, "Mexico", "Mexico"),
]

FIRST_NAMES = ["Ana", "Luis", "Maria", "James", "Sofia", "David", "Laura", "Daniel", "Elena", "Mark", "Carmen", "Paul"]
LAST_NAMES = ["Torres", "Smith", "Garcia", "Brown", "Lopez", "Wilson",
              "Martin", "Clark", "Reyes", "Lee", "Diaz", "Hall"]

CATALOG = {
    "Camping": {"Tents": (120, 420), "Sleeping Bags": (45, 180), "Stoves": (35, 140)},
    "Hiking": {"Backpacks": (60, 260), "Trekking Poles": (25, 90), "Boots": (80, 240)},
    "Climbing": {"Harnesses": (50, 150), "Ropes": (90, 300)},
    "Apparel": {"Jackets": (70, 320), "Base Layers": (25, 85)},
}

CITIES = {
    1: ["Seattle", "Portland", "Denver", "San Diego"],
    2: ["Chicago", "Austin", "Minneapolis", "Kansas City"],
    3: ["Boston", "New York", "Atlanta", "Raleigh"],
    4: ["Winnipeg", "Toronto", "Vancouver", "Calgary"],
    5: ["Monterrey", "Guadalajara", "Mexico City", "Puebla"],
}

SINGULAR = {"Tents": "Tent", "Sleeping Bags": "Sleeping Bag", "Stoves": "Stove", "Backpacks": "Backpack",
            "Trekking Poles": "Trekking Pole", "Boots": "Boots", "Harnesses": "Harness", "Ropes": "Rope",
            "Jackets": "Jacket", "Base Layers": "Base Layer"}

SEGMENTS = ["Retail", "Wholesale", "Online"]
CHANNELS = ["Store", "Online", "Distributor"]
# Outdoor gear sells more in spring and summer.
SEASONALITY = {1: 0.7, 2: 0.75, 3: 0.95, 4: 1.1, 5: 1.25, 6: 1.35, 7: 1.35, 8: 1.2, 9: 1.0, 10: 0.9, 11: 0.95, 12: 1.1}


def months(start: date, until: str):
    year, month = map(int, until.split("-"))
    current = start
    while (current.year, current.month) <= (year, month):
        yield current.year, current.month
        current = date(current.year + (current.month == 12), current.month % 12 + 1, 1)


def last_day(year: int, month: int) -> date:
    return date(year + (month == 12), month % 12 + 1, 1) - timedelta(days=1)


def build(until: str, rnd: random.Random) -> dict[str, list[dict]]:
    regions = [{"region_id": r, "region_name": n, "country": c} for r, n, c in REGIONS]

    salespeople = []
    for i in range(1, 13):
        salespeople.append({
            "salesperson_id": i,
            "full_name": f"{FIRST_NAMES[i - 1]} {LAST_NAMES[(i * 5) % 12]}",
            "region_id": (i - 1) % 5 + 1,
            "hire_date": date(2019 + i % 6, (i * 3) % 12 + 1, 1),
        })

    customers = []
    for i in range(1, 151):
        region_id = rnd.choice([1, 1, 2, 2, 3, 3, 4, 5])
        customers.append({
            "customer_id": i,
            "customer_name": f"{rnd.choice(['Summit', 'Trail', 'Ridge', 'Basecamp', 'Alpine', 'Canyon', 'Pine'])} "
                             f"{rnd.choice(['Outfitters', 'Gear Co', 'Sports', 'Adventures', 'Supply'])} {i:03d}",
            "segment": rnd.choices(SEGMENTS, weights=[5, 2, 3])[0],
            "city": rnd.choice(CITIES[region_id]),
            "region_id": region_id,
            "created_date": START - timedelta(days=rnd.randint(30, 1500)),
        })

    products = []
    product_id = 1
    for category, subcategories in CATALOG.items():
        for subcategory, (low, high) in subcategories.items():
            for tier in ("Essential", "Trail", "Pro", "Expedition"):
                if product_id > 40:
                    break
                price = round(low + (high - low) * ("Essential", "Trail", "Pro", "Expedition").index(tier) / 3, 2)
                products.append({
                    "product_id": product_id,
                    "product_name": f"{tier} {SINGULAR[subcategory]}",
                    "category": category,
                    "subcategory": subcategory,
                    "unit_cost": round(price * rnd.uniform(0.48, 0.62), 2),
                    "list_price": price,
                })
                product_id += 1

    sales = []
    line_id = 1
    order_id = 10000
    for n, (year, month) in enumerate(months(START, until)):
        growth = 1 + 0.015 * n                       # the business grows a little every month
        target_lines = round(60 * SEASONALITY[month] * growth)
        lines_this_month = 0
        while lines_this_month < target_lines:
            order_id += 1
            customer = rnd.choice(customers)
            people = [p for p in salespeople if p["region_id"] == customer["region_id"]] or salespeople
            order_date = date(year, month, rnd.randint(1, last_day(year, month).day))
            channel = "Online" if customer["segment"] == "Online" else rnd.choice(CHANNELS)
            for _ in range(min(rnd.choice([1, 1, 1, 2, 2, 3]), target_lines - lines_this_month)):
                product = rnd.choice(products)
                if customer["segment"] == "Wholesale":
                    discount = rnd.choice([0, 0, 0, 0.05, 0.1, 0.15])
                else:
                    discount = rnd.choice([0, 0, 0, 0.05])
                sales.append({
                    "order_line_id": line_id,
                    "order_id": order_id,
                    "order_date": order_date,
                    "customer_id": customer["customer_id"],
                    "product_id": product["product_id"],
                    "salesperson_id": rnd.choice(people)["salesperson_id"],
                    "channel": channel,
                    "quantity": rnd.choices([1, 2, 3, 4, 5, 10], weights=[40, 25, 15, 8, 7, 5])[0],
                    "unit_price": product["list_price"],
                    "discount_pct": discount,
                })
                line_id += 1
                lines_this_month += 1

    return {"regions": regions, "salespeople": salespeople, "customers": customers, "products": products,
            "sales": sales}


def write(tables: dict[str, list[dict]], output: Path) -> None:
    for name, rows in tables.items():
        if name == "sales":
            continue
        folder = output / name
        folder.mkdir(parents=True, exist_ok=True)
        pq.write_table(pa.Table.from_pylist(rows), folder / f"{name}.parquet")

    by_month: dict[str, list[dict]] = {}
    for row in tables["sales"]:
        by_month.setdefault(row["order_date"].strftime("%Y_%m"), []).append(row)
    folder = output / "sales"
    folder.mkdir(parents=True, exist_ok=True)
    for key, rows in by_month.items():
        pq.write_table(pa.Table.from_pylist(rows), folder / f"sales_{key}.parquet")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--until", default=DEFAULT_END, help="last month to generate, as YYYY-MM (default %(default)s)")
    parser.add_argument("--output", default=str(Path(__file__).parent / "output"), help="output folder")
    args = parser.parse_args()

    tables = build(args.until, random.Random(SEED))
    total = sum(len(rows) for rows in tables.values())
    if total > MAX_ROWS:
        raise SystemExit(f"{total} rows is over the {MAX_ROWS} row budget for this demo")

    write(tables, Path(args.output))
    for name, rows in tables.items():
        print(f"{name:<12} {len(rows):>5} rows")
    print(f"{'total':<12} {total:>5} rows  ->  {args.output}")


if __name__ == "__main__":
    main()
