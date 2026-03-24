import json
import logging
import sys
from typing import Any, Dict
import os

import pandas as pd
from psycopg2 import Error, connect
from psycopg2.extras import execute_values

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def read_config_file(config_file: str) -> Dict[str, Any]:
    """
    Read database connection parameters from a JSON configuration file.

    Args:
        config_file (str): Path to the JSON configuration file.

    Returns:
        dict: Dictionary containing database connection parameters.
    """
    try:
        with open(config_file, "r") as file:
            config = json.load(file)
    except FileNotFoundError:
        logging.error(f"Config file '{config_file}' not found.")
        raise
    except Exception as e:
        logging.error(f"An error occurred while reading config file: {e}")
        raise
    return config


def read_data_from_file(file_path: str) -> pd.DataFrame:
    """
    Read data from a CSV file using Pandas.

    Args:
        file_path (str): Path to the CSV file.

    Returns:
        pd.DataFrame: DataFrame containing the data.
    """
    try:
        data_df = pd.read_csv(file_path, dtype=str)
    except FileNotFoundError:
        logging.error(f"File '{file_path}' not found.")
        raise
    except Exception as e:
        logging.error(f"An error occurred while reading data from file: {e}")
        raise
    return data_df


def insert_data(
    conn_params: Dict[str, Any], insert_query: str, data_df: pd.DataFrame
) -> None:
    """
    Insert data into the database.

    Args:
        conn_params (dict): Connection parameters for the database.
        insert_query (str): SQL query to insert data.
        data_df (pd.DataFrame): DataFrame containing the data to insert.
    """
    try:
        conn = connect(**conn_params)
        cur = conn.cursor()

        execute_values(cur, insert_query, data_df.to_numpy())

        conn.commit()
    except Error as e:
        logging.error(f"Error inserting data: {e}")
        raise
    finally:
        cur.close()
        conn.close()


def execute_ddl(conn_params: Dict[str, Any], ddl_statement: str) -> None:
    """
    Create, drop or alter the table.

    Args:
        conn_params (dict): Connection parameters for the database.
        ddl_statement (str): SQL query to create, drop or alter the table.
    """
    try:
        conn = connect(**conn_params)
        cur = conn.cursor()

        cur.execute(ddl_statement)
        conn.commit()
    except Error as e:
        logging.error(f"Error altering table: {e}")
        raise
    finally:
        cur.close()
        conn.close()


class DimLocationsQueries:
    """
    Contains SQL queries related to the dim_regions table.
    """

    drop_table_query = """
    DROP TABLE IF EXISTS dim_locations;
    """
    create_table_query = """
    CREATE TABLE dim_locations (
        location_id INTEGER,
        city VARCHAR(255),
        admin_region VARCHAR(255),
        country VARCHAR(255)
    );
    """

    insert_query = """
    INSERT INTO dim_locations (location_id,city,admin_region,country)
    VALUES %s;
    """

    alter_table_query = """
    ALTER TABLE dim_locations
    ADD CONSTRAINT dim_location_pk PRIMARY KEY (location_id);
    """


class DimDevelopersQueries:
    """
    Contains SQL queries related to the dim_developers table.
    """
    drop_table_query = """
    DROP TABLE IF EXISTS dim_developers CASCADE;
    """

    create_table_query = """
    CREATE TABLE dim_developers (
        developer_id INTEGER,
        developer_name VARCHAR(500),
        est_year INTEGER,
        location_id INTEGER
    );
    """

    insert_query = """
    INSERT INTO dim_developers (developer_id, developer_name, est_year, location_id)
    VALUES %s;
    """

    alter_table_query = """
    ALTER TABLE dim_developers
    ADD CONSTRAINT dim_developers_pk PRIMARY KEY (developer_id),
    ADD CONSTRAINT dim_developers_fk_location FOREIGN KEY (location_id) REFERENCES dim_locations(location_id);
    """


