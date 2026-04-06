import logging
import sys
import json
import pandas as pd
import os
import ast
import csv
import logging
import json
import sys

# Logging configuration
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

HEADERS = {
    "User-Agent": "ndbi046-class02/1.0 (contact: eriklesso11@gmail.com)",
    "Accept-Language": "cs,en;q=0.8",
}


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

def extract_all_genres_and_categorize(dataframe: pd.DataFrame, genre_col: str) -> pd.DataFrame:
    """
    Extracts all genres from stringified lists, expands them into rows, and assigns categories.

    Args:
        dataframe (pd.DataFrame): DataFrame containing the genre column.
        genre_col (str): Name of the column containing genre lists as stringified lists.

    Returns:
        pd.DataFrame: Exploded DataFrame with 'genre_name' and 'genre_category' columns.

    Raises:
        Exception: If extracting or categorizing genres fails.
    """
    try:
        def parse_genre_list(genre_string):
            try:
                g_list = ast.literal_eval(genre_string)
                if isinstance(g_list, list) and len(g_list) > 0:
                    return g_list
            except:
                pass
            return ["Unknown"]

        dataframe['genre_list'] = dataframe[genre_col].apply(parse_genre_list)

        exploded_df = dataframe.explode('genre_list')
        
        exploded_df = exploded_df.rename(columns={'genre_list': 'genre_name'})

        category_map = {
            "Action": "Core Gaming",
            "Adventure": "Core Gaming",
            "RPG": "Core Gaming",
            "Strategy": "Core Gaming",
            "Casual": "Casual & Family",
            "Indie": "Independent",
            "Simulation": "Specialty",
            "Racing": "Specialty",
            "Sports": "Specialty",
            "Massively Multiplayer": "Online/MMO",
            "Free To Play": "Meta / Tags",
            "Early Access": "Meta / Tags",
            "Design & Illustration": "Software & Utilities",
            "Photo Editing": "Software & Utilities",
            "Utilities": "Software & Utilities",
            "Video Production": "Software & Utilities",
            "Game Development": "Software & Utilities",
            "Animation & Modeling": "Software & Utilities",
            "Audio Production": "Software & Utilities",
            "Software Training": "Software & Utilities",
            "Web Publishing": "Software & Utilities",
            "Education": "Software & Utilities",
            "Accounting": "Software & Utilities",
            "Violent": "Mature Content",
            "Gore": "Mature Content",
            "Sexual Content": "Mature Content",
            "Nudity": "Mature Content",
            "Movie": "Video & Media",
            "Documentary": "Video & Media",
            "Episodic": "Video & Media",
            "Short": "Video & Media",
            "Tutorial": "Video & Media",
            "360 Video": "Video & Media",
            "Unknown": "Unknown"
        }

        exploded_df['genre_category'] = exploded_df['genre_name'].map(category_map).fillna("Other")
        
        return exploded_df

    except Exception as e:
        logging.error(f"Error extracting and categorizing all genres: {e}")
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
        dataframe = pd.read_csv(file_path)
        return dataframe
    except Exception as e:
        logging.error(f"Error loading CSV file: {e}")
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


def fill_missing_values(dataframe: pd.DataFrame, fill_value: str = "Unknown") -> pd.DataFrame:
    """
    Fills missing or empty values in a DataFrame with a specified value.

    Args:
        dataframe (pd.DataFrame): DataFrame to fill.
        fill_value (str): Value to fill missing entries with. Defaults to "Unknown".

    Returns:
        pd.DataFrame: DataFrame with filled missing values.

    Raises:
        Exception: If filling values fails.
    """
    try:
        dataframe = dataframe.fillna(fill_value)
        dataframe = dataframe.replace('', fill_value)
        return dataframe
    except Exception as e:
        logging.error(f"Error filling missing values: {e}")
        raise