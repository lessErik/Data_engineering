import logging
import sys
import json
import pandas as pd
import os
import ast
# Logging configuration
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def load_json_to_dataframe(file_path: str) -> pd.DataFrame:
    """
    Loads JSON data from a file into a pandas DataFrame.

    Args:
        file_path (str): Path to the JSON file.

    Returns:
        pd.DataFrame: DataFrame containing the JSON data.

    Raises:
        Exception: If loading the JSON data fails.
    """
    with open(file_path, "r",encoding="utf-8") as file:
        json_data = json.load(file)

    try:
        dataframe = pd.DataFrame.from_dict(json_data, orient='index')
        return dataframe
    except Exception as e:
        logging.error(f"Error loading JSON data into DataFrame: {e}")
        raise


def load_csv_to_dataframe(file_path: str) -> pd.DataFrame:
    """
    Loads data from a CSV file into a pandas DataFrame.

    Args:
        file_path (str): Path to the CSV file.

    Returns:
        pd.DataFrame: Data in the form of a pandas DataFrame.

    Raises:
        Exception: If loading the file fails.
    """
    try:
        dataframe = pd.read_csv(file_path,encoding="utf-8")
        return dataframe
    except Exception as e:
        logging.error(f"Error loading CSV file: {e}")
        raise

def join_dataframes(
    leftDataframe: pd.DataFrame, rightDataframe: pd.DataFrame, on: list, how: str
) -> pd.DataFrame:
    """
    Joins two pandas DataFrames based on specified columns and method.

    Args:
        odpady (pd.DataFrame): DataFrame representing waste data.
        obyvatele (pd.DataFrame): DataFrame representing population data.
        on (list): List of column names to join on.
        how (str): Method of join ('inner', 'outer', 'left', 'right').

    Returns:
        pd.DataFrame: Merged DataFrame.

    Raises:
        Exception: If joining data fails.
    """
    try:
        merged_df = pd.merge(leftDataframe, rightDataframe, on=on, how=how)
        return merged_df
    except Exception as e:
        logging.error(f"Error joining data: {e}")
        raise

def add_surrogate_key(dataframe: pd.DataFrame, ident_name: str) -> pd.DataFrame:
    """
    Adds a surrogate key to a pandas DataFrame.

    Args:
        dataframe (pd.DataFrame): DataFrame to which the key should be added.
        ident_name (str): Name of the column for the surrogate key.

    Returns:
        pd.DataFrame: DataFrame with the added surrogate key.

    Raises:
        Exception: If adding the key fails.
    """
    try:
        dataframe[ident_name] = range(1, len(dataframe) + 1)
        return dataframe
    except Exception as e:
        logging.error(f"Error adding surrogate key: {e}")
        raise


def project_columns(dataframe: pd.DataFrame, columns: list) -> pd.DataFrame:
    """
    Projects columns in a pandas DataFrame.

    Args:
        dataframe (pd.DataFrame): DataFrame from which columns should be selected.
        columns (list): List of column names to keep.

    Returns:
        pd.DataFrame: DataFrame with selected columns.

    Raises:
        Exception: If projecting columns fails.
    """
    try:
        return dataframe[columns]
    except Exception as e:
        logging.error(f"Error projecting columns: {e}")
        raise


def rename_columns(dataframe: pd.DataFrame, column_names: dict) -> pd.DataFrame:
    """
    Renames columns in a pandas DataFrame.

    Args:
        dataframe (pd.DataFrame): DataFrame to be renamed.
        column_names (dict): Dictionary where keys are original column names and values are new names.

    Returns:
        pd.DataFrame: DataFrame with renamed columns.

    Raises:
        Exception: If renaming columns fails.
    """
    try:
        return dataframe.rename(columns=column_names, copy=False)
    except Exception as e:
        logging.error(f"Error renaming columns: {e}")
        raise


def save_dataframe_to_csv(dataframe: pd.DataFrame, file_path: str) -> None:
    """
    Saves a pandas DataFrame to a CSV file.

    Args:
        dataframe (pd.DataFrame): DataFrame to be saved.
        file_path (str): Path to the output CSV file.

    Raises:
        Exception: If saving the DataFrame to a CSV file fails.
    """
    try:
        dataframe.to_csv(file_path, index=False)
        logging.info(f"Result has been saved to the file: {file_path}")
    except Exception as e:
        logging.error(f"Failed to save the result to CSV file: {e}")
        raise