class DimGenresQueries:
    """
    Contains SQL queries related to the dim_genres table.
    """

    drop_table_query = """
    DROP TABLE IF EXISTS dim_genres CASCADE;
    """

    create_table_query = """
    CREATE TABLE dim_genres (
        genre_id INTEGER,
        genre_name VARCHAR(255),
        genre_category VARCHAR(255)
    );
    """

    insert_query = """
    INSERT INTO dim_genres (genre_id, genre_name, genre_category)
    VALUES %s;
    """

    alter_table_query = """
    ALTER TABLE dim_genres
    ADD CONSTRAINT dim_genres_pk PRIMARY KEY (genre_id);
    """


class FactGamesQueries:
    """
    Contains SQL queries related to the fact_games table.
    """

    drop_table_query = """
    DROP TABLE IF EXISTS fact_games CASCADE;
    """

    create_table_query = """
    CREATE TABLE fact_games (
        steam_id INTEGER,
        videogame_name VARCHAR(500),
        developer_id INTEGER,
        genre_id INTEGER,
        is_free BOOLEAN,
        price_eur NUMERIC,
        initialprice_eur NUMERIC,
        revenue_estimate_min_eur NUMERIC,
        owners_min INTEGER,
        owners_max INTEGER,
        ccu INTEGER,
        positive INTEGER,
        negative INTEGER,
        total_reviews INTEGER,
        positive_ratio NUMERIC,
        average_forever INTEGER,
        median_forever INTEGER
    );
    """

    insert_query = """
    INSERT INTO fact_games (
        steam_id, videogame_name, developer_id, genre_id, is_free, 
        price_eur, initialprice_eur, revenue_estimate_min_eur, 
        owners_min, owners_max, ccu, positive, negative, 
        total_reviews, positive_ratio, average_forever, median_forever
    ) VALUES %s;
    """

    alter_table_query = """
    ALTER TABLE fact_games
    ADD CONSTRAINT fact_games_pk PRIMARY KEY (steam_id),
    ADD CONSTRAINT fact_games_fk_developer FOREIGN KEY (developer_id) REFERENCES dim_developers(developer_id),
    ADD CONSTRAINT fact_games_fk_genre FOREIGN KEY (genre_id) REFERENCES dim_genres(genre_id);
    """


if __name__ == "__main__":

    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)

    config_file = os.path.join(script_dir, 'config.json')
    dataset_file = os.path.join(script_dir, 'datasets.json')

    try:
        conn_params = read_config_file(config_file)
        datasets = read_config_file(dataset_file)

        logging.info("Dropping existing tables...")
        execute_ddl(conn_params, FactGamesQueries.drop_table_query)
        execute_ddl(conn_params, DimDevelopersQueries.drop_table_query)
        execute_ddl(conn_params, DimLocationsQueries.drop_table_query)
        execute_ddl(conn_params, DimGenresQueries.drop_table_query)

        logging.info("Creating table structures...")
        execute_ddl(conn_params, DimLocationsQueries.create_table_query)
        execute_ddl(conn_params, DimDevelopersQueries.create_table_query)
        execute_ddl(conn_params, DimGenresQueries.create_table_query)
        execute_ddl(conn_params, FactGamesQueries.create_table_query)

        logging.info("Starting bulk data insertion...")
        
        data_dim_locations = read_data_from_file(datasets["dim_locations"])
        insert_data(conn_params, DimLocationsQueries.insert_query, data_dim_locations)

        data_dim_developers = read_data_from_file(datasets["dim_developers"])
        insert_data(conn_params, DimDevelopersQueries.insert_query, data_dim_developers)

        data_dim_genres = read_data_from_file(datasets["dim_genres"])
        insert_data(conn_params, DimGenresQueries.insert_query, data_dim_genres)

        data_fact_games = read_data_from_file(datasets["fact_games"])
        insert_data(conn_params, FactGamesQueries.insert_query, data_fact_games)

        logging.info("Applying integrity constraints (PK and FK)...")
        execute_ddl(conn_params, DimLocationsQueries.alter_table_query)
        execute_ddl(conn_params, DimDevelopersQueries.alter_table_query)
        execute_ddl(conn_params, DimGenresQueries.alter_table_query)
        execute_ddl(conn_params, FactGamesQueries.alter_table_query)

        logging.info("Steam Data Warehouse loading completed successfully.")

    except Exception as e:
        logging.error(f"An unexpected error occurred during the ETL process: {e}")
