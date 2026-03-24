import json
import logging
import requests
import os
from typing import Dict, Any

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

def fetch_json_from_api(url: str) -> dict:
    """
    Fetch JSON data from a REST API endpoint.

    Args:
        url (str): The API endpoint URL to call.

    Returns:
        dict: The parsed JSON data as a Python dictionary.

    Raises:
        requests.exceptions.RequestException: If an error occurs during the API call.
    """
    try:
        logging.info(f"Calling API: {url}")
        response = requests.get(url)
        response.raise_for_status() 
        return response.json()
    except requests.exceptions.RequestException as e:
        logging.error(f"Error fetching data from API: {e}")
        raise

def save_as_json(data: dict, filename: str) -> None:
    """
    Save dictionary data to a JSON file.

    Args:
        data (dict): The data to save.
        filename (str): The path to save the JSON file.

    Raises:
        Exception: If an error occurs while saving the file.
    """
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except Exception as e:
        logging.error(f"Error saving data as JSON file: {e}")
        raise

if __name__ == "__main__":

    script_dir = os.path.dirname(os.path.abspath(__file__))
    extraction_dir = os.path.dirname(script_dir)
    
    urls_file_path = os.path.join(extraction_dir, 'urls.json')
    output_file_path = os.path.join(extraction_dir, 'data', 'extracted_playerActivity.json')

    try:

        urls_config = read_config_file(urls_file_path)

        api_url = urls_config["playerActivity"]
        
        api_content = fetch_json_from_api(api_url)
        save_as_json(api_content, output_file_path)
        
        logging.info(f"File was successfully saved as {output_file_path}")

    except Exception as e:
        logging.error(f"Failed to extract data from API: {e}")