def deduplicate(dataframe: pd.DataFrame) -> pd.DataFrame:
    """
    Removes duplicate rows from a pandas DataFrame.

    Args:
        dataframe (pd.DataFrame): DataFrame from which duplicates should be removed.

    Returns:
        pd.DataFrame: DataFrame with duplicates removed and index reset.

    Raises:
        Exception: If deduplication fails.
    """
    try:
        return dataframe.drop_duplicates().reset_index(drop=True)
    except Exception as e:
        logging.error(f"Error deduplicating rows: {e}")
        raise

def join_dataframes(
    leftDataframe: pd.DataFrame, rightDataframe: pd.DataFrame, on: list, how: str
) -> pd.DataFrame:
    """
    Joins two pandas DataFrames based on specified columns and method.

    Args:
        leftDataframe (pd.DataFrame): DataFrame representing first one.
        rightDataframe (pd.DataFrame): DataFrame representing second one.
        on (list): List of column names to join on.
        how (str): Method of join ('inner', 'outer', 'left', 'right').

    Returns:
        pd.DataFrame: Merged DataFrame.

    Raises:
        Exception: If joining data fails.
    """
    try:
        merged_df = pd.merge(leftDataframe, rightDataframe, on=on, how=how)
        return merged_df
    except Exception as e:
        logging.error(f"Error joining data: {e}")
        raise

def create_int_ownerMin_ownerMax(dataframe: pd.DataFrame) -> pd.DataFrame:
    """
    Parses owner range strings and creates separate min/max columns.

    Args:
        dataframe (pd.DataFrame): DataFrame containing 'owners' column with range strings (e.g., "10000 .. 50000").

    Returns:
        pd.DataFrame: DataFrame with 'owners_min' and 'owners_max' columns added as integers.

    Raises:
        Exception: If parsing or conversion fails.
    """
    try:
        dataframe['owners_clean'] = dataframe['owners'].str.replace(',', '', regex=False)
        
        dataframe[['owners_min', 'owners_max']] = dataframe['owners_clean'].str.split(' .. ', expand=True)

        dataframe['owners_min'] = pd.to_numeric(dataframe['owners_min'], errors='coerce').fillna(0).astype(int)
        dataframe['owners_max'] = pd.to_numeric(dataframe['owners_max'], errors='coerce').fillna(0).astype(int)

        return dataframe
    except Exception as e:
        logging.error(f"Error creating owner min/max columns: {e}")
        raise

def extract_first_genre(dataframe: pd.DataFrame, column_name: str) -> pd.DataFrame:
    """
    Extracts the first genre from the genre list and prepares it for joining with the dimension.

    Args:
        dataframe (pd.DataFrame): DataFrame containing the genre column.
        column_name (str): Name of the column containing genre lists (as stringified lists).

    Returns:
        pd.DataFrame: DataFrame with new 'genre_name' column containing the first genre.

    Raises:
        Exception: If extraction fails.
    """
    
    def get_first(val):
        try:
            parsed = ast.literal_eval(val)
            if isinstance(parsed, list) and len(parsed) > 0:
                return parsed[0]
        except:
            pass
        if isinstance(val, str) and val.strip():
            return val.split(',')[0].strip().strip("'").strip('"')
        return "Unknown"

    try:
        dataframe['genre_name'] = dataframe[column_name].apply(get_first)
        return dataframe
    except Exception as e:
        logging.error(f"Error extracting first genre: {e}")
        raise


