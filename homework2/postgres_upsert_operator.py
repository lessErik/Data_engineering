import logging
from typing import Optional

import pandas as pd
from airflow.models import BaseOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook
from psycopg2.extras import execute_values


class PostgresUpsertOperator(BaseOperator):
    """
    Custom operator for upserting CSV data into PostgreSQL.
    
    Reads a CSV file and performs an UPSERT operation (INSERT ... ON CONFLICT ...)
    into a PostgreSQL table using the psycopg2 execute_values function.
    
    :param postgres_conn_id: Airflow connection ID for PostgreSQL
    :param upsert_query: The UPSERT SQL query (should use %s placeholders)
    :param csv_file_path: Path to the CSV file to upsert
    :param task_id: Unique task identifier
    """
    
    ui_color = '#e8f4f8'
    template_fields = ['csv_file_path']
    
    def __init__(
        self,
        postgres_conn_id: str,
        upsert_query: str,
        csv_file_path: str,
        **kwargs
    ):
        super().__init__(**kwargs)
        self.postgres_conn_id = postgres_conn_id
        self.upsert_query = upsert_query
        self.csv_file_path = csv_file_path
    
    def execute(self, context) -> Optional[str]:
        """
        Execute the UPSERT operation.
        
        Reads CSV file, connects to PostgreSQL, and performs batch upsert
        using execute_values for efficiency.
        
        :param context: Airflow task context
        :return: CSV file path on success
        """
        try:
            hook = PostgresHook(postgres_conn_id=self.postgres_conn_id)
            
            df = pd.read_csv(self.csv_file_path, dtype=str).fillna("")
            rows = [tuple(row) for row in df.itertuples(index=False)]
            
            if rows:
                conn = hook.get_conn()
                cur = conn.cursor()
                execute_values(cur, self.upsert_query, rows)
                conn.commit()
                cur.close()
                logging.info(f"Successfully upserted {len(rows)} rows from {self.csv_file_path}")
            else:
                logging.warning(f"No rows found in {self.csv_file_path}")
            
            return self.csv_file_path
            
        except Exception as ex:
            logging.error(f"Failed to upsert data from {self.csv_file_path}: {ex}")
            raise
