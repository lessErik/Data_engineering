# RDF Data Cube for Steam Games

This homework builds an RDF Data Cube on top of the data warehouse from the previous assignment. I used the `fact_games` table as the source and created a cube with two dimensions:

- `is_free`
- `genre`

and one measure:

- `concurrent_users` (used as total concurrent users after aggregation)

The project also contains a validation script based on RDF Data Cube integrity constraints, so the generated cube can be checked for well-formedness. I use a custom base URL prefix for my own ontology and resources:

- ontology prefix: `https://lesso18862460cuni.com/~lessoe/ontology#`
- resource prefix: `https://lesso18862460cuni.com/~lessoe/resource/`

## System Requirements

- Python 3.11+
- Internet access to connect to `webik.ms.mff.cuni.cz`
- Valid PostgreSQL credentials for database `ndbi046`
- Python packages from `requirements.txt`

### Python dependencies

```txt
pandas
sqlalchemy
psycopg2-binary
rdflib
```

## Installation Instructions

### 0. Clone the Repository

Clone the repository from GitLab MFF UK to your local environment:

```cmd
git clone https://gitlab.mff.cuni.cz/teaching/ndbi046/2025-26/erik-lesso.git
```

### 1. Open the homework folder

```cmd
cd erik-lesso\homework3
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
pip install -r requirements.txt
```

### 4. Fill in database configuration

Edit `db_config.json` and add your PostgreSQL credentials:

```json
{
	"user": "your_username",
	"password": "your_password",
	"host": "webik.ms.mff.cuni.cz",
	"port": 5432,
	"database": "ndbi046"
}
```

### 5. Export the source dataset from PostgreSQL

```cmd
python .\implementation\export_from_db.py
```

This creates `dataset.csv`.

If needed, it is also possible to provide a custom output file path:

```cmd
python .\implementation\export_from_db.py .\my_export.csv
```

### 6. Generate the RDF Data Cube

```cmd
python .\implementation\create_cube.py .\dataset.csv .\output.ttl
```

This creates the final Turtle file `output.ttl`.

`output.ttl` is the final RDF Data Cube serialized in Turtle format. It contains the cube structure, concept schemes, concepts, dataset metadata, observations, and the slice for the selected subset of observations.

### 7. Validate the generated cube

```cmd
python .\validation\check-well-formed.py .\output.ttl
```

If everything is correct, the script should finish with:

```txt
INFO: PASSED
```

## Script Files

### `implementation/export_from_db.py`

This script connects to PostgreSQL, reads data from the warehouse, and exports the selected columns into a CSV file.

The export is done with an SQL query over the data warehouse. The main source is the `fact_games` table, and it is joined with dimension tables so the exported data comes from the warehouse structure created in homework 2.

The query joins these tables:

- `fact_games`
- `dim_genres`
- `dim_developers`
- `dim_locations`

Current exported columns:

- `steam_id`
- `genre_id`
- `genre_name`
- `is_free`
- `ccu`

Input:

- `db_config.json`
- PostgreSQL database on `webik.ms.mff.cuni.cz`

The script uses the SQL query defined directly in [implementation/export_from_db.py](implementation/export_from_db.py) and saves the result of this join into a flat CSV file.

Output:

- `dataset.csv` by default, or a custom CSV path if provided as a command-line argument

### `implementation/create_cube.py`

This script reads the exported CSV file and creates an RDF Data Cube in Turtle format.

What it does:

