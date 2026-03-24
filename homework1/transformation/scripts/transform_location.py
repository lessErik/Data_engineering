import logging
import sys
import os
import pandas as pd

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

    


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    transformation_dir = os.path.dirname(script_dir)
    project_root = os.path.dirname(transformation_dir)

    input_file_path = os.path.join(project_root, 'extraction', 'data', 'extracted_gameDevelopers.csv')
    
    output_file_path = os.path.join(transformation_dir, 'data', 'dim_locations.csv')
    try:
        dataframe = load_csv_to_dataframe(input_file_path)
        dataframe = project_columns(
            dataframe, ["City", "Administrative division","Country"]
        )
        dataframe = deduplicate(dataframe)
        dataframe = fill_missing_values(dataframe, "Unknown")
        dataframe = add_surrogate_key(dataframe, "location_id")

        dataframe = rename_columns(dataframe, {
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

        dataframe = project_columns(
            dataframe, ["location_id", "city", "admin_region","country"]
        )

        save_dataframe_to_csv(dataframe, output_file_path)
    except Exception as e:
        logging.error(f"Failed to process the data: {e}")
