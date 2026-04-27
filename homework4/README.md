# PROV-O Provenance Document for Steam Games ETL Pipeline

This homework creates a provenance document describing the ETL workflow from homework 2 and the RDF Data Cube creation from homework 3, using terms from the W3C PROV-O ontology.

The document captures:

- The source datasets used (Wikipedia game developers list, Kaggle Steam Games dataset, SteamSpy API)
- The ETL pipeline orchestrated by Apache Airflow (homework 2)
- The intermediate dimension and fact tables produced
- The RDF Data Cube creation script (homework 3)
- The agents involved: Erik Leššo, MFF UK, Apache Airflow, Wikipedia, Kaggle, SteamSpy

The provenance document uses qualified terms including `prov:qualifiedUsage` and `prov:qualifiedAssociation` with typed `prov:Role` instances.

The ontology prefix used throughout is:

- `https://lesso18862460cuni.com/~lessoe/ontology#`

## System Requirements

- Python 3.11+
- Python packages: `rdflib`

### Python dependencies

```txt
rdflib
```

## Installation Instructions

### 0. Clone the Repository

```cmd
git clone https://gitlab.mff.cuni.cz/teaching/ndbi046/2025-26/erik-lesso.git
```

### 1. Open the homework folder

```cmd
cd erik-lesso\homework4
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv ..\..\.venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
& "..\..\.venv\Scripts\Activate.ps1"
```

If you already have an active virtual environment, you can skip this step.

### 3. Install dependencies

```cmd
pip install rdflib
```

### 4. Generate the provenance document

```cmd
python prov_etl_datacube.py output.trig
```

This creates the RDF provenance document `output.trig` serialized as TriG.

If you want a different output path:

```cmd
python prov_etl_datacube.py my_prov.trig
```

## Script Files

### `prov_etl_datacube.py`

This script builds an RDF graph using `rdflib` and serializes it as a TriG file.

The graph is constructed by four helper functions:

- `create_entities()` — declares all `prov:Entity` instances: the two source datasets (`DatasetPlayerActivity`,`DatasetSteamGames`), one web (`WebGameDevelopers`), the four database tables produced by the ETL pipeline (`DimLocations`, `DimDevelopers`, `DimGenres`, `FactGames`), and the final `DataCube`
- `create_agents()` — declares all `prov:Agent` instances: `ErikLesso` (Person), `MFF_UK` (Organization), `ApacheAirflow` (SoftwareAgent), `Wikipedia`, `Kaggle`, and `Steamspy` (Organizations)
- `create_usages()` — declares `prov:Usage` instances for each entity used by each activity, including `prov:atTime` timestamps derived from homework 2 (`start_date` in `dag_taskflow_games.py`) and homework 3 (`DCTERMS.issued` / `DCTERMS.modified` in `create_cube.py`)
- `create_associations()` — declares `prov:Association` instances with typed `prov:Role` resources (`ETLOrchestrator`, `DataEngineer`)
- `create_activities()` — declares two `prov:Activity` instances:
  - `ApacheAirflowActivity` — the ETL pipeline from homework 2, with `prov:qualifiedUsage` for all three source datasets and `prov:qualifiedAssociation` with Apache Airflow
  - `DataCubeCreationActivity` — the cube creation from homework 3, with `prov:qualifiedUsage` for all four dimension/fact tables and `prov:qualifiedAssociation` with ErikLesso; linked to the ETL activity via `prov:wasInformedBy`

Input:

- None

Output:

- A valid RDF TriG file at the path provided as a command-line argument (e.g. `output.trig`)

### AI Tools Used

During the development of this project, the **Gemini 3 Pro** model was used.

**Documentation:**
I used AI to help with documentation, where the assistance was focused on specification sections.

**Critical reflection:**
During development, I encountered challenges when creating a documentation section - Script files, which required adding missing information by myself. This highlighted the importance of being specific and iterative when working with AI.
