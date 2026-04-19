#!/usr/bin/env python3

import re
import unicodedata
import pandas as pd
from rdflib import Graph, BNode, Literal, Namespace, URIRef
from rdflib.namespace import RDF, QB, XSD, DCTERMS, OWL, SKOS
import logging
import sys

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

NS = Namespace("https://lesso18862460cuni.com/~lessoe/ontology#")
NSR = Namespace("https://lesso18862460cuni.com/~lessoe/resource/")
RDFS = Namespace("http://www.w3.org/2000/01/rdf-schema#")
SDMX_MEASURE = Namespace("http://purl.org/linked-data/sdmx/2009/measure#")
SDMX_ATTRIBUTE = Namespace("http://purl.org/linked-data/sdmx/2009/attribute#")
QUDT_UNIT = Namespace("http://qudt.org/vocab/unit/")



def slugify(value: str) -> str:
    value = str(value).strip().lower()
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    value = value.replace("/", "-")
    value = re.sub(r"[^a-z0-9-]+", "-", value)
    value = re.sub(r"-+", "-", value).strip("-")
    return value

def load_csv_file_as_dataframe(file_path: str) -> pd.DataFrame:
    """
    Load a CSV file as a pandas DataFrame.

    Args:
        file_path (str): The file path of the CSV file.

    Returns:
        pd.DataFrame: The pandas DataFrame containing the data from the CSV file.
    """
    try:
        result = pd.read_csv(file_path, low_memory=False, dtype=str)
        logging.info("CSV file loaded successfully.")
        return result
    except Exception as e:
        logging.error(f"Error loading CSV file: {e}")
        return None


def prepare_cube_data(data: pd.DataFrame) -> pd.DataFrame:
    try:
        prepared = data.copy()
        prepared["is_free"] = prepared["is_free"].astype(str).str.strip()
        prepared["genre_name"] = prepared["genre_name"].astype(str).str.strip()
        prepared["ccu"] = pd.to_numeric(prepared["ccu"], errors="coerce").fillna(0).astype(int)

        prepared = (
            prepared.groupby(["is_free", "genre_name", "genre_id"], as_index=False)["ccu"]
            .sum()
            .rename(columns={"ccu": "ccu"})
        )

        logging.info("Cube input data prepared successfully.")
        return prepared
    except Exception as e:
        logging.error(f"Error preparing cube data: {e}")
        return data

def as_data_cube(data: pd.DataFrame) -> Graph:
    """
    Convert a pandas DataFrame to an RDF Data Cube.

    Args:
        data: The pandas DataFrame containing the data.

    Returns:
        Graph: The RDF Graph representing the Data Cube.
    """
    try:
        data = prepare_cube_data(data)
        result = Graph()

        result.bind("lessoe", NS)
        result.bind("lessoe-r", NSR)
        result.bind("rdf", RDF)
        result.bind("rdfs", RDFS)
        result.bind("xsd", XSD)
        result.bind("owl", OWL)
        result.bind("qb", QB)
        result.bind("skos", SKOS)
        result.bind("dcterms", DCTERMS)
        result.bind("sdmx-measure", SDMX_MEASURE)
        result.bind("sdmx-attribute", SDMX_ATTRIBUTE)
        result.bind("qudt-unit", QUDT_UNIT)

        create_concept_schemes(result)
        create_concept_classes(result)
        create_concepts(result, data)
        dimensions = create_dimensions(result)
        measures = create_measures(result)
        structure = create_structure(result, dimensions, measures)
        dataset = create_dataset(result, structure)
        observations = create_observations(result, dataset, data)
        create_slice(result, dataset, structure, data, observations)

        logging.info("Data Cube creation successful.")
        return result
    except Exception as e:
        logging.error(f"Error creating Data Cube: {e}")
        return None

