class DimLocationsQueries:
    create_table_query = """
    CREATE TABLE IF NOT EXISTS dim_locations (
        location_id INTEGER PRIMARY KEY,
        city        VARCHAR(255),
        admin_region VARCHAR(255),
        country     VARCHAR(255)
    );
    """

    upsert_query = """
    INSERT INTO dim_locations (location_id, city, admin_region, country)
    VALUES %s
    ON CONFLICT (location_id) DO NOTHING;
    """


class DimDevelopersQueries:
    create_table_query = """
    CREATE TABLE IF NOT EXISTS dim_developers (
        developer_id   INTEGER PRIMARY KEY,
        developer_name VARCHAR(500),
        est_year       INTEGER,
        location_id    INTEGER REFERENCES dim_locations(location_id)
    );
    """

    upsert_query = """
    INSERT INTO dim_developers (developer_id, developer_name, est_year, location_id)
    VALUES %s
    ON CONFLICT (developer_id) DO NOTHING;
    """


class DimGenresQueries:
    create_table_query = """
    CREATE TABLE IF NOT EXISTS dim_genres (
        genre_id       INTEGER PRIMARY KEY,
        genre_name     VARCHAR(255),
        genre_category VARCHAR(255)
    );
    """

    upsert_query = """
    INSERT INTO dim_genres (genre_id, genre_name, genre_category)
    VALUES %s
    ON CONFLICT (genre_id) DO NOTHING;
    """


class FactGamesQueries:
    create_table_query = """
    CREATE TABLE IF NOT EXISTS fact_games (
        steam_id                 INTEGER PRIMARY KEY,
        videogame_name           VARCHAR(500),
        developer_id             INTEGER REFERENCES dim_developers(developer_id),
        genre_id                 INTEGER REFERENCES dim_genres(genre_id),
        is_free                  BOOLEAN,
        price_eur                NUMERIC,
        initialprice_eur         NUMERIC,
        revenue_estimate_min_eur NUMERIC,
        owners_min               INTEGER,
        owners_max               INTEGER,
        ccu                      INTEGER,
        positive                 INTEGER,
        negative                 INTEGER,
        total_reviews            INTEGER,
        positive_ratio           NUMERIC,
        average_forever          INTEGER,
        median_forever           INTEGER
    );
    """

    upsert_query = """
    INSERT INTO fact_games (
        steam_id, videogame_name, developer_id, genre_id,
        is_free, price_eur, initialprice_eur, revenue_estimate_min_eur,
        owners_min, owners_max, ccu, positive, negative,
        total_reviews, positive_ratio, average_forever, median_forever
    )
    VALUES %s
    ON CONFLICT (steam_id) DO UPDATE SET
        ccu                      = EXCLUDED.ccu,
        positive                 = EXCLUDED.positive,
        negative                 = EXCLUDED.negative,
        total_reviews            = EXCLUDED.total_reviews,
        positive_ratio           = EXCLUDED.positive_ratio,
        owners_min               = EXCLUDED.owners_min,
        owners_max               = EXCLUDED.owners_max,
        average_forever          = EXCLUDED.average_forever,
        median_forever           = EXCLUDED.median_forever;
    """
