# Homework 5: DCAT Data Catalog Description

This homework contains a Python script that generates a DCAT description of a data catalog in Turtle format and a second Python script that executes SPARQL queries over the generated catalog.

## System Requirements

- Windows, Linux, or macOS
- Python 3.10 or newer
- Python package `rdflib`

## Structure

```
erik-lesso/
├── homework5/
│   ├── create_dcat_doc.py       # Script to generate DCAT catalog in Turtle format
│   ├── execute_sparql_queries.py  # Script to query the generated catalog
│   ├── README.md                  # This file
│   └── LICENSE                    # MIT License
│
```

## Installation Instructions

### 0. Clone the Repository

```cmd
git clone https://gitlab.mff.cuni.cz/teaching/ndbi046/2025-26/erik-lesso.git
```

### 1. Open the homework folder

```cmd
cd erik-lesso\homework5
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
& ".venv\Scripts\Activate.ps1"
```

If you already have an active virtual environment, you can skip this step.

### 3. Install dependencies

```cmd
pip install rdflib
```

### 4. Run the scripts

**Generate the DCAT catalog:**

```cmd
python create_dcat_doc.py output.ttl
```

This creates a Turtle file (`output.ttl`) with the DCAT description of the Steam games dataset.

**Execute SPARQL queries:**

```cmd
python execute_sparql_queries.py output.ttl
```

This queries the generated catalog and displays the results for distributions and provenance metadata.

## Script Files

### `create_dcat_doc.py`

Purpose:
Generates a DCAT catalog description for the Steam games analytics dataset and its two distributions.

### Namespace
All RDF resources in this catalog use the namespace prefix `lessoe:` with the base URI:
```
https://lesso18862460cuni.com/~lessoe/
```
Example resource: `lessoe:steamGamesAnalyticsDataset`

Metadata summary used in the script:

### Technical Metadata Properties (5 properties)

| Property | Number of uses | Used on |
| --- | ---: | --- |
| `dcat:accessURL` | 2 | `steamGamesAnalyticsCSV`, `steamGamesAnalyticsTTL` |
| `dcat:downloadURL` | 2 | `steamGamesAnalyticsCSV`, `steamGamesAnalyticsTTL` |
| `dcat:mediaType` | 2 | `steamGamesAnalyticsCSV`, `steamGamesAnalyticsTTL` |
| `dcat:byteSize` | 2 | `steamGamesAnalyticsCSV`, `steamGamesAnalyticsTTL` |
| `dcterms:format` | 2 | `steamGamesAnalyticsCSV`, `steamGamesAnalyticsTTL` |

### Provenance Metadata Properties (6 properties)

| Property | Number of uses | Used on |
| --- | ---: | --- |
| `dcterms:publisher` | 2 | `dataCatalog`, `steamGamesAnalyticsDataset` |
| `dcterms:creator` | 1 | `steamGamesAnalyticsDataset` |
| `dcterms:issued` | 1 | `steamGamesAnalyticsDataset` |
| `dcterms:modified` | 1 | `steamGamesAnalyticsDataset` |
| `dcat:contactPoint` | 1 | `steamGamesAnalyticsDataset` |
| `prov:qualifiedAttribution` | 1 | `steamGamesAnalyticsDataset` |

### Domain Metadata Properties (6 properties)

| Property | Number of uses | Used on |
| --- | ---: | --- |
| `dcterms:title` | 8 | `dataCatalog`, `steamGamesAnalyticsDataset`, `steamGamesAnalyticsCSV`, `steamGamesAnalyticsTTL` |
| `dcterms:description` | 6 | `dataCatalog`, `steamGamesAnalyticsDataset`, `steamGamesAnalyticsCSV`, `steamGamesAnalyticsTTL` |
| `dcterms:language` | 1 | `steamGamesAnalyticsDataset` |
| `dcat:keyword` | 3 | `steamGamesAnalyticsDataset` |
| `dcterms:spatial` | 1 | `steamGamesAnalyticsDataset` |
| `dcat:theme` | 3 | `steamGamesAnalyticsDataset` |

### Business Metadata Properties (3 properties)

| Property | Number of uses | Used on |
| --- | ---: | --- |
| `dcterms:accrualPeriodicity` | 1 | `steamGamesAnalyticsDataset` |
| `dcterms:accessRights` | 1 | `steamGamesAnalyticsDataset` |
| `dcterms:license` | 1 | `steamGamesAnalyticsDataset` |

### Keywords used for the dataset (3)

- `steam`
- `video games`
- `concurrent users`

### Themes used for the dataset (3)

- EUROVOC `c_e2de1ffd` (`electronic game`)
- EUROVOC `c_34242feb` (`online game`)
- EUROVOC `c_d6e5f3ab` (`digital content`)

### Distributions in the Catalog

The script creates two distributions for the Steam games analytics dataset:

- **steamGamesAnalyticsCSV**: CSV format distribution containing the games analytics data in tabular format
- **steamGamesAnalyticsTTL**: Turtle (TTL) format distribution containing the RDF representation of the dataset

Each distribution includes technical metadata (access URLs, download URLs, media types, file size, and format information).

### Input
- Command-line argument with the output Turtle file path

### Output
- **Turtle file** (RDF/TTL format) containing the complete DCAT catalog description
- The file includes:
  - 1 Catalog resource (`lessoe:dataCatalog`)
  - 1 Dataset resource (`lessoe:steamGamesAnalyticsDataset`) with metadata in all 4 categories
  - 2 Distribution resources (`lessoe:steamGamesAnalyticsCSV`, `lessoe:steamGamesAnalyticsTTL`) with technical metadata
  - 1 Publisher organization (`lessoe:Publisher`)
  - 1 Creator person (`lessoe:ErikLesso`)
- File is serialized in Turtle format (W3C standard for RDF)
- Example: `output.ttl`

Example usage:

```bash
python create_dcat_doc.py output.ttl
```

### `execute_sparql_queries.py`

Purpose:
Loads the generated Turtle catalog and executes two SPARQL queries over it.

Queries executed:

**Query 1: Dataset Distributions**
- Returns all distributions of the dataset along with their English titles, file formats, IANA media types, and download URLs
- Useful for discovering how the dataset can be accessed and in what formats

**Query 2: Dataset Provenance**
- Returns the dataset creator, issuance date, modification date, and contact email
- Useful for understanding the dataset's maintenance and authorship information

### Input
- Command-line argument with the path to the Turtle catalog file

### Output
- Printed query results in the terminal

Example usage:

```bash
python execute_sparql_queries.py output.ttl
```


## AI Tools Used

During the development of this project, the **Gemini 3 Pro** model was used.

**Documentation:**
I used AI to help with documentation, where the assistance was focused on specification sections.

**Explaining** 
The AI was used to explain me some major topics from practicals.

**Critical reflection:**
During development, I encountered challenges when creating a documentation section - Script files, which required adding missing information by myself. This highlighted the importance of being specific and iterative when working with AI.
