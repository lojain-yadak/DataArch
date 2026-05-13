-- Movie Rental Data Warehouse - Dimensional Schema
-- Final assignment design: hybrid star schema for Sakila Movie Rental data.
-- Dimensions are loaded first, then bridge tables, then fact tables.

CREATE TABLE dim_staff (
    staff_key INT PRIMARY KEY,
    staff_id INT NOT NULL,
    full_name VARCHAR(150),
    email VARCHAR(150),
    active_status VARCHAR(20),
    store_id INT
);

CREATE TABLE dim_customer (
    customer_key INT PRIMARY KEY,
    customer_id INT NOT NULL,
    full_name VARCHAR(150),
    email VARCHAR(150),
    active_status VARCHAR(20),
    address VARCHAR(255),
    city VARCHAR(100),
    country VARCHAR(100)
);

CREATE TABLE dim_store (
    store_key INT PRIMARY KEY,
    store_id INT NOT NULL,
    store_address VARCHAR(255),
    city VARCHAR(100),
    country VARCHAR(100),
    manager_staff_id INT
);

CREATE TABLE dim_date (
    date_key INT PRIMARY KEY,
    full_date DATE NOT NULL,
    day INT,
    month INT,
    quarter INT,
    year INT,
    day_name VARCHAR(20)
);

CREATE TABLE dim_film (
    film_key INT PRIMARY KEY,
    film_id INT NOT NULL,
    title VARCHAR(255),
    release_year INT,
    rental_duration INT,
    rental_rate DECIMAL(10,2),
    replacement_cost DECIMAL(10,2),
    rating VARCHAR(20),
    language_name VARCHAR(100)
);

CREATE TABLE dim_category (
    category_key INT PRIMARY KEY,
    category_id INT NOT NULL,
    category_name VARCHAR(100)
);

CREATE TABLE dim_actor (
    actor_key INT PRIMARY KEY,
    actor_id INT NOT NULL,
    full_name VARCHAR(150)
);

CREATE TABLE fact_payment (
    payment_fact_key INT PRIMARY KEY,
    payment_id INT NOT NULL,
    payment_date_key INT NOT NULL,
    customer_key INT NOT NULL,
    film_key INT NOT NULL,
    store_key INT NOT NULL,
    staff_key INT NOT NULL,
    payment_amount DECIMAL(10,2) NOT NULL,
    payment_count INT DEFAULT 1,
    revenue_amount DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (payment_date_key) REFERENCES dim_date(date_key),
    FOREIGN KEY (customer_key) REFERENCES dim_customer(customer_key),
    FOREIGN KEY (film_key) REFERENCES dim_film(film_key),
    FOREIGN KEY (store_key) REFERENCES dim_store(store_key),
    FOREIGN KEY (staff_key) REFERENCES dim_staff(staff_key)
);

CREATE TABLE fact_rental (
    rental_fact_key INT PRIMARY KEY,
    rental_id INT NOT NULL,
    rental_date_key INT NOT NULL,
    return_date_key INT,
    customer_key INT NOT NULL,
    film_key INT NOT NULL,
    store_key INT NOT NULL,
    staff_key INT NOT NULL,
    rental_count INT DEFAULT 1,
    duration_days INT,
    late_flag INT,
    late_days INT,
    FOREIGN KEY (rental_date_key) REFERENCES dim_date(date_key),
    FOREIGN KEY (return_date_key) REFERENCES dim_date(date_key),
    FOREIGN KEY (customer_key) REFERENCES dim_customer(customer_key),
    FOREIGN KEY (film_key) REFERENCES dim_film(film_key),
    FOREIGN KEY (store_key) REFERENCES dim_store(store_key),
    FOREIGN KEY (staff_key) REFERENCES dim_staff(staff_key)
);

CREATE TABLE fact_inventory_availability (
    inventory_fact_key INT PRIMARY KEY,
    date_key INT NOT NULL,
    film_key INT NOT NULL,
    store_key INT NOT NULL,
    total_inventory_count INT,
    rented_count INT,
    available_count INT,
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key),
    FOREIGN KEY (film_key) REFERENCES dim_film(film_key),
    FOREIGN KEY (store_key) REFERENCES dim_store(store_key)
);

CREATE TABLE bridge_film_category (
    film_key INT NOT NULL,
    category_key INT NOT NULL,
    PRIMARY KEY (film_key, category_key),
    FOREIGN KEY (film_key) REFERENCES dim_film(film_key),
    FOREIGN KEY (category_key) REFERENCES dim_category(category_key)
);

CREATE TABLE bridge_film_actor (
    film_key INT NOT NULL,
    actor_key INT NOT NULL,
    PRIMARY KEY (film_key, actor_key),
    FOREIGN KEY (film_key) REFERENCES dim_film(film_key),
    FOREIGN KEY (actor_key) REFERENCES dim_actor(actor_key)
);
