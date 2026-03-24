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

    


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    transformation_dir = os.path.dirname(script_dir)
    project_root = os.path.dirname(transformation_dir)

    developers_path = os.path.join(project_root, 'extraction', 'data', 'extracted_gameDevelopers.csv')
    
    dim_location_path = os.path.join(transformation_dir, 'data', 'dim_locations.csv')
    
    output_file_path = os.path.join(transformation_dir, 'data', 'dim_developers.csv')
    try:
        developers = load_csv_to_dataframe(developers_path)
        dim_location = load_csv_to_dataframe(dim_location_path)

        developers = rename_columns(developers, {
            "City": "city",
            "Administrative division": "admin_region",
            "Country": "country"
        })

        dataframe = join_dataframes(developers,dim_location,on=["city", "admin_region", "country"],how="left")

        dataframe = project_columns(
            dataframe, ["Developer", "location_id", "Est."]
        )
        dataframe = rename_columns(dataframe, {
            "Developer": "developer_name",
            "Est.": "est_year"
        })
        
        dataframe = add_surrogate_key(dataframe, "developer_id")
        dataframe['location_id'] = pd.to_numeric(dataframe['location_id'], errors='coerce').fillna(0).astype(int)

        dataframe['est_year'] = dataframe['est_year'].str.extract(r'(\d{4})').fillna(0).astype(int)

        dataframe = project_columns(
            dataframe, ["developer_id","developer_name", "est_year","location_id"]
        )

        unknown_row = pd.DataFrame([{
            "developer_id": 0,
            "developer_name": "Unknown",
            "est_year": 0 ,
            "location_id": 0,
        }])
        
        dataframe = pd.concat([unknown_row, dataframe], ignore_index=True)

        save_dataframe_to_csv(dataframe, output_file_path)
    except Exception as e:
        logging.error(f"Failed to process the data: {e}")