def create_concept_schemes(collector: Graph) -> None:
    try:
        free_status_scheme = NSR.freeStatusScheme
        collector.add((free_status_scheme, RDF.type, SKOS.ConceptScheme))
        collector.add((free_status_scheme, RDFS.label, Literal("Stav spoplatnenia", lang="sk")))
        collector.add((free_status_scheme, RDFS.label, Literal("Free status state", lang="en")))
        collector.add((free_status_scheme, SKOS.prefLabel, Literal("Stav spoplatnenia", lang="sk")))
        collector.add((free_status_scheme, SKOS.prefLabel, Literal("Free status state", lang="en")))
        collector.add((free_status_scheme, SKOS.note, Literal("This code list provides concepts for whether a game is free or paid.", lang="en")))
        collector.add((free_status_scheme, RDFS.seeAlso, NS.FreeStatusConcept))

        genre_scheme = NSR.genreScheme
        collector.add((genre_scheme, RDF.type, SKOS.ConceptScheme))
        collector.add((genre_scheme, RDFS.label, Literal("Žánre", lang="sk")))
        collector.add((genre_scheme, RDFS.label, Literal("Genres", lang="en")))
        collector.add((genre_scheme, SKOS.prefLabel, Literal("Žánre", lang="sk")))
        collector.add((genre_scheme, SKOS.prefLabel, Literal("Genres", lang="en")))
        collector.add((genre_scheme, SKOS.note, Literal("This code list provides concepts for the primary game genres used in the cube.", lang="en")))
        collector.add((genre_scheme, RDFS.seeAlso, NS.GenreConcept))
    except Exception as e:
        logging.error(f"Error creating concept schemes: {e}")


def create_concept_classes(collector: Graph) -> None:
    try:
        free_status_class = NS.FreeStatusConcept
        collector.add((free_status_class, RDF.type, RDFS.Class))
        collector.add((free_status_class, RDF.type, OWL.Class))
        collector.add((free_status_class, RDFS.subClassOf, SKOS.Concept))
        collector.add((free_status_class, RDFS.label, Literal("Stav spoplatnenia", lang="sk")))
        collector.add((free_status_class, RDFS.label, Literal("Free status", lang="en")))
        collector.add((free_status_class, SKOS.prefLabel, Literal("Stav spoplatnenia", lang="sk")))
        collector.add((free_status_class, SKOS.prefLabel, Literal("Free status", lang="en")))

        genre_class = NS.GenreConcept
        collector.add((genre_class, RDF.type, RDFS.Class))
        collector.add((genre_class, RDF.type, OWL.Class))
        collector.add((genre_class, RDFS.subClassOf, SKOS.Concept))
        collector.add((genre_class, RDFS.label, Literal("Žánre", lang="sk")))
        collector.add((genre_class, RDFS.label, Literal("Genres", lang="en")))
        collector.add((genre_class, SKOS.prefLabel, Literal("Žánre", lang="sk")))
        collector.add((genre_class, SKOS.prefLabel, Literal("Genres", lang="en")))
    except Exception as e:
        logging.error(f"Error creating concept classes: {e}")
    
def create_concepts(collector: Graph, data: pd.DataFrame) -> None:
    """
    Create concepts in the Data Cube based on input DataFrame.

    Args:
        collector (Graph): The Data Cube graph to add resources to.
        data (pd.DataFrame): The DataFrame containing the data.

    Returns:
        None.
    """
    try:
        free_statuses = data[["is_free"]].drop_duplicates().reset_index(drop=True)
        for _, free_status_row in free_statuses.iterrows():
            free_status_value = str(free_status_row["is_free"]).strip()
            free_status_concept = NSR[f"free-status/{slugify(free_status_value)}"]
            free_status_label = "Free" if free_status_value.lower() == "true" else "Paid"

            collector.add((free_status_concept, RDF.type, SKOS.Concept))
            collector.add((free_status_concept, RDF.type, NS.FreeStatusConcept))
            collector.add((free_status_concept, SKOS.topConceptOf, NSR.freeStatusScheme))
            collector.add((free_status_concept, SKOS.prefLabel, Literal(free_status_label, lang="en")))
            collector.add((free_status_concept, SKOS.inScheme, NSR.freeStatusScheme))

        # Create resources for genres

        genres = data.drop_duplicates(subset=["genre_name"])[["genre_name", "genre_id"]]
        for _, genre_row in genres.iterrows():
            genre_concept = NSR[f"genre/{genre_row['genre_id']}"]
            collector.add((genre_concept, RDF.type, SKOS.Concept))
            collector.add((genre_concept, RDF.type, NS.GenreConcept))
            collector.add((genre_concept, SKOS.topConceptOf, NSR.genreScheme))
            collector.add((genre_concept, SKOS.prefLabel, Literal(genre_row["genre_name"], lang="en")))
            collector.add((genre_concept, SKOS.inScheme, NSR.genreScheme))
    except Exception as e:
        logging.error(f"Error creating resources: {e}")
        return {}

