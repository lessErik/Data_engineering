import logging
import sys
import ast
import pandas as pd
import os

# Logging configuration
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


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
        dataframe.insert(0, ident_name, range(1, len(dataframe) + 1))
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

if __name__ == "__main__":

    script_dir = os.path.dirname(os.path.abspath(__file__))
    transformation_dir = os.path.dirname(script_dir)
    project_root = os.path.dirname(transformation_dir)
    games_path = os.path.join(project_root, 'extraction', 'data', 'extracted_gameStatistics.csv')
    output_file_path = os.path.join(transformation_dir, 'data', 'dim_genres.csv')
    
    try:
        logging.info("Loading raw data...")
        raw_data = load_csv_to_dataframe(games_path)

        dataframe = project_columns(raw_data, ["genres"])
        
        logging.info("Extracting ALL genres and assigning categories...")
        dataframe = extract_all_genres_and_categorize(dataframe, "genres")
        dataframe = project_columns(dataframe, ["genre_name", "genre_category"])

        logging.info("Deduplicating to create unique dimension records...")
        dataframe = deduplicate(dataframe)
        
        logging.info("Adding 'Unknown' record for missing genres...")
        
        dataframe = dataframe[dataframe['genre_name'] != 'Unknown']
        
        unknown_row = pd.DataFrame([{
            "genre_name": "Unknown",
            "genre_category": "Unknown"
        }])
        
        dataframe = pd.concat([unknown_row, dataframe], ignore_index=True)

        logging.info("Adding surrogate key (genre_id)...")
        dataframe.insert(0, "genre_id", range(0, len(dataframe)))

        save_dataframe_to_csv(dataframe, output_file_path)
        logging.info("dim_genres generation completed successfully.")

    except Exception as e:
        logging.error(f"Failed to process the data: {e}")