- In [prepare_cube_data()](implementation/create_cube.py), the script first groups the raw CSV rows by the selected cube dimensions, `is_free`, `genre_name`, and `genre_id`, and sums the `ccu` values. This makes the observations unique and avoids duplicate combinations of dimensions.
- In [create_concept_schemes()](implementation/create_cube.py), it creates the SKOS concept schemes that act as code lists for the dimensions. In my case, there is one scheme for free status and one scheme for genres.
- In [create_concepts()](implementation/create_cube.py), it creates the individual SKOS concepts for the actual dimension values from the data. So this is where values like `true`, `false`, or specific genres are turned into reusable RDF resources with labels.
- In [create_dimensions()](implementation/create_cube.py), it defines the cube dimensions themselves. In [create_measures()](implementation/create_cube.py), it defines the numeric measure `concurrent_users`, which is interpreted in the final cube as total concurrent users for each dimension combination. In [create_structure()](implementation/create_cube.py), it puts these pieces together into a `qb:DataStructureDefinition` and also adds the slice key and SDMX unit attribute.
- In [create_dataset()](implementation/create_cube.py), it creates the main `qb:DataSet` resource and adds metadata such as title, publisher, dates, license, and the unit of measure.
- In [create_observations()](implementation/create_cube.py), it creates one RDF observation for each aggregated row and connects it to the dataset, dimension values, and measured value.
- In [create_slice()](implementation/create_cube.py), it creates a `qb:Slice` for the subset of free games. The slice stores the fixed value of the `is_free` dimension and links all matching observations.
- The script also uses SDMX concepts to make the cube a bit more interoperable. The measure is linked to `sdmx-measure:obsValue`, and the dataset includes `sdmx-attribute:unitMeasure` to describe what kind of value is being measured.

Input:

- `dataset.csv`

Output:

- `output.ttl` - the final Turtle serialization of the RDF Data Cube

Usage:

```cmd
python .\implementation\create_cube.py .\dataset.csv .\output.ttl
```

## Data Model

I picked `is_free` and `genre` as dimensions because they are simple, easy to explain, and they create a cube that is still meaningful for analysis. `is_free` splits the games into free and paid titles, while `genre` gives another angle that makes the observations more interesting than just a single binary category.

For the measure, I used `concurrent_users`, because it is numeric and works naturally as an observed value in the cube. Since the input is aggregated by `is_free` and `genre`, the value in the final cube represents the total concurrent users for each combination of these dimensions.

## Slice

In this homework I implemented one `qb:Slice` for free games.

The idea is simple: one dimension is fixed, and the rest can still vary. In my case, the fixed dimension is `is_free = true`, so the slice contains only observations for free games. Inside this slice, the genre is still different from one observation to another.

I create the slice structure in [create_structure()](implementation/create_cube.py) using a `qb:SliceKey`, and then I create the actual slice in [create_slice()](implementation/create_cube.py). The slice is connected to the dataset, it stores the fixed value of the `is_free` dimension, and it links all matching observations with `qb:observation`.

So in practice, this slice can be read as: "show me only the part of the cube for free games, while still keeping the genre dimension inside that subset."

### `validation/check-well-formed.py`

This script validates the generated RDF cube using RDF Data Cube integrity constraints from the practical class. The script is based on the course material prepared by Pavel Koupil, so credit goes to him for the validation template.

It checks things like:

- whether every observation belongs to a dataset
- whether dimensions and measures are declared correctly
- whether slices are defined correctly
- whether there are no duplicate observations

Input:

- `output.ttl`

Output:

- validation result printed to terminal

Usage:

```cmd
python .\validation\check-well-formed.py .\output.ttl
```

## Input and Output Files

### Input files

- `db_config.json` - database connection settings
- `dataset.csv` - exported tabular data used as input for the cube generator

### Output files

- `dataset.csv` - CSV export from PostgreSQL
- `output.ttl` - generated RDF Data Cube in Turtle format


### AI Tools Used

During the development of this project, the **Gemini 3 Pro** model was used.

**Documentation:**
I used AI to help with documentation, where the assistance was focused on specification sections.

**Code generation:**
AI helped me generate the `slugify()` method implementation and refine the overall code structure.

**Critical reflection:**
During development, I encountered challenges when creating a documentation section - Script files, which required multiple prompts and iterations to get right. This highlighted the importance of being specific and iterative when working with AI for complex architectural decisions.
