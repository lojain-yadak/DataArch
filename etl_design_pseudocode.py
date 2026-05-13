"""
Movie Rental Data Warehouse - ETL Design Script

This file is written for the assignment as a runnable ETL skeleton.
It supports two modes:

1) Demo mode (default):
   Run: python etl_design_pseudocode.py
   The script uses small built-in sample data and writes CSV outputs to output_dw/.
   This is useful when you do not have MySQL/Sakila installed.

2) Database mode:
   Set real connection strings, then run the script.
   PowerShell example:
      $env:SOURCE_CONN="mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/sakila"
      $env:DW_CONN="mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/movie_rental_dw"
      python etl_design_pseudocode.py

Required packages:
   pip install pandas sqlalchemy pymysql
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path
from typing import Dict, Iterable, Tuple

import pandas as pd

REQUIRED_TABLES = [
    "rental",
    "payment",
    "customer",
    "film",
    "inventory",
    "store",
    "staff",
    "address",
    "city",
    "country",
    "category",
    "film_category",
    "language",
    "actor",
    "film_actor",
]

OUTPUT_DIR = Path("output_dw")


def clean_identifier(name: str) -> str:
    """Allow only normal table names to avoid invalid SQL."""
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
        raise ValueError(f"Invalid table name: {name}")
    return name


def create_db_engine(conn: str | None):
    if not conn:
        return None
    try:
        from sqlalchemy import create_engine
    except ModuleNotFoundError:
        print("Missing package: sqlalchemy")
        print("Please install packages using: pip install -r requirements.txt")
        sys.exit(1)
    return create_engine(conn, future=True)


def read_table(name: str, src_engine, sample_tables: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    name = clean_identifier(name)
    if src_engine is None:
        return sample_tables[name].copy()
    return pd.read_sql(f"SELECT * FROM `{name}`", src_engine)


def make_date_key(series: pd.Series) -> pd.Series:
    dt = pd.to_datetime(series, errors="coerce")
    return dt.dt.strftime("%Y%m%d").astype("Int64")


def add_surrogate_key(df: pd.DataFrame, key_name: str) -> pd.DataFrame:
    df = df.reset_index(drop=True).copy()
    if key_name in df.columns:
        df = df.drop(columns=[key_name])
    df.insert(0, key_name, range(1, len(df) + 1))
    return df


def build_dim_date(*date_series: pd.Series) -> pd.DataFrame:
    columns = [
        "date_key",
        "full_date",
        "day_number",
        "month_number",
        "month_name",
        "quarter_number",
        "year_number",
        "day_name",
    ]
    if not date_series:
        return pd.DataFrame(columns=columns)

    dates = pd.concat([pd.to_datetime(s, errors="coerce") for s in date_series])
    dates = dates.dropna().dt.normalize().drop_duplicates().sort_values()

    if dates.empty:
        return pd.DataFrame(columns=columns)

    df = pd.DataFrame({"full_date": dates})
    df["date_key"] = df["full_date"].dt.strftime("%Y%m%d").astype(int)
    df["day_number"] = df["full_date"].dt.day
    df["month_number"] = df["full_date"].dt.month
    df["month_name"] = df["full_date"].dt.month_name()
    df["quarter_number"] = df["full_date"].dt.quarter
    df["year_number"] = df["full_date"].dt.year
    df["day_name"] = df["full_date"].dt.day_name()
    return df[columns]


def build_sample_data() -> Dict[str, pd.DataFrame]:
    """Small demo dataset that follows the same structure as the movie rental OLTP tables."""
    return {
        "rental": pd.DataFrame(
            {
                "rental_id": [1, 2, 3, 4],
                "rental_date": ["2026-04-01", "2026-04-02", "2026-04-03", "2026-04-04"],
                "inventory_id": [1, 2, 3, 1],
                "customer_id": [1, 2, 1, 3],
                "return_date": ["2026-04-04", "2026-04-09", None, "2026-04-06"],
                "staff_id": [1, 1, 2, 2],
            }
        ),
        "payment": pd.DataFrame(
            {
                "payment_id": [1, 2, 3, 4],
                "customer_id": [1, 2, 1, 3],
                "staff_id": [1, 1, 2, 2],
                "rental_id": [1, 2, 3, 4],
                "amount": [2.99, 4.99, 2.99, 3.99],
                "payment_date": ["2026-04-01", "2026-04-02", "2026-04-03", "2026-04-04"],
            }
        ),
        "customer": pd.DataFrame(
            {
                "customer_id": [1, 2, 3],
                "store_id": [1, 1, 2],
                "first_name": ["Ahmad", "Sara", "Lina"],
                "last_name": ["Ali", "Omar", "Naser"],
                "email": ["ahmad@mail.com", "sara@mail.com", "lina@mail.com"],
                "address_id": [1, 2, 3],
                "active": [1, 1, 0],
            }
        ),
        "film": pd.DataFrame(
            {
                "film_id": [1, 2, 3],
                "title": ["River Story", "City Lights", "Fast Road"],
                "description": ["Drama movie", "Family movie", "Action movie"],
                "release_year": [2020, 2021, 2022],
                "language_id": [1, 1, 1],
                "rental_duration": [3, 5, 2],
                "rental_rate": [2.99, 4.99, 3.99],
                "replacement_cost": [15.99, 20.99, 18.99],
                "rating": ["PG", "G", "PG-13"],
            }
        ),
        "inventory": pd.DataFrame(
            {
                "inventory_id": [1, 2, 3, 4],
                "film_id": [1, 2, 3, 1],
                "store_id": [1, 1, 2, 2],
            }
        ),
        "store": pd.DataFrame(
            {"store_id": [1, 2], "manager_staff_id": [1, 2], "address_id": [4, 5]}
        ),
        "staff": pd.DataFrame(
            {
                "staff_id": [1, 2],
                "first_name": ["Mona", "Khaled"],
                "last_name": ["Saleh", "Hassan"],
                "email": ["mona@shop.com", "khaled@shop.com"],
                "active": [1, 1],
                "store_id": [1, 2],
                "address_id": [4, 5],
            }
        ),
        "address": pd.DataFrame(
            {
                "address_id": [1, 2, 3, 4, 5],
                "address": ["A St", "B St", "C St", "Store 1 St", "Store 2 St"],
                "city_id": [1, 1, 2, 1, 2],
            }
        ),
        "city": pd.DataFrame({"city_id": [1, 2], "city": ["Nablus", "Ramallah"], "country_id": [1, 1]}),
        "country": pd.DataFrame({"country_id": [1], "country": ["Palestine"]}),
        "category": pd.DataFrame({"category_id": [1, 2, 3], "name": ["Drama", "Family", "Action"]}),
        "film_category": pd.DataFrame({"film_id": [1, 2, 3], "category_id": [1, 2, 3]}),
        "language": pd.DataFrame({"language_id": [1], "name": ["English"]}),
        "actor": pd.DataFrame(
            {"actor_id": [1, 2, 3], "first_name": ["Adam", "Noor", "Omar"], "last_name": ["Smith", "Ali", "Yousef"]}
        ),
        "film_actor": pd.DataFrame({"film_id": [1, 1, 2, 3], "actor_id": [1, 2, 2, 3]}),
    }


def build_dimensions(tables: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
    rental = tables["rental"]
    payment = tables["payment"]
    customer = tables["customer"]
    film = tables["film"]
    store = tables["store"]
    staff = tables["staff"]
    address = tables["address"]
    city = tables["city"]
    country = tables["country"]
    category = tables["category"]
    film_category = tables["film_category"]
    language = tables["language"]
    actor = tables["actor"]
    film_actor = tables["film_actor"]

    dim_date = build_dim_date(rental["rental_date"], rental["return_date"], payment["payment_date"])

    # Keep only needed columns before merging.
    # Sakila tables contain repeated columns such as last_update in address, city, and country.
    # If we merge all columns, pandas may create duplicated last_update_x / last_update_y columns.
    # Selecting only the required columns avoids that problem and keeps the ETL output clean.
    address_clean = address[["address_id", "address", "city_id"]].copy()
    city_clean = city[["city_id", "city", "country_id"]].copy()
    country_clean = country[["country_id", "country"]].copy()

    loc = address_clean.merge(city_clean, on="city_id", how="left")
    loc = loc.merge(country_clean, on="country_id", how="left")
    loc = loc.rename(columns={"address": "street_address"})

    dim_customer = customer.merge(loc, on="address_id", how="left")
    dim_customer["full_name"] = dim_customer["first_name"].fillna("") + " " + dim_customer["last_name"].fillna("")
    dim_customer["active_status"] = dim_customer["active"].map({1: "Active", 0: "Inactive"}).fillna("Unknown")
    dim_customer = dim_customer[["customer_id", "full_name", "email", "active_status", "street_address", "city", "country"]]
    dim_customer = dim_customer.rename(columns={"street_address": "address"})
    dim_customer = add_surrogate_key(dim_customer.drop_duplicates("customer_id"), "customer_key")

    lang = language.rename(columns={"name": "language_name"})[["language_id", "language_name"]]
    dim_film = film.merge(lang, on="language_id", how="left")
    dim_film = dim_film[
        [
            "film_id",
            "title",
            "description",
            "release_year",
            "rental_duration",
            "rental_rate",
            "replacement_cost",
            "rating",
            "language_name",
        ]
    ]
    dim_film = add_surrogate_key(dim_film.drop_duplicates("film_id"), "film_key")

    dim_category = category.rename(columns={"name": "category_name"})[["category_id", "category_name"]]
    dim_category = add_surrogate_key(dim_category.drop_duplicates("category_id"), "category_key")

    dim_actor = actor.copy()
    dim_actor["full_name"] = dim_actor["first_name"].fillna("") + " " + dim_actor["last_name"].fillna("")
    dim_actor = add_surrogate_key(dim_actor[["actor_id", "full_name"]].drop_duplicates("actor_id"), "actor_key")

    dim_store = store.merge(loc, on="address_id", how="left")
    dim_store = dim_store[["store_id", "street_address", "city", "country", "manager_staff_id"]]
    dim_store = dim_store.rename(columns={"street_address": "store_address"})
    dim_store = add_surrogate_key(dim_store.drop_duplicates("store_id"), "store_key")

    dim_staff = staff.copy()
    dim_staff["full_name"] = dim_staff["first_name"].fillna("") + " " + dim_staff["last_name"].fillna("")
    dim_staff["active_status"] = dim_staff["active"].map({1: "Active", 0: "Inactive"}).fillna("Unknown")
    dim_staff = dim_staff[["staff_id", "full_name", "email", "active_status", "store_id"]]
    dim_staff = add_surrogate_key(dim_staff.drop_duplicates("staff_id"), "staff_key")

    bridge_film_category = (
        film_category.merge(dim_film[["film_key", "film_id"]], on="film_id", how="left")
        .merge(dim_category[["category_key", "category_id"]], on="category_id", how="left")[["film_key", "category_key"]]
        .dropna()
        .drop_duplicates()
    )

    bridge_film_actor = (
        film_actor.merge(dim_film[["film_key", "film_id"]], on="film_id", how="left")
        .merge(dim_actor[["actor_key", "actor_id"]], on="actor_id", how="left")[["film_key", "actor_key"]]
        .dropna()
        .drop_duplicates()
    )

    return {
        "dim_date": dim_date,
        "dim_customer": dim_customer,
        "dim_film": dim_film,
        "dim_category": dim_category,
        "dim_actor": dim_actor,
        "dim_store": dim_store,
        "dim_staff": dim_staff,
        "bridge_film_category": bridge_film_category,
        "bridge_film_actor": bridge_film_actor,
    }


def build_facts(tables: Dict[str, pd.DataFrame], dims: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
    rental = tables["rental"]
    payment = tables["payment"]
    film = tables["film"]
    inventory = tables["inventory"]

    dim_date = dims["dim_date"]
    dim_customer = dims["dim_customer"]
    dim_film = dims["dim_film"]
    dim_store = dims["dim_store"]
    dim_staff = dims["dim_staff"]

    # Fact_Rental
    rental_enriched = rental.merge(inventory[["inventory_id", "film_id", "store_id"]], on="inventory_id", how="left")
    rental_enriched = rental_enriched.merge(film[["film_id", "rental_duration"]], on="film_id", how="left")
    rental_enriched["rental_date_key"] = make_date_key(rental_enriched["rental_date"])
    rental_enriched["return_date_key"] = make_date_key(rental_enriched["return_date"])
    rental_enriched["rental_duration_days"] = (
        pd.to_datetime(rental_enriched["return_date"], errors="coerce")
        - pd.to_datetime(rental_enriched["rental_date"], errors="coerce")
    ).dt.days
    rental_enriched["late_days"] = (rental_enriched["rental_duration_days"] - rental_enriched["rental_duration"]).clip(lower=0)
    rental_enriched["late_days"] = rental_enriched["late_days"].fillna(0).astype(int)
    rental_enriched["late_return_flag"] = (rental_enriched["late_days"] > 0).astype(int)
    rental_enriched["rental_count"] = 1

    fact_rental = (
        rental_enriched.merge(dim_customer[["customer_key", "customer_id"]], on="customer_id", how="left")
        .merge(dim_film[["film_key", "film_id"]], on="film_id", how="left")
        .merge(dim_store[["store_key", "store_id"]], on="store_id", how="left")
        .merge(dim_staff[["staff_key", "staff_id"]], on="staff_id", how="left")
    )
    fact_rental = fact_rental[
        [
            "rental_id",
            "rental_date_key",
            "return_date_key",
            "customer_key",
            "film_key",
            "store_key",
            "staff_key",
            "rental_count",
            "rental_duration_days",
            "late_return_flag",
            "late_days",
        ]
    ]
    fact_rental = add_surrogate_key(fact_rental, "rental_fact_key")

    # Fact_Payment
    payment_enriched = payment.merge(rental[["rental_id", "inventory_id"]], on="rental_id", how="left")
    payment_enriched = payment_enriched.merge(inventory[["inventory_id", "film_id", "store_id"]], on="inventory_id", how="left")
    payment_enriched["payment_date_key"] = make_date_key(payment_enriched["payment_date"])
    payment_enriched["payment_count"] = 1
    payment_enriched["revenue_amount"] = payment_enriched["amount"]

    fact_payment = (
        payment_enriched.merge(dim_customer[["customer_key", "customer_id"]], on="customer_id", how="left")
        .merge(dim_film[["film_key", "film_id"]], on="film_id", how="left")
        .merge(dim_store[["store_key", "store_id"]], on="store_id", how="left")
        .merge(dim_staff[["staff_key", "staff_id"]], on="staff_id", how="left")
    )
    fact_payment = fact_payment[
        [
            "payment_id",
            "payment_date_key",
            "customer_key",
            "film_key",
            "store_key",
            "staff_key",
            "amount",
            "payment_count",
            "revenue_amount",
        ]
    ].rename(columns={"amount": "payment_amount"})
    fact_payment = add_surrogate_key(fact_payment, "payment_fact_key")

    # Fact_Inventory_Availability
    inventory_stock = inventory.groupby(["film_id", "store_id"]).size().reset_index(name="total_inventory_count")
    fact_inventory = inventory_stock.merge(dim_film[["film_key", "film_id"]], on="film_id", how="left")
    fact_inventory = fact_inventory.merge(dim_store[["store_key", "store_id"]], on="store_id", how="left")
    fact_inventory["date_key"] = int(dim_date["date_key"].max()) if not dim_date.empty else pd.NA
    fact_inventory["rented_count"] = 0
    fact_inventory["available_count"] = fact_inventory["total_inventory_count"]
    fact_inventory = fact_inventory[
        ["date_key", "film_key", "store_key", "total_inventory_count", "rented_count", "available_count"]
    ]
    fact_inventory = add_surrogate_key(fact_inventory, "inventory_fact_key")

    return {
        "fact_rental": fact_rental,
        "fact_payment": fact_payment,
        "fact_inventory_availability": fact_inventory,
    }


def run_quality_checks(tables: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    fact_rental = tables["fact_rental"]
    fact_payment = tables["fact_payment"]

    checks: Iterable[Tuple[str, bool, str]] = [
        ("No duplicate rental_id", fact_rental["rental_id"].is_unique, "Fact_Rental rental_id should be unique."),
        ("No duplicate payment_id", fact_payment["payment_id"].is_unique, "Fact_Payment payment_id should be unique."),
        (
            "Payment amount is not negative",
            fact_payment["payment_amount"].fillna(0).ge(0).all(),
            "Payment amount must be greater than or equal to zero.",
        ),
        (
            "Rental date key exists",
            fact_rental["rental_date_key"].notna().all(),
            "Every rental row should have a valid rental_date_key.",
        ),
        (
            "Payment date key exists",
            fact_payment["payment_date_key"].notna().all(),
            "Every payment row should have a valid payment_date_key.",
        ),
    ]

    result = pd.DataFrame(
        [{"check_name": name, "status": "PASS" if ok else "FAIL", "description": desc} for name, ok, desc in checks]
    )
    return result


def load_tables(output_tables: Dict[str, pd.DataFrame], dw_engine, output_dir: Path) -> None:
    if dw_engine is None:
        output_dir.mkdir(parents=True, exist_ok=True)
        for table_name, df in output_tables.items():
            path = output_dir / f"{table_name}.csv"
            df.to_csv(path, index=False)
            print(f"Saved {table_name}: {len(df)} rows -> {path}")
        return

    for table_name, df in output_tables.items():
        df.to_sql(table_name, dw_engine, if_exists="replace", index=False)
        print(f"Loaded {table_name}: {len(df)} rows")


def run_etl(source_conn: str | None, dw_conn: str | None, output_dir: Path) -> None:
    sample_mode = not source_conn
    sample_tables = build_sample_data()

    src_engine = create_db_engine(source_conn)
    dw_engine = create_db_engine(dw_conn)

    try:
        if sample_mode:
            print("Running in DEMO mode because SOURCE_CONN is not set.")
            print("The script will use built-in sample data and save CSV files.")
        else:
            print("Running in DATABASE mode.")

        source_tables = {name: read_table(name, src_engine, sample_tables) for name in REQUIRED_TABLES}
        dimensions = build_dimensions(source_tables)
        facts = build_facts(source_tables, dimensions)
        output_tables = {**dimensions, **facts}
        output_tables["data_quality_report"] = run_quality_checks(output_tables)
        load_tables(output_tables, dw_engine, output_dir)
        print("ETL finished successfully.")

    except KeyError as exc:
        print(f"Missing required column or table: {exc}")
        print("Please make sure the OLTP database follows the expected movie rental/Sakila-style schema.")
        sys.exit(1)
    except Exception as exc:
        print("ETL error.")
        print("The source connection may be correct, but a transformation or loading step failed.")
        print("If the error is about duplicated columns, it usually comes from repeated OLTP columns such as last_update.")
        print(f"Original error: {exc}")
        sys.exit(1)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Movie Rental Data Warehouse ETL skeleton")
    parser.add_argument("--source", default=os.getenv("SOURCE_CONN"), help="Source OLTP connection string")
    parser.add_argument("--dw", default=os.getenv("DW_CONN"), help="Target data warehouse connection string")
    parser.add_argument("--output", default=str(OUTPUT_DIR), help="Output folder for CSV files in demo mode")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    run_etl(args.source, args.dw, Path(args.output))


if __name__ == "__main__":
    main()
