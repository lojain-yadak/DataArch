# Movie Rental Data Warehouse - Final Approved Package

This repository contains the final solution for the Movie Rental Data Warehouse Design assignment.

## Main Required Files

- `report/Movie_Rental_DW_Report.pdf` - final report in the required structure.
- `report/Movie_Rental_DW_Report.docx` - editable report.
- `dimensional_model_diagram.png` - final dimensional model diagram.
- `schema_design.sql` - SQL schema for the dimensional model.
- `etl_design_pseudocode.py` - ETL code using pandas and SQLAlchemy.
- `run_real_sakila.py` - runner for connecting to a local real Sakila database.
- `output_dw_real/` - real CSV outputs generated from Sakila.
- `charts/` - matplotlib charts and chart-generation script.
- `requirements.txt` - Python dependencies.

## Report Structure

1. Introduction
2. Business Questions
3. Dimensional Model Design
   - 3.1 Selected Business Processes
   - 3.2 Fact Tables
   - 3.3 Dimension Tables
4. Dimensional Model Diagram
5. ETL Design
   - 5.1 Extract
   - 5.2 Transform
   - 5.3 Load
6. Data Quality Considerations
7. Conclusion

## Real Output Row Counts

| Output | Rows |
|---|---:|
| `bridge_film_actor.csv` | 5462 |
| `bridge_film_category.csv` | 1000 |
| `data_quality_report.csv` | 5 |
| `dim_actor.csv` | 200 |
| `dim_category.csv` | 16 |
| `dim_customer.csv` | 599 |
| `dim_date.csv` | 90 |
| `dim_film.csv` | 1000 |
| `dim_staff.csv` | 2 |
| `dim_store.csv` | 2 |
| `fact_inventory_availability.csv` | 1521 |
| `fact_payment.csv` | 16044 |
| `fact_rental.csv` | 16044 |

## How to Install Requirements

```powershell
pip install -r requirements.txt
```

## How to Run ETL on Real Sakila Database

```powershell
python run_real_sakila.py
```

Use values similar to:

```text
Host: 127.0.0.1
Port: 3306
Username: root
Database: sakila
```

Then enter the MySQL password when prompted.

## How to Generate Charts

```powershell
python charts/generate_charts.py
```

The charts are created from `output_dw_real`.
