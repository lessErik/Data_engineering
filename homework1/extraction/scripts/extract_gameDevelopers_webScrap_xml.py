import csv
import logging
import json
import sys
from typing import List,Dict, Any
import os
import requests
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


if __name__ == "__main__":

    script_dir = os.path.dirname(os.path.abspath(__file__))
    extraction_dir = os.path.dirname(script_dir)
    
    urls_file_path = os.path.join(extraction_dir, 'urls.json')
    output_file_path = os.path.join(extraction_dir, 'data', 'extracted_gameDevelopers.csv')

    try:
        urls_config = read_config_file(urls_file_path)
        url = urls_config["gameDevelopers"]
        
        html_content = fetch_html_content(url)
        table = extract_table(html_content)
        preview_table(table, num_rows=10)
        save_as_csv(table, output_file_path)
        logging.info("File was successfully saved as " + output_file_path)
    except Exception as e:
        logging.error(f"Failed to download file content: {e}")
