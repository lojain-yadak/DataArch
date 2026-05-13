# Run ETL on the Real Sakila Database

This version is prepared to connect to the real MySQL `sakila` schema shown in MySQL Workbench.

## 1. Open PowerShell in the project folder

Example:

```powershell
cd C:\Users\asus\Downloads\Movie_Rental_DW_Solution_Files_FIXED\movie_rental_dw_solution
```

## 2. Install requirements

```powershell
pip install -r requirements.txt
```

## 3. Run the real database runner

```powershell
python run_real_sakila.py
```

Use these values when it asks:

```text
MySQL host [localhost]:
MySQL port [3306]:
MySQL username [root]:
MySQL password: write your real MySQL password
Source database/schema [sakila]:
Output folder [output_dw_real]:
```

Just press Enter for all default values except the password.

## 4. Expected output

The script should print:

```text
Connection successful.
Running ETL using the real database...
Saved dim_date: ... rows -> output_dw_real\dim_date.csv
Saved dim_customer: ... rows -> output_dw_real\dim_customer.csv
Saved dim_film: ... rows -> output_dw_real\dim_film.csv
Saved dim_category: ... rows -> output_dw_real\dim_category.csv
Saved dim_actor: ... rows -> output_dw_real\dim_actor.csv
Saved dim_store: ... rows -> output_dw_real\dim_store.csv
Saved dim_staff: ... rows -> output_dw_real\dim_staff.csv
Saved bridge_film_category: ... rows -> output_dw_real\bridge_film_category.csv
Saved bridge_film_actor: ... rows -> output_dw_real\bridge_film_actor.csv
Saved fact_rental: ... rows -> output_dw_real\fact_rental.csv
Saved fact_payment: ... rows -> output_dw_real\fact_payment.csv
Saved fact_inventory_availability: ... rows -> output_dw_real\fact_inventory_availability.csv
Saved data_quality_report: ... rows -> output_dw_real\data_quality_report.csv
ETL finished successfully.
```

## 5. If connection fails

Check these points:

1. MySQL Server is running.
2. The schema name is exactly `sakila`.
3. The username is usually `root`.
4. The password is your real MySQL password.
5. The port is usually `3306`.

## 6. Alternative command without prompts

If you prefer environment variables:

```powershell
$env:SOURCE_CONN="mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/sakila"
python etl_design_pseudocode.py --output output_dw_real
```

If your password contains special characters such as `@`, `#`, `%`, use `run_real_sakila.py` instead because it safely handles the password.


Troubleshooting note:
If you saw an error about duplicate columns like last_update_x / last_update_y, this fixed version removes repeated Sakila metadata columns before merging address, city, and country.
