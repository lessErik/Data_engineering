#!/usr/bin/env python3

import json
import pandas as pd
from sqlalchemy import create_engine
import logging
import sys

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s") 

CONFIG_FILE = "db_config.json"


def load_db_config(config_file: str) -> dict:
    """
    Load database connection details from a JSON file.

    Args:
        config_file (str): Path to the JSON configuration file.

    Returns:
        dict: Database connection configuration.
    """
    try:
        with open(config_file, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception as e:
        logging.error(f"Error loading database configuration: {e}")
        return {}

def fetch_data_to_csv(engine_url: str, sql_query: str, output_file: str) -> None:
    """
    Fetch data from a SQL database using SQLAlchemy engine and save it as a CSV file.

    Args:
        engine_url (str): The SQLAlchemy engine URL.
        sql_query (str): The SQL query to execute.
        output_file (str): The path to the output CSV file.
    """
    try:
        engine = create_engine(engine_url)

        df = pd.read_sql_query(sql_query, engine)

        df.to_csv(output_file, index=False)
        
        engine.dispose()
    except Exception as e:
        logging.error(f"Error fetching data to CSV: {e}")

def main(output_file: str = "dataset.csv") -> None:
    """
    Main function to fetch data from the database and save it as a CSV file.
    """
    try:
        db_config = load_db_config(CONFIG_FILE)

        db_user = db_config.get("user", "")
        db_password = db_config.get("password", "")
        db_host = db_config.get("host", "")
        db_port = db_config.get("port", 5432)
        db_name = db_config.get("database", "")

        engine_url = (
            f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
        )

        sql_query = '''
            SELECT
                f.steam_id,
                g.genre_id,
                g.genre_name,
                f.is_free,
                f.ccu
            FROM public.fact_games AS f
            JOIN public.dim_genres AS g
                ON f.genre_id = g.genre_id
            JOIN public.dim_developers AS d
                ON f.developer_id = d.developer_id
            JOIN public.dim_locations AS l
                ON d.location_id = l.location_id
        '''

        fetch_data_to_csv(engine_url, sql_query, output_file)
    except Exception as e:
        logging.error(f"Error in main function: {e}")

if __name__ == "__main__":
    output_file = sys.argv[1] if len(sys.argv) > 1 else "dataset.csv"
    main(output_file)