def create_dimensions(collector: Graph) -> list:
    """
    Create dimension properties in the RDF Graph.

    Args:
        collector (Graph): The RDF Graph to which the dimension properties will be added.

    Returns:
        list: A list containing dimension resources.
    """
    try:
        is_free = NS.is_free
        collector.add((is_free, RDF.type, RDFS.Property))
        collector.add((is_free, RDF.type, QB.DimensionProperty))
        collector.add((is_free, RDFS.label, Literal("Stav spoplatnenia", lang="sk")))
        collector.add((is_free, RDFS.label, Literal("Free status", lang="en")))
        collector.add((is_free, RDFS.range, NS.FreeStatusConcept))
        collector.add((is_free, QB.codeList, NSR.freeStatusScheme))
        genre = NS.genre
        collector.add((genre, RDF.type, RDFS.Property))
        collector.add((genre, RDF.type, QB.DimensionProperty))
        collector.add((genre, RDFS.label, Literal("Žáner", lang="sk")))
        collector.add((genre, RDFS.label, Literal("Genre", lang="en")))
        collector.add((genre, RDFS.range, NS.GenreConcept))
        collector.add((genre, QB.codeList, NSR.genreScheme))

        return [is_free, genre]
    except Exception as e:
        logging.error(f"Error creating dimensions: {e}")
        return []

def create_measures(collector: Graph) -> list:
    """
    Create measure properties in the RDF Graph.

    Args:
        collector (Graph): The RDF Graph to which the measure properties will be added.

    Returns:
        list: A list of measure properties.
    """
    try:
        concurrent_users = NS.concurrent_users
        collector.add((concurrent_users, RDF.type, RDFS.Property))
        collector.add((concurrent_users, RDF.type, QB.MeasureProperty))
        collector.add((concurrent_users, RDFS.label, Literal("Súčet aktívnych používateľov", lang="sk")))
        collector.add((concurrent_users, RDFS.label, Literal("Total concurrent users", lang="en")))
        collector.add((concurrent_users, RDFS.range, XSD.integer))
        collector.add((concurrent_users, RDFS.subPropertyOf, SDMX_MEASURE.obsValue))

        return [concurrent_users]

    except Exception as e:
        logging.error(f"Error creating measures: {e}")
        return []

def create_structure(collector: Graph, dimensions: list, measures: list) -> BNode:
    """
    Create the structure of the Data Cube in the RDF Graph.

    Args:
        collector (Graph): The RDF Graph to which the structure will be added.
        dimensions (list): A list of dimension properties.
        measures (list): A list of measure properties.
    """
    try:
        structure = NS.structure
        collector.add((structure, RDF.type, QB.DataStructureDefinition))

        slice_key = NS.free_status_slice_key
        collector.add((slice_key, RDF.type, QB.SliceKey))
        collector.add((slice_key, RDFS.label, Literal("Slice by free status", lang="en")))
        collector.add((slice_key, QB.componentProperty, NS.is_free))
        collector.add((structure, QB.sliceKey, slice_key))

        for index, dimension in enumerate(dimensions):
            component = BNode()
            collector.add((structure, QB.component, component))
            collector.add((component, QB.dimension, dimension))
            collector.add((component, QB.componentProperty, dimension))
            collector.add((component, QB.order, Literal(index + 1)))

        for measure in measures:
            component = BNode()
            collector.add((structure, QB.component, component))
            collector.add((component, QB.measure, measure))
            collector.add((component, QB.componentProperty, measure))

        attribute_component = BNode()
        collector.add((structure, QB.component, attribute_component))
        collector.add((attribute_component, QB.attribute, SDMX_ATTRIBUTE.unitMeasure))
        collector.add((attribute_component, QB.componentProperty, SDMX_ATTRIBUTE.unitMeasure))
        collector.add((attribute_component, QB.componentAttachment, QB.DataSet))

        return structure
    except Exception as e:
        logging.error(f"Error creating structure: {e}")

