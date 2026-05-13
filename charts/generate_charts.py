# generate_charts.py
# Movie Rental Data Warehouse Charts using matplotlib
# Put this file inside the same folder that contains output_dw_real, then run:
# python generate_charts.py

import os
import pandas as pd
import matplotlib.pyplot as plt


def find_output_folder():
    if os.path.isdir("output_dw_real"):
        return "output_dw_real"
    if os.path.isdir("output_dw"):
        return "output_dw"
    raise FileNotFoundError("Cannot find output_dw_real or output_dw folder. Put this file beside the output folder.")


def read_csv(folder, name):
    path = os.path.join(folder, name)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Missing file: {path}")
    return pd.read_csv(path)


def first_existing_column(df, names):
    for name in names:
        if name in df.columns:
            return name
    return None


def save_bar_chart(data, x_col, y_col, title, xlabel, ylabel, output_path, rotate=True):
    plt.figure(figsize=(12, 6))
    plt.bar(data[x_col].astype(str), data[y_col])
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    if rotate:
        plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()
    print("Saved chart:", output_path)


def save_line_chart(data, x_col, y_col, title, xlabel, ylabel, output_path):
    plt.figure(figsize=(12, 6))
    plt.plot(data[x_col].astype(str), data[y_col], marker="o")
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()
    print("Saved chart:", output_path)


def main():
    folder = find_output_folder()
    charts_folder = "charts"
    os.makedirs(charts_folder, exist_ok=True)

    print("Reading data from:", folder)

    dim_date = read_csv(folder, "dim_date.csv")
    dim_film = read_csv(folder, "dim_film.csv")
    dim_category = read_csv(folder, "dim_category.csv")
    bridge_film_category = read_csv(folder, "bridge_film_category.csv")
    dim_store = read_csv(folder, "dim_store.csv")
    fact_rental = read_csv(folder, "fact_rental.csv")
    fact_payment = read_csv(folder, "fact_payment.csv")
    fact_inventory = read_csv(folder, "fact_inventory_availability.csv")

    # -------------------------------------------------
    # Chart 1: Top 10 rented films
    # -------------------------------------------------
    top_films = (
        fact_rental
        .merge(dim_film[["film_key", "title"]], on="film_key", how="left")
        .groupby("title", as_index=False)["rental_count"]
        .sum()
        .sort_values("rental_count", ascending=False)
        .head(10)
    )
    save_bar_chart(
        top_films,
        "title",
        "rental_count",
        "Top 10 Rented Films",
        "Film",
        "Number of Rentals",
        os.path.join(charts_folder, "top_10_rented_films.png")
    )

    # -------------------------------------------------
    # Chart 2: Revenue by category
    # -------------------------------------------------
    payment_with_category = (
        fact_payment
        .merge(bridge_film_category, on="film_key", how="left")
        .merge(dim_category[["category_key", "category_name"]], on="category_key", how="left")
    )

    revenue_by_category = (
        payment_with_category
        .groupby("category_name", as_index=False)["payment_amount"]
        .sum()
        .sort_values("payment_amount", ascending=False)
    )
    save_bar_chart(
        revenue_by_category,
        "category_name",
        "payment_amount",
        "Revenue by Film Category",
        "Category",
        "Total Revenue",
        os.path.join(charts_folder, "revenue_by_category.png")
    )

    # -------------------------------------------------
    # Chart 3: Monthly revenue trend
    # This supports both possible column names:
    # year/month OR year_number/month_number
    # -------------------------------------------------
    year_col = first_existing_column(dim_date, ["year", "year_number"])
    month_col = first_existing_column(dim_date, ["month", "month_number"])

    if year_col is None or month_col is None:
        print("Skipping monthly revenue chart because dim_date does not contain year/month columns.")
        print("dim_date columns are:", list(dim_date.columns))
    else:
        monthly_revenue = fact_payment.merge(
            dim_date[["date_key", year_col, month_col]],
            left_on="payment_date_key",
            right_on="date_key",
            how="left"
        )

        monthly_revenue = monthly_revenue.dropna(subset=[year_col, month_col]).copy()
        monthly_revenue["year_month"] = (
            monthly_revenue[year_col].astype(int).astype(str) + "-" +
            monthly_revenue[month_col].astype(int).astype(str).str.zfill(2)
        )

        monthly_revenue = (
            monthly_revenue
            .groupby("year_month", as_index=False)["payment_amount"]
            .sum()
            .sort_values("year_month")
        )

        save_line_chart(
            monthly_revenue,
            "year_month",
            "payment_amount",
            "Monthly Revenue Trend",
            "Month",
            "Total Revenue",
            os.path.join(charts_folder, "monthly_revenue_trend.png")
        )

    # -------------------------------------------------
    # Chart 4: Revenue by store
    # -------------------------------------------------
    store_label_col = first_existing_column(dim_store, ["store_name", "store_id", "store_address"])
    if store_label_col is None:
        store_label_col = "store_key"

    revenue_by_store = (
        fact_payment
        .merge(dim_store[["store_key", store_label_col]], on="store_key", how="left")
        .groupby(store_label_col, as_index=False)["payment_amount"]
        .sum()
        .sort_values("payment_amount", ascending=False)
    )
    save_bar_chart(
        revenue_by_store,
        store_label_col,
        "payment_amount",
        "Revenue by Store",
        "Store",
        "Total Revenue",
        os.path.join(charts_folder, "revenue_by_store.png"),
        rotate=False
    )

    # -------------------------------------------------
    # Chart 5: Inventory availability by store
    # -------------------------------------------------
    inventory_by_store = (
        fact_inventory
        .merge(dim_store[["store_key", store_label_col]], on="store_key", how="left")
        .groupby(store_label_col, as_index=False)[["total_inventory_count", "rented_count", "available_count"]]
        .sum()
    )

    plt.figure(figsize=(10, 6))
    x = list(range(len(inventory_by_store)))
    width = 0.25

    plt.bar([i - width for i in x], inventory_by_store["total_inventory_count"], width=width, label="Total")
    plt.bar(x, inventory_by_store["rented_count"], width=width, label="Rented")
    plt.bar([i + width for i in x], inventory_by_store["available_count"], width=width, label="Available")

    plt.title("Inventory Availability by Store")
    plt.xlabel("Store")
    plt.ylabel("Count")
    plt.xticks(x, inventory_by_store[store_label_col].astype(str))
    plt.legend()
    plt.tight_layout()

    output_path = os.path.join(charts_folder, "inventory_availability_by_store.png")
    plt.savefig(output_path, dpi=300)
    plt.close()
    print("Saved chart:", output_path)

    # -------------------------------------------------
    # Chart 6: Late returns count by film
    # -------------------------------------------------
    if "late_return_flag" in fact_rental.columns:
        late_by_film = (
            fact_rental
            .merge(dim_film[["film_key", "title"]], on="film_key", how="left")
            .groupby("title", as_index=False)["late_return_flag"]
            .sum()
            .sort_values("late_return_flag", ascending=False)
            .head(10)
        )

        save_bar_chart(
            late_by_film,
            "title",
            "late_return_flag",
            "Top 10 Films with Late Returns",
            "Film",
            "Late Returns Count",
            os.path.join(charts_folder, "top_10_late_return_films.png")
        )

    print("-------------------------------------------------")
    print("All charts finished successfully.")
    print("Charts are inside the folder:", charts_folder)


if __name__ == "__main__":
    main()
