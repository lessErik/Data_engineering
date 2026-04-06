import logging
from datetime import datetime, timedelta
from typing import Dict, List
import pandas as pd

import libraries.library_extract as e
import libraries.library_transform as t
from libraries.library_load import (
    DimLocationsQueries,
    DimDevelopersQueries,
    DimGenresQueries,
    FactGamesQueries,
)

from airflow.decorators import dag, task, task_group
from airflow.hooks.postgres_hook import PostgresHook
from airflow.providers.http.sensors.http import HttpSensor

from postgres_upsert_operator import PostgresUpsertOperator

default_args = {
    "owner": "Leššo",
    "retries": 3,
    "retry_delay": timedelta(minutes=3),
}

@dag(
    dag_id="dag_lessoe_games",
    default_args=default_args,
    start_date=datetime(2026, 4, 6),
    schedule_interval="0 0 * * *",
    catchup=False,
)
def etl_games():
    check_api = HttpSensor(
        task_id="check_steamspy_api",
        http_conn_id="steamspy_api",
        endpoint="/api.php?request=all",
        poke_interval=30,
        timeout=300,
        mode="reschedule",
    )
        
    @task_group(group_id="extract")
    def extract() -> Dict[str, str]:

        @task()
        def extract_gameDevelopers(url: str) -> str:
            output_file_path = "extracted_gameDevelopers.csv"

            try:
                html_content = e.fetch_html_content(url)
                table = e.extract_table(html_content)
                e.preview_table(table, num_rows=10)
                e.save_as_csv(table, output_file_path)
                logging.info("File was successfully saved as " + output_file_path)
                return output_file_path
            except Exception as ex:
                logging.error(f"Failed to download file content: {ex}")
                return None

        @task()
        def extract_gameStatistics(url: str):
            output_file_path = 'extracted_gameStatistics.csv'

            try:
                dataset_ref, dataset_csv = url.rsplit('/', 1)
                
                file_content = e.fetch_csv_content(dataset_ref, dataset_csv)
                with open(output_file_path, 'wb') as f:
                    f.write(file_content)
                logging.info(f"File was successfully saved as {output_file_path}")
                return output_file_path
            except Exception as ex:
                logging.error(f"Failed to download file content: {ex}")
                return None
        
        @task()
        def extract_playerActivity(url: str) -> str:
            output_file_path = 'extracted_playerActivity.json'

            try:
                api_content = e.fetch_json_from_api(url)
                e.save_as_json(api_content, output_file_path)
                logging.info(f"File was successfully saved as {output_file_path}")
                return output_file_path
            except Exception as ex:
                logging.error(f"Failed to extract data from API: {ex}")
                return None
        
        urls =  {
            "gameDevelopers": "https://en.wikipedia.org/wiki/List_of_video_game_developers",
            "gameStatistics": "srgiomanhes/steam-games-dataset-2025/steam_games.csv",
            "playerActivity": "https://steamspy.com/api.php?request=all"
        }

        gameDevelopers_data_file = extract_gameDevelopers(urls["gameDevelopers"])

        gameStatistics_data_file = extract_gameStatistics(urls["gameStatistics"])

        playerActivity_data_file = extract_playerActivity(urls["playerActivity"])

        return {
            "gameDevelopers" : gameDevelopers_data_file,
            "gameStatistics" : gameStatistics_data_file,
            "playerActivity" : playerActivity_data_file
        }

    @task_group(group_id="transform")
    def transform(datasets: Dict[str, str]):

        @task()
        def transform_location(input_file_path: str) -> str:

            output_file_path = 'dim_locations.csv'

            try:
                dataframe = t.load_csv_to_dataframe(input_file_path)
                dataframe = t.project_columns(
                    dataframe, ["City", "Administrative division","Country"]
                )
                dataframe = t.deduplicate(dataframe)
                dataframe = t.fill_missing_values(dataframe, "Unknown")
                dataframe = t.add_surrogate_key(dataframe, "location_id")

                dataframe = t.rename_columns(dataframe, {
                    "City": "city",
                    "Administrative division": "admin_region",
                    "Country": "country"
                })

                unknown_row = pd.DataFrame([{
                    "location_id": 0,
                    "city": "Unknown",
                    "admin_region": "Unknown",
                    "country": "Unknown"
                }])
                
                dataframe = pd.concat([unknown_row, dataframe], ignore_index=True)

                dataframe = t.project_columns(
                    dataframe, ["location_id", "city", "admin_region","country"]
                )

                t.save_dataframe_to_csv(dataframe, output_file_path)
                return output_file_path
            except Exception as ex:
                logging.error(f"Failed to process the data: {ex}")
                return None
        @task()
        def transform_developers(input_file_paths: Dict[str,str]) -> str:
            output_file_path = 'dim_developers.csv'
            try:
                developers_path = input_file_paths["developers"]
                dim_location_path = input_file_paths["dim_location"]
                developers = t.load_csv_to_dataframe(developers_path)
                dim_location = t.load_csv_to_dataframe(dim_location_path)

                developers = t.rename_columns(developers, {
                    "City": "city",
                    "Administrative division": "admin_region",
                    "Country": "country"
                })

                dataframe = t.join_dataframes(developers,dim_location,on=["city", "admin_region", "country"],how="left")

                dataframe = t.project_columns(
                    dataframe, ["Developer", "location_id", "Est."]
                )
                dataframe = t.rename_columns(dataframe, {
                    "Developer": "developer_name",
                    "Est.": "est_year"
                })
                
                dataframe = t.add_surrogate_key(dataframe, "developer_id")
                dataframe['location_id'] = pd.to_numeric(dataframe['location_id'], errors='coerce').fillna(0).astype(int)

                dataframe['est_year'] = dataframe['est_year'].str.extract(r'(\d{4})').fillna(0).astype(int)

                dataframe = t.project_columns(
                    dataframe, ["developer_id","developer_name", "est_year","location_id"]
                )

                unknown_row = pd.DataFrame([{
                    "developer_id": 0,
                    "developer_name": "Unknown",
                    "est_year": 0 ,
                    "location_id": 0,
                }])
                
                dataframe = pd.concat([unknown_row, dataframe], ignore_index=True)

                t.save_dataframe_to_csv(dataframe, output_file_path)
                return output_file_path
            except Exception as ex:
                logging.error(f"Failed to process the data: {ex}")
                return None

        @task()
        def transform_genres(input_file_path: str) -> str:

            output_file_path = 'dim_genres.csv'
            
            try:
                raw_data = t.load_csv_to_dataframe(input_file_path)
                dataframe = t.project_columns(raw_data, ["genres"])
                dataframe = t.extract_all_genres_and_categorize(dataframe, "genres")
                dataframe = t.project_columns(dataframe, ["genre_name", "genre_category"])
                dataframe = t.deduplicate(dataframe)
                dataframe = dataframe[dataframe['genre_name'] != 'Unknown']
                
                unknown_row = pd.DataFrame([{
                    "genre_name": "Unknown",
                    "genre_category": "Unknown"
                }])
                
                dataframe = pd.concat([unknown_row, dataframe], ignore_index=True)
                dataframe.insert(0, "genre_id", range(0, len(dataframe)))

                t.save_dataframe_to_csv(dataframe, output_file_path)
                logging.info("dim_genres generation completed successfully.")
                return output_file_path
            except Exception as ex:
                logging.error(f"Failed to process the data: {ex}")
                return None
        @task()
        def fact_games(input_file_paths: Dict[str,str]) -> str:
            developers_path = input_file_paths["dim_developers"]
            genres_path = input_file_paths["dim_genres"]
            gameStatistics_path = input_file_paths["gameStatistics"]
            playerActivity_path = input_file_paths["playerActivity"]
            
            output_file_path = 'fact_games.csv'
            
            try:
                gamesFrom2025 = t.load_csv_to_dataframe(gameStatistics_path)
                top1000gamesToday = t.load_json_to_dataframe(playerActivity_path)
                dim_developers = t.load_csv_to_dataframe(developers_path)
                dim_genres = t.load_csv_to_dataframe(genres_path) 
                
                gamesFrom2025 = t.rename_columns(gamesFrom2025, {"steam_appid": "appid"})
                gamesFrom2025['appid'] = pd.to_numeric(gamesFrom2025['appid'], errors='coerce')
                gamesFrom2025 = t.extract_first_genre(gamesFrom2025, "genres")
                
                top1000gamesToday['appid'] = pd.to_numeric(top1000gamesToday['appid'], errors='coerce')

                dataframe = t.join_dataframes(gamesFrom2025, top1000gamesToday, ['appid'], "inner")

                dataframe = t.create_int_ownerMin_ownerMax(dataframe)
                dataframe = t.set_price_toEur(dataframe)
                dataframe['total_reviews'] = dataframe['positive'] + dataframe['negative']
                dataframe['positive_ratio'] = (dataframe['positive'] / dataframe['total_reviews']).fillna(0).round(2)
                
                dataframe['is_free'] = (dataframe["price_eur"] == 0.0)
                dataframe['revenue_estimate_min_eur'] = (dataframe['owners_min'] * dataframe['price_eur']).round(2)

                dataframe = t.rename_columns(dataframe, {"appid": "steam_id", "name_x": "videogame_name"})
                
                dim_developers = t.rename_columns(dim_developers, {"developer_name": "developer"})
                dataframe = t.join_dataframes(dataframe, dim_developers, ["developer"], "left")
                
                dataframe = t.join_dataframes(dataframe, dim_genres, ["genre_name"], "left")

                dataframe['developer_id'] = pd.to_numeric(dataframe['developer_id'], errors='coerce').fillna(0).astype(int)
                dataframe['genre_id'] = pd.to_numeric(dataframe['genre_id'], errors='coerce').fillna(0).astype(int)

                logging.info("Applying the final table structure...")
                
                final_columns = [
                    "steam_id",
                    "videogame_name",
                    "developer_id",
                    "genre_id",
                    "is_free",
                    "price_eur",
                    "initialprice_eur",
                    "revenue_estimate_min_eur",
                    "owners_min",
                    "owners_max",
                    "ccu",
                    "positive",
                    "negative",
                    "total_reviews",
                    "positive_ratio",
                    "average_forever",
                    "median_forever",
                ]
                
                dataframe = t.project_columns(dataframe, final_columns)
                dataframe = t.sort_rows_by(dataframe, "steam_id")

                t.save_dataframe_to_csv(dataframe, output_file_path)
                logging.info("Fact table generated successfully.")
                return output_file_path
            except Exception as ex:
                logging.error(f"Failed to process the data: {ex}")
                return None


        dim_location = transform_location(datasets["gameDevelopers"])

        dim_developers = transform_developers({
            "developers": datasets["gameDevelopers"],
            "dim_location": dim_location,
        })

        dim_genres = transform_genres(datasets["gameStatistics"])

        fact = fact_games({
            "dim_developers": dim_developers,
            "dim_genres": dim_genres,
            "gameStatistics": datasets["gameStatistics"],
            "playerActivity": datasets["playerActivity"],
        })

        return {
            "dim_locations": dim_location,
            "dim_developers": dim_developers,
            "dim_genres": dim_genres,
            "fact_games": fact,
        }

    @task_group(group_id="load")
    def load(datasets: Dict[str, str]):
        @task()
        def create_tables() -> None:
            hook = PostgresHook(postgres_conn_id="postgres_webik")
            hook.run(DimLocationsQueries.create_table_query)
            hook.run(DimDevelopersQueries.create_table_query)
            hook.run(DimGenresQueries.create_table_query)
            hook.run(FactGamesQueries.create_table_query)
            logging.info("All tables created (if not existed).")

        @task()
        def load_dim_locations(datasets: Dict[str, str]) -> None:
            operator = PostgresUpsertOperator(
                task_id='upsert_locations',
                postgres_conn_id='postgres_webik',
                upsert_query=DimLocationsQueries.upsert_query,
                csv_file_path=datasets["dim_locations"],
            )
            operator.execute({})
            logging.info("dim_locations loaded successfully.")

        @task()
        def load_dim_developers(datasets: Dict[str, str]) -> None:
            operator = PostgresUpsertOperator(
                task_id='upsert_developers',
                postgres_conn_id='postgres_webik',
                upsert_query=DimDevelopersQueries.upsert_query,
                csv_file_path=datasets["dim_developers"],
            )
            operator.execute({})
            logging.info("dim_developers loaded successfully.")

        @task()
        def load_dim_genres(datasets: Dict[str, str]) -> None:
            operator = PostgresUpsertOperator(
                task_id='upsert_genres',
                postgres_conn_id='postgres_webik',
                upsert_query=DimGenresQueries.upsert_query,
                csv_file_path=datasets["dim_genres"],
            )
            operator.execute({})
            logging.info("dim_genres loaded successfully.")

        @task()
        def load_fact_games(datasets: Dict[str, str]) -> None:
            operator = PostgresUpsertOperator(
                task_id='upsert_fact',
                postgres_conn_id='postgres_webik',
                upsert_query=FactGamesQueries.upsert_query,
                csv_file_path=datasets["fact_games"],
            )
            operator.execute({})
            logging.info("fact_games loaded successfully.")

        tables_ready = create_tables()
        locs = load_dim_locations(datasets)
        devs = load_dim_developers(datasets)
        genres = load_dim_genres(datasets)
        games = load_fact_games(datasets)
        
        tables_ready >> [locs, devs, genres] >> games

    @task()
    def cleanup_temp_files() -> None:
        """Delete temporary extracted and transformed files after successful load"""
        import os
        files_to_delete = [
            'extracted_gameDevelopers.csv',
            'extracted_gameStatistics.csv',
            'extracted_playerActivity.json',
            'dim_locations.csv',
            'dim_developers.csv',
            'dim_genres.csv',
            'fact_games.csv'
        ]
        for file in files_to_delete:
            try:
                if os.path.exists(file):
                    os.remove(file)
                    logging.info(f"Deleted temporary file: {file}")
            except Exception as ex:
                logging.warning(f"Could not delete {file}: {ex}")

    extracted = extract()
    check_api >> list(extracted.values())
    transformed = transform(extracted)
    load_task = load(transformed)
    cleanup = cleanup_temp_files()
    
    load_task >> cleanup


etl_games_dag = etl_games()
