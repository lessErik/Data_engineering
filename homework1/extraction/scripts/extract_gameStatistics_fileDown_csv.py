import csv
import logging
import os
import sys
import json
from typing import Dict, Any
import kagglehub

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

def read_config_file(config_file: str) -> Dict[str, Any]:
    """
    Read url data parameters from a JSON file.

    Args:
        config_file (str): Path to the JSON url file.

    Returns:
        dict: Dictionary containing urls of data to be extracted.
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

def fetch_csv_content(dataset_ref: str, filename: str) -> bytes:
    """
    Fetch CSV content from a Kaggle dataset using kagglehub.

    Args:
        dataset_ref (str): The Kaggle dataset reference (e.g., "srgiomanhes/steam-games-dataset-2025").
        filename (str): The CSV filename within the dataset.

    Returns:
        bytes: The content of the CSV file as bytes.
    """
    try:
        path = kagglehub.dataset_download(dataset_ref)
        logging.info(f"Path to dataset files: {path}")
        filepath = os.path.join(path, filename)
        with open(filepath, "rb") as f:
            return f.read()
    except Exception as e:
        logging.error(f"Error downloading dataset from Kaggle: {e}")
        raise

def save_as_csv(data: bytes, filename: str) -> None:
    """
    Save CSV content to a file.

    Args:
        data (bytes): The content of the CSV file as bytes.
        filename (str): The path to save the CSV file.

    Raises:
        Exception: If an error occurs while saving the data as a CSV file.
    """
    try:
        with open(filename, "wb") as f:
            f.write(data)
    except Exception as e:
        logging.error(f"Error saving data as CSV file: {e}")
        raise


if __name__ == "__main__":

    script_dir = os.path.dirname(os.path.abspath(__file__))
    extraction_dir = os.path.dirname(script_dir)
    
    urls_file_path = os.path.join(extraction_dir, 'urls.json')
    output_file_path = os.path.join(extraction_dir, 'data', 'extracted_gameStatistics.csv')

    try:
        urls_config = read_config_file(urls_file_path)
            
        kaggle_path_string = urls_config["gameStatistics"]
        
        dataset_ref, dataset_csv = kaggle_path_string.rsplit('/', 1)
        
        file_content = fetch_csv_content(dataset_ref, dataset_csv)
        save_as_csv(file_content, output_file_path)
        logging.info(f"File was successfully saved as {output_file_path}")
    except Exception as e:
        logging.error(f"Failed to download file content: {e}")