def create_dataset(collector: Graph, structure: BNode) -> BNode:
    """
    Create the dataset in the RDF Graph.

    Args:
        collector (Graph): The RDF Graph to which the dataset will be added.
        structure: The structure of the Data Cube.
    """
    try:
        dataset = NSR.dataCubeInstance
        collector.add((dataset, RDF.type, QB.DataSet))
        collector.add((dataset, RDFS.label, Literal("Štatistiky hier", lang="sk")))
        collector.add((dataset, RDFS.label, Literal("Game statistics Data Cube", lang="en")))
        collector.add((dataset, QB.structure, structure))
        collector.add((dataset, DCTERMS.publisher, Literal("Erik Leššo", lang="sk")))
        collector.add((dataset, DCTERMS.issued, Literal("2026-04-18", datatype=XSD.date)))
        collector.add((dataset, DCTERMS.modified, Literal("2026-04-19", datatype=XSD.date)))
        collector.add((dataset, DCTERMS.title, Literal("Štatistiky hier", lang="sk")))
        collector.add((dataset, DCTERMS.title, Literal("Game statistics Data Cube", lang="en")))
        collector.add((dataset, DCTERMS.license, URIRef("https://gitlab.mff.cuni.cz/teaching/ndbi046/2025-26/erik-lesso/-/blob/main/homework3/LICENSE")))
        collector.add((dataset, SDMX_ATTRIBUTE.unitMeasure, QUDT_UNIT.NUM))

        return dataset

    except Exception as e:
        logging.error(f"Error creating dataset: {e}")

def create_observations(collector: Graph, dataset: BNode, data: pd.DataFrame) -> list:
    """
    Create observations in the RDF Graph.

    Args:
        collector (Graph): The RDF Graph to which the observations will be added.
        dataset: The dataset of the Data Cube.
        data (pd.DataFrame): The pandas DataFrame containing the data.
    """
    try:
        observations = []
        for index, row in data.iterrows():
            resource = NSR["observation-" + str(index).zfill(3)]

            collector.add((resource, RDF.type, QB.Observation))
            collector.add((resource, QB.dataSet, dataset))
            free_status_resource = NSR[f"free-status/{slugify(row['is_free'])}"]
            collector.add((resource, NS.is_free, free_status_resource))

            # Dimension: Genre
            genre_resource = NSR[f"genre/{row['genre_id']}"]
            collector.add((resource, NS.genre, genre_resource))
            
            # Measures
            collector.add((resource, NS.concurrent_users, Literal(row['ccu'], datatype=XSD.integer)))

            observations.append((resource, row))

        logging.info("Observations created successfully.")
        return observations
    except Exception as e:
        logging.error(f"Error creating observations: {e}")
        return []


def create_slice(
    collector: Graph,
    dataset: BNode,
    structure: BNode,
    data: pd.DataFrame,
    observations: list,
) -> None:
    try:
        if data.empty:
            return

        free_rows = data[data["is_free"].astype(str).str.strip().str.lower() == "true"]
        if free_rows.empty:
            selected_value = str(data.iloc[0]["is_free"]).strip()
        else:
            selected_value = "true"

        selected_value_slug = slugify(selected_value)
        selected_concept = NSR[f"free-status/{selected_value_slug}"]
        slice_resource = NSR[f"slice/free-status-{selected_value_slug}"]

        collector.add((slice_resource, RDF.type, QB.Slice))
        collector.add((slice_resource, QB.sliceStructure, NS.free_status_slice_key))
        collector.add((slice_resource, NS.is_free, selected_concept))
        collector.add((dataset, QB.slice, slice_resource))

        for observation, row in observations:
            row_value = str(row["is_free"]).strip().lower()
            if row_value == str(selected_value).strip().lower():
                collector.add((slice_resource, QB.observation, observation))

        logging.info("Slice created successfully.")
    except Exception as e:
        logging.error(f"Error creating slice: {e}")


def main(input_file_path: str, output_file_path: str):
    try:
        data = load_csv_file_as_dataframe(input_file_path)
        if data is not None:
            data_cube = as_data_cube(data)
            if data_cube is not None:
                data_cube.serialize(format="turtle", destination=output_file_path)
                logging.info("Data Cube serialization successful.")
    except Exception as e:
        logging.error(f"An error occurred: {e}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        logging.error("Usage: python script.py <input_file_path> <output_file_path>")
        sys.exit(1)

    main(sys.argv[1], sys.argv[2])
