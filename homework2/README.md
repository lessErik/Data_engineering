# ETL Workflow in Apache Airflow

## System Requirements

- **Docker** and **Docker Compose** installed
- PostgreSQL credentials: `webik.ms.mff.cuni.cz:5432` / `ndbi046`
- Kaggle account (for Steam games dataset download)
- Internet access (Wikipedia, SteamSpy API)

### Python dependencies (auto-installed in Docker):
```
apache-airflow-providers-postgres
apache-airflow-providers-http
pandas
psycopg2-binary
kagglehub
lxml
requests
openpyxl
pytz
```

**Note:** `apache-airflow` is included in the Docker base image (`apache/airflow:2.8.3`), not in requirements.txt.

---

## Installation and Setup (Docker Compose)

### Prerequisites

- **Docker** and **Docker Compose** installed
- **Kaggle account** with API token (for dataset download)
- Credentials for PostgreSQL: `webik.ms.mff.cuni.cz:5432` / `ndbi046`

### Step-by-Step Setup

#### 0. Clone the Repository

Clone the repository from GitLab MFF UK to your local environment:

```cmd
git clone https://gitlab.mff.cuni.cz/teaching/ndbi046/2025-26/erik-lesso.git
cd erik-lesso
cd homework2
```

#### 1. Prepare Directory Structure

Navigate to the `homework2/` folder and create required directories:

```cmd
mkdir dags logs plugins config
```

#### 2. Create Environment File

Create `.env` file with Airflow UID:

```cmd
echo AIRFLOW_UID=50000 > .env
```

#### 3. Place DAG File

Copy the DAG file to the `dags/` folder:

```cmd
copy dag_taskflow_games.py dags\dag_taskflow_games.py
```

#### 4. Copy Libraries Folder

The `libraries/` folder must be inside the `dags/` folder so Python can import it:

```cmd
xcopy libraries dags\libraries /E /I
```

#### 5. Place Custom Operator

Copy the custom operator to the `plugins/` folder:

```cmd
copy postgres_upsert_operator.py plugins\postgres_upsert_operator.py
```

Airflow automatically discovers operators in the `plugins/` folder.

**Result:** You should have:
```
homework2/
├── dags/
│   ├── dag_taskflow_games.py
│   └── libraries/
│       ├── library_extract.py
│       ├── library_transform.py
│       └── library_load.py
├── plugins/
│   ├── __init__.py
│   └── postgres_upsert_operator.py
├── logs/
├── config/
├── docker-compose.yaml
├── Dockerfile
├── requirements.txt
│── README.md
│── LICENSE
└── .env
```

#### 6. Initialize Airflow Database

Run the Airflow init service (same for both shells):

```
docker compose up airflow-init
```

**Wait until it completes** — this sets up PostgreSQL database for Airflow metadata.

#### 7. Start Airflow Services

Build and start all services (background mode):

```
docker compose up --build -d
```

**What this does:**
- Builds custom image from `Dockerfile` with all dependencies from `requirements.txt`
- Starts: PostgreSQL, Airflow Webserver, Airflow Scheduler, Airflow Triggerer

#### 8. Access Airflow Web UI

Open browser and go to: **http://localhost:8080/home**

**Default credentials:**
- Username: `airflow`
- Password: `airflow`

### Configuration in Airflow UI

#### Step A: Configure PostgreSQL Connection

1. Go to **Admin → Connections**
2. Click **+ Create new connection**
3. Fill in:
   - **Conn Id:** `postgres_webik`
   - **Conn Type:** `Postgres`
   - **Host:** `webik.ms.mff.cuni.cz`
   - **Port:** `5432`
   - **Database:** `ndbi046`
   - **Login:** `<your_username>`
   - **Password:** `<your_password>`
4. Click **Save**

#### Step B: Configure SteamSpy API Connection

1. Go to **Admin → Connections**
2. Click **+ Create new connection**
3. Fill in:
   - **Conn Id:** `steamspy_api`
   - **Conn Type:** `HTTP`
   - **Host:** `https://steamspy.com`
4. Click **Save**

