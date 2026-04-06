from typing import List,Dict, Any
import os
import requests
import csv
import logging
import os
import sys
import json
from typing import Dict, Any
import kagglehub
from lxml import html

HEADERS = {
    "User-Agent": "ndbi046-class02/1.0 (contact: eriklesso11@gmail.com)",
    "Accept-Language": "cs,en;q=0.8",
}

def read_config_file(config_file: str) -> Dict[str, Any]:
    """
    Read url data parameters from a JSON file.
    """
    try:
        with open(config_file, "r", encoding="utf-8") as file:
            config = json.load(file)
    except FileNotFoundError:
        logging.error(f"Config file '{config_file}' not found.")
        raise
    except Exception as e:
        logging.error(f"An error occurred while reading config file: {e}")
        raise
    return config

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

def fetch_html_content(url: str) -> html.HtmlElement:
    """
    Fetch HTML content from a URL.

    Args:
        url (str): The URL to fetch HTML content from.

    Returns:
        html.HtmlElement: The parsed HTML content.

    Raises:
        requests.exceptions.RequestException: If an error occurs while fetching the URL.
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        html_content: bytes = response.content
        return html.fromstring(html_content)
    except requests.exceptions.RequestException as e:
        logging.error(f"Error fetching URL: {e}")
        raise


def extract_table(tree: html.HtmlElement) -> List[List[str]]:
    """
    Extract table data from HTML content.

    Args:
        tree (html.HtmlElement): The parsed HTML content.

    Returns:
        List[List[str]]: The extracted table data as a list of lists.

    Raises:
        IndexError: If an index error occurs while extracting table data.
    """
    try:
        tables = tree.xpath("//table")
        rows = tables[4].xpath(".//tr")
        table_data = []
        for row in rows:
            data = [
                td.text_content().strip().replace("\n", ", ")
                for td in row.xpath(".//th | .//td")
            ]
            table_data.append(data)
        return table_data
    except IndexError as e:
        logging.error(f"IndexError: {e}")
        raise

def preview_table(table: List[List[str]], num_rows: int = 10) -> None:
    """
    Preview the content of a table.

    Args:
        table (List[List[str]]): The table data as a list of lists.
        num_rows (int, optional): Number of rows to preview. Defaults to 10.

    Raises:
        Exception: If an unexpected error occurs while previewing the table.
    """
    try:
        logging.info(f"Preview of the first {num_rows} rows of the table:")
        for row in table[:num_rows]:
            logging.info(row)
    except Exception as e:
        logging.error(f"An unexpected error occurred while previewing the table: {e}")


def save_as_csv(data: List[List[str]], filename: str) -> None:
    """
    Save table data as CSV.

    Args:
        data (List[List[str]]): The table data as a list of lists.
        filename (str): The name of the CSV file to save.

    Raises:
        Exception: If an unexpected error occurs while saving the data to CSV.
    """
    try:
        with open(filename, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)
            for row in data:
                writer.writerow(row)
    except Exception as e:
        logging.error(f"An unexpected error occurred: {e}")
        raise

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