def set_price_toEur(dataframe: pd.DataFrame) -> pd.DataFrame:
    """
    Converts prices from USD cents to EUR and creates derived columns.

    Args:
        dataframe (pd.DataFrame): DataFrame containing 'price', 'initialprice', and 'categories' columns.

    Returns:
        pd.DataFrame: DataFrame with 'price_eur', 'initialprice_eur', and 'is_singleplayer' columns added.

    Raises:
        Exception: If conversion fails.
    """
    try:
        dataframe['price'] = pd.to_numeric(dataframe['price'], errors='coerce').fillna(0)
        dataframe['initialprice'] = pd.to_numeric(dataframe['initialprice'], errors='coerce').fillna(0)

        KURZ_USD_EUR = 0.92
        dataframe['price_eur'] = ((dataframe['price'] / 100) * KURZ_USD_EUR).round(2)
        dataframe['initialprice_eur'] = ((dataframe['initialprice'] / 100) * KURZ_USD_EUR).round(2)
        
        dataframe['is_singleplayer'] = dataframe['categories'].str.contains('Single-player', case=False, na=False)

        return dataframe
    except Exception as e:
        logging.error(f"Error converting prices to EUR: {e}")
        raise
def sort_rows_by(dataframe: pd.DataFrame, column: str) -> pd.DataFrame:
    """
    Sorts a pandas DataFrame by a specified column in ascending order.

    Args:
        dataframe (pd.DataFrame): DataFrame to be sorted.
        column (str): Name of the column to sort by.

    Returns:
        pd.DataFrame: Sorted DataFrame.

    Raises:
        Exception: If sorting fails.
    """
    try:
        dataframe = dataframe.sort_values(by=column, ascending=True)
        return dataframe
    except Exception as e:
        logging.error(f"Error sorting rows: {e}")
        raise

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    transformation_dir = os.path.dirname(script_dir)
    project_root = os.path.dirname(transformation_dir)

    gameStatistics_path = os.path.join(project_root, 'extraction', 'data', 'extracted_gameStatistics.csv')
    playerActivity_path = os.path.join(project_root, 'extraction', 'data', 'extracted_playerActivity.json')
    
    developers_path = os.path.join(transformation_dir, 'data', 'dim_developers.csv')
    genres_path = os.path.join(transformation_dir, 'data', 'dim_genres.csv') 
    
    output_file_path = os.path.join(transformation_dir, 'data', 'fact_games.csv')
    
    try:
        logging.info("Loading source data and dimensions...")
        gamesFrom2025 = load_csv_to_dataframe(gameStatistics_path)
        top1000gamesToday = load_json_to_dataframe(playerActivity_path)
        dim_developers = load_csv_to_dataframe(developers_path)
        dim_genres = load_csv_to_dataframe(genres_path) 

        logging.info("Preparing primary tables...")
        
        gamesFrom2025 = rename_columns(gamesFrom2025, {"steam_appid": "appid"})
        gamesFrom2025['appid'] = pd.to_numeric(gamesFrom2025['appid'], errors='coerce')
        gamesFrom2025 = extract_first_genre(gamesFrom2025, "genres")
        
        top1000gamesToday['appid'] = pd.to_numeric(top1000gamesToday['appid'], errors='coerce')

        logging.info("Joining facts into a single table...")
        dataframe = join_dataframes(gamesFrom2025, top1000gamesToday, ['appid'], "inner")

        logging.info("Applying transformations and calculations...")
        dataframe = create_int_ownerMin_ownerMax(dataframe)
        dataframe = set_price_toEur(dataframe)
        dataframe['total_reviews'] = dataframe['positive'] + dataframe['negative']
        dataframe['positive_ratio'] = (dataframe['positive'] / dataframe['total_reviews']).fillna(0).round(2)
        
        dataframe['is_free'] = (dataframe["price_eur"] == 0.0)
        logging.info("Calculating estimated minimum revenue...")
        dataframe['revenue_estimate_min_eur'] = (dataframe['owners_min'] * dataframe['price_eur']).round(2)

        dataframe = rename_columns(dataframe, {"appid": "steam_id", "name_x": "videogame_name"})

        logging.info("Linking facts with dimensions (Developers, Genres)...")
        
        dim_developers = rename_columns(dim_developers, {"developer_name": "developer"})
        dataframe = join_dataframes(dataframe, dim_developers, ["developer"], "left")
        
        dataframe = join_dataframes(dataframe, dim_genres, ["genre_name"], "left")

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
        
        dataframe = project_columns(dataframe, final_columns)
        dataframe = sort_rows_by(dataframe, "steam_id")

        save_dataframe_to_csv(dataframe, output_file_path)
        logging.info("Fact table generated successfully.")

    except Exception as e:
        logging.error(f"Failed to process the data: {e}")