#### Step C: Configure Kaggle Credentials

Add to `.env` file (in homework2/ folder):

```
KAGGLE_USERNAME=your_username
KAGGLE_KEY=your_api_key
```

Replace `your_username` and `your_api_key` with your details from [Kaggle Account Settings](https://www.kaggle.com/settings/account).

### Running the DAG

1. In Airflow UI, go to **DAGs** section
2. Find `dag_lessoe_games` in the list
3. Click the toggle on the left to **enable** it
4. Click **Trigger DAG** (play button)
5. Watch the execution:
   - Click on the DAG name to see **Graph View** (pipeline visualization)
   - Each task will show status: Scheduled → Queued → Running → Success/Failed

### Viewing Logs

If a task fails:
1. Click on the failed task in Graph View
2. Go to **Logs** tab to see error details

### Stopping Airflow

When you're done:

```
docker compose down
```

This stops all containers but **preserves data** in PostgreSQL volume.

To **remove everything** (including data):

```
docker compose down -v
```

5. **Start Airflow** and enable the DAG `dag_lessoe_games` in the UI.

---

## Script Description

### `dag_taskflow_games.py`

Main DAG file implementing the full ETL pipeline using Apache Airflow **TaskFlow API** (`@dag`, `@task`, `@task_group` decorators).

**DAG ID:** `dag_lessoe_games`  
**Schedule:** daily at midnight (`0 0 * * *`)  
**Start date:** 2026-04-06  
**Catchup:** disabled

#### Pipeline structure

```mermaid
graph TD
    SENSOR["check_steamspy_api"]
    
    subgraph EXTRACT["EXTRACT"]
        E1["extract_gameDevelopers"]
        E2["extract_gameStatistics"]
        E3["extract_playerActivity"]
    end

    subgraph TRANSFORM["TRANSFORM"]
        T1["transform_location"]
        T2["transform_developers"]
        T3["transform_genres"]
        T4["fact_games"]
        
        T1 --> T2
        T2 --> T4
        T3 --> T4
    end

    subgraph LOAD["LOAD"]
        L1["create_tables"]
        L2["load_dim_locations"]
        L3["load_dim_developers"]
        L4["load_dim_genres"]
        L5["load_fact_games"]
        
        L1 --> L2
        L1 --> L3
        L1 --> L4
        L2 --> L5
        L3 --> L5
        L4 --> L5
    end

    CLEANUP["cleanup_temp_files"]

    SENSOR --> EXTRACT
    
    E1 --> T1
    E1 --> T2
    E2 --> T3
    E1 --> T4
    E2 --> T4
    E3 --> T4
    
    T1 --> L2
    T2 --> L3
    T3 --> L4
    T4 --> L5
    T4 --> L1

    L5 --> CLEANUP

    style SENSOR fill:#ffffff,stroke:#000000,stroke-width:2px,color:#000000
    style EXTRACT fill:#e8e8e8,stroke:#000000,stroke-width:2px,color:#000000
    style TRANSFORM fill:#e8e8e8,stroke:#000000,stroke-width:2px,color:#000000
    style LOAD fill:#e8e8e8,stroke:#000000,stroke-width:2px,color:#000000
    style CLEANUP fill:#ffffff,stroke:#000000,stroke-width:2px,color:#000000
    style E1 fill:#ffffff,stroke:#666666,color:#000000
    style E2 fill:#ffffff,stroke:#666666,color:#000000
    style E3 fill:#ffffff,stroke:#666666,color:#000000
    style T1 fill:#ffffff,stroke:#666666,color:#000000
    style T2 fill:#ffffff,stroke:#666666,color:#000000
    style T3 fill:#ffffff,stroke:#666666,color:#000000
    style T4 fill:#ffffff,stroke:#666666,color:#000000
    style L1 fill:#ffffff,stroke:#666666,color:#000000
    style L2 fill:#ffffff,stroke:#666666,color:#000000
    style L3 fill:#ffffff,stroke:#666666,color:#000000
    style L4 fill:#ffffff,stroke:#666666,color:#000000
    style L5 fill:#ffffff,stroke:#666666,color:#000000
```

#### Data sources

| Task | Source | Format | Method |
|---|---|---|---|
| `extract_gameDevelopers` | [Wikipedia — List of video game developers](https://en.wikipedia.org/wiki/List_of_video_game_developers) | HTML table → CSV | Web Scraping (lxml) |
| `extract_gameStatistics` | [Kaggle — Steam Games Dataset 2025](https://www.kaggle.com/datasets/srgiomanhes/steam-games-dataset-2025) | CSV | kagglehub API |
| `extract_playerActivity` | [SteamSpy API](https://steamspy.com/api.php?request=all) | JSON | REST API (requests) |

---

#### Key Components

**Sensor:**
- `check_steamspy_api` (HttpSensor): Verifies SteamSpy API availability before extract phase runs
  - Pokes with 30-second interval, 300-second timeout
  - Reschedule mode (releases worker if not ready)
  - Blocks entire pipeline until API responds

**Task Groups:**
1. **EXTRACT** (`@task_group`)
   - 3 independent `@task`s running in parallel:
     - `extract_gameDevelopers`: scrapes Wikipedia HTML → CSV
     - `extract_gameStatistics`: downloads Kaggle dataset → CSV
     - `extract_playerActivity`: calls SteamSpy API → JSON
   - Returns dict with 3 file paths via XCom

2. **TRANSFORM** (`@task_group`)
   - 4 sequential/dependent `@task`s:
     - `transform_location`: source → dim_locations.csv
     - `transform_developers`: joins with locations → dim_developers.csv
     - `transform_genres`: source → dim_genres.csv
     - `fact_games`: joins all dims + facts → fact_games.csv
   - Returns dict with 4 file paths via XCom

3. **LOAD** (`@task_group`)
   - 5 dependent `@task`s and custom operators:
     - `create_tables` (@task): executes CREATE TABLE IF NOT EXISTS for all 4 tables
     - `load_dim_locations`, `load_dim_developers`, `load_dim_genres`: load dimensions in parallel using **PostgresUpsertOperator** (custom operator)
     - `load_fact_games`: waits for all dims, then loads fact table using **PostgresUpsertOperator**
   - PostgresUpsertOperator handles: CSV read → PostgresHook → batch UPSERT via psycopg2.execute_values

4. **CLEANUP** (`@task`)
   - `cleanup_temp_files`: runs after LOAD completes
   - Deletes all temporary CSV/JSON files: extracted_gameDevelopers.csv, extracted_gameStatistics.csv, extracted_playerActivity.json, dim_locations.csv, dim_developers.csv, dim_genres.csv, fact_games.csv
   - Prevents accumulation of temporary files in Airflow working directory
   - Best practice: temporary data is only needed during pipeline execution, not after success

**XCom (Cross-Communication):**
- TaskFlow API automatically handles XCom via `return` values and function parameters
- Extract returns: `{"gameDevelopers": path, "gameStatistics": path, "playerActivity": path}`
- Transform returns: `{"dim_locations": path, "dim_developers": path, "dim_genres": path, "fact_games": path}`
- Load receives entire datasets dict and uses bracket notation: `datasets["dim_locations"]`
- No manual `ti.xcom_push/pull` needed — all automatic

**Helper Functions:**
- `_get_hook()`: Returns PostgresHook connection to database
- `_upsert(insert_query, file_path)`: Reads CSV, converts to tuples, executes bulk INSERT with ON CONFLICT

**Custom Operator — PostgresUpsertOperator:**
- **Location:** `plugins/postgres_upsert_operator.py`
- **Purpose:** Custom BaseOperator for CSV-to-database UPSERT operations
- **Why custom operator?**
  - Eliminates code duplication: UPSERT logic used 4 times (dim_locations, dim_developers, dim_genres, fact_games)
  - Reusable across multiple DAGs
  - Clear separation of concerns: UPSERT logic is encapsulated, not scattered in @task functions
  - Professional Airflow pattern: Custom operators demonstrate deep understanding of framework
  
- **Implementation:**
  - Inherits from `BaseOperator`
  - Parameters: `postgres_conn_id`, `upsert_query`, `csv_file_path`
  - `template_fields = ['csv_file_path']` — enables Airflow to resolve XComArg references to actual file paths
  - `execute()` method: reads CSV → PostgresHook → batch UPSERT via psycopg2.execute_values
  
- **Used in LOAD group:**
  - Each load task instantiates PostgresUpsertOperator with appropriate query and file path
  - Replaces the need for separate _upsert() helper and multiple @task function wrappers

#### Database schema

| Table | Primary key | Constraint | Description |
|---|---|---|---|
| `dim_locations` | `location_id` | ON CONFLICT → DO NOTHING | Cities / countries of game developers |
| `dim_developers` | `developer_id` | ON CONFLICT → DO NOTHING, FK to dim_locations | Game studio names with founding year and location |
| `dim_genres` | `genre_id` | ON CONFLICT → DO NOTHING | Game genre names and categories |
| `fact_games` | `steam_id` | ON CONFLICT → DO UPDATE SET | Steam game statistics (CCU, reviews, owners, prices) |

#### Idempotent incremental loading via UPSERT

This pipeline implements a safe, repeatable loading strategy using `INSERT ... ON CONFLICT`:

- **Dimension tables** (`dim_locations`, `dim_developers`, `dim_genres`): New records appended; existing records skipped (ON CONFLICT DO NOTHING)
  - All historical data preserved
  - Each developer/genre/location stored only once
  
- **Fact table** (`fact_games`): Existing games updated with latest metrics (ON CONFLICT DO UPDATE SET)
  - Refreshes CCU, positive/negative reviews, owner counts on each run
  - Ensures real-time accuracy

- **Never truncates**: Data is only appended or updated, never dropped or deleted

- **Safe to rerun**: Executing the same run multiple times produces identical database state; duplicates are handled automatically

---

### `libraries/library_extract.py`

Helper functions for data extraction: HTTP requests, HTML table scraping, Kaggle CSV download, JSON API calls, file saving.

### `libraries/library_transform.py`

Helper functions for data transformation: load/save CSV, join, deduplicate, rename columns, surrogate keys, genre extraction, price conversion, etc.

### `libraries/library_load.py`

SQL query classes for each table: `DimLocationsQueries`, `DimDevelopersQueries`, `DimGenresQueries`, `FactGamesQueries`. Each class contains `create_table_query` and `upsert_query`.

---

### `plugins/postgres_upsert_operator.py`

**Custom Airflow Operator** for CSV-to-PostgreSQL UPSERT operations.

**Features:**
- Custom BaseOperator subclass
- Reads CSV file from disk
- Performs batch INSERT with ON CONFLICT handling using psycopg2.execute_values
- Uses `template_fields = ['csv_file_path']` to resolve XComArg references from upstream tasks

**Parameters:**
- `postgres_conn_id`: Connection ID for PostgreSQL (e.g., `postgres_webik`)
- `upsert_query`: SQL query string with %s placeholders (e.g., `INSERT INTO ... ON CONFLICT ...`)
- `csv_file_path`: Path to CSV file (can be a string or XComArg from upstream task)

**Usage in DAG:**
```python
load_locations = PostgresUpsertOperator(
    task_id='load_dim_locations',
    postgres_conn_id='postgres_webik',
    upsert_query=DimLocationsQueries.upsert_query,
    csv_file_path=datasets["dim_locations"],
)
```


### AI Tools Used

During the development of this project, the **Gemini 3 Pro** model was used.

**Documentation:**
I used AI to help with documentation, where the assistance was focused on the pipeline structure and code specification sections.

**Debugging:**
AI was utilized for debugging during deployment on Apache Airflow, particularly when resolving issues with task execution and DAG parsing.

**Code generation:**
AI helped me generate the `cleanup_temp_files` task implementation and refine the overall code structure.

**Critical reflection:**
During development, I encountered challenges when designing the pipeline structure, which required multiple prompts and iterations to get right. This highlighted the importance of being specific and iterative when working with AI for complex architectural decisions.

