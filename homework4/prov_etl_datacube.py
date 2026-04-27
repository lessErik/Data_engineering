from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, FOAF, XSD, PROV
import logging, sys

NS = Namespace("https://lesso18862460cuni.com/~lessoe/ontology#")

def create_prov_data() -> Graph:
    """
    Generate provenance data graph.

    Returns:
        Graph: RDFLib graph containing provenance data.
    """
    result = Graph()

    # Bind namespaces to prefixes
    result.bind("", NS)
    result.bind("rdf", RDF)
    result.bind("xsd", XSD)
    result.bind("prov", PROV)
    result.bind("foaf", FOAF)
    
    create_entities(result)
    create_agents(result)
    create_usages(result)
    create_associations(result)
    create_activities(result)
    
    return result


def create_entities(collector: Graph) -> None:
    """
    Create entities in the provenance data graph.

    Args:
        collector (Graph): The RDFLib graph to add entities to.
    """
    dataset_regions = NS.WebGameDevelopers
    collector.add((dataset_regions, RDF.type, PROV.Entity))
    collector.add((dataset_regions, PROV.wasAttributedTo, NS.Wikipedia))
    collector.add((dataset_regions, PROV.atLocation, Literal("https://en.wikipedia.org/wiki/List_of_video_game_developers", datatype=XSD.anyURI)))
    
    dataset_games_statistics = NS.DatasetSteamGames
    collector.add((dataset_games_statistics, RDF.type, PROV.Entity))
    collector.add((dataset_games_statistics, PROV.wasAttributedTo, NS.Kaggle))
    collector.add((dataset_games_statistics, PROV.atLocation, Literal("https://www.kaggle.com/datasets/srgiomanhes/steam-games-dataset-2025", datatype=XSD.anyURI)))

    dataset_player_activity = NS.DatasetPlayerActivity
    collector.add((dataset_player_activity, RDF.type, PROV.Entity))
    collector.add((dataset_player_activity, PROV.wasAttributedTo, NS.Steamspy))
    collector.add((dataset_player_activity, PROV.atLocation, Literal("https://steamspy.com/api.php?request=all", datatype=XSD.anyURI)))

    dim_locations = NS.DimLocations
    collector.add((dim_locations, RDF.type, PROV.Entity))
    collector.add((dim_locations, PROV.wasGeneratedBy, NS.ApacheAirflowActivity))
    collector.add((dim_locations, PROV.hadPrimarySource, NS.WebGameDevelopers))
    collector.add((dim_locations, PROV.wasAttributedTo, NS.ErikLesso))

    dim_genres = NS.DimGenres
    collector.add((dim_genres, RDF.type, PROV.Entity))
    collector.add((dim_genres, PROV.wasGeneratedBy, NS.ApacheAirflowActivity))
    collector.add((dim_genres, PROV.hadPrimarySource, NS.DatasetSteamGames))
    collector.add((dim_genres, PROV.wasAttributedTo, NS.ErikLesso))

    dim_developers = NS.DimDevelopers
    collector.add((dim_developers, RDF.type, PROV.Entity))
    collector.add((dim_developers, PROV.wasGeneratedBy, NS.ApacheAirflowActivity))
    collector.add((dim_developers, PROV.hadPrimarySource, NS.WebGameDevelopers))
    collector.add((dim_developers, PROV.wasAttributedTo, NS.ErikLesso))

    fact_games = NS.FactGames
    collector.add((fact_games, RDF.type, PROV.Entity))
    collector.add((fact_games, PROV.wasGeneratedBy, NS.ApacheAirflowActivity))
    collector.add((fact_games, PROV.wasInfluencedBy, NS.DatasetSteamGames))
    collector.add((fact_games, PROV.hadPrimarySource, NS.DatasetPlayerActivity))
    collector.add((fact_games, PROV.wasAttributedTo, NS.ErikLesso))

    data_cube = NS.DataCube
    collector.add((data_cube, RDF.type, PROV.Entity))
    collector.add((data_cube, PROV.wasGeneratedBy, NS.DataCubeCreationActivity))
    collector.add((data_cube, PROV.wasDerivedFrom, NS.FactGames))
    collector.add((data_cube, PROV.wasDerivedFrom, NS.DimGenres))
    collector.add((data_cube, PROV.wasDerivedFrom, NS.DimDevelopers))
    collector.add((data_cube, PROV.wasDerivedFrom, NS.DimLocations))
    collector.add((data_cube, PROV.wasAttributedTo, NS.ErikLesso))
    collector.add((data_cube, PROV.atLocation, Literal("https://gitlab.mff.cuni.cz/teaching/ndbi046/2025-26/erik-lesso/-/tree/main/homework3", datatype=XSD.anyURI)))

def create_agents(collector: Graph) -> None:
    """
    Create agents in the provenance data graph.

    Args:
        collector (Graph): The RDFLib graph to add agents to.
    """
    apache_airflow = NS.ApacheAirflow
    collector.add((apache_airflow, RDF.type, PROV.SoftwareAgent))
    collector.add((apache_airflow, RDF.type, PROV.Agent))
    collector.add((apache_airflow, PROV.actedOnBehalfOf, NS.ErikLesso))
    collector.add((apache_airflow, FOAF.name, Literal("Apache Airflow", lang="en")))
    
    author = NS.ErikLesso
    collector.add((author, RDF.type, PROV.Person))
    collector.add((author, RDF.type, PROV.Agent))
    collector.add((author, PROV.actedOnBehalfOf, NS.MFF_UK))
    collector.add((author, FOAF.givenName, Literal("Erik Leššo", lang="cs")))
    collector.add((author, FOAF.mbox, URIRef("mailto:eriklesso11@gmail.com")))
    
    organization = NS.MFF_UK
    collector.add((organization, RDF.type, PROV.Organization))
    collector.add((organization, RDF.type, PROV.Agent))
    collector.add((organization, FOAF.name, Literal("Matematicko-fyzikální fakulta, Univerzita Karlova", lang="cs")))
    collector.add((organization, FOAF.schoolHomepage, Literal("https://www.mff.cuni.cz/", datatype=XSD.anyURI)))
    
    wikipedia = NS.Wikipedia
    collector.add((wikipedia, RDF.type, PROV.Organization))
    collector.add((wikipedia, RDF.type, PROV.Agent))
    collector.add((wikipedia, FOAF.name, Literal("Wikipedia, The Free Encyclopedia", lang="en")))
    collector.add((wikipedia, FOAF.homepage, Literal("https://en.wikipedia.org/wiki/Main_Page", datatype=XSD.anyURI)))

    kaggle = NS.Kaggle
    collector.add((kaggle, RDF.type, PROV.Organization))
    collector.add((kaggle, RDF.type, PROV.Agent))
    collector.add((kaggle, FOAF.name, Literal("Kaggle", lang="en")))
    collector.add((kaggle, FOAF.homepage, Literal("https://www.kaggle.com/", datatype=XSD.anyURI)))

    steamspy = NS.Steamspy
    collector.add((steamspy,RDF.type, PROV.Organization))
    collector.add((steamspy, RDF.type, PROV.Agent))
    collector.add((steamspy, FOAF.name, Literal("Steam spy", lang="en")))
    collector.add((steamspy, FOAF.homepage, Literal("https://steamspy.com/", datatype=XSD.anyURI)))

def create_usages(collector: Graph) -> None:
    usage = NS.SteamGamesUsage
    collector.add((usage, RDF.type, PROV.Usage))
    collector.add((usage, PROV.entity, NS.DatasetSteamGames))
    collector.add((usage, PROV.atTime, Literal("2026-04-06T00:00:00", datatype=XSD.dateTime)))

    usage_web = NS.WebGameDevelopersUsage
    collector.add((usage_web, RDF.type, PROV.Usage))
    collector.add((usage_web, PROV.entity, NS.WebGameDevelopers))
    collector.add((usage_web, PROV.atTime, Literal("2026-04-06T00:00:00", datatype=XSD.dateTime)))

    usage_spy = NS.PlayerActivityUsage
    collector.add((usage_spy, RDF.type, PROV.Usage))
    collector.add((usage_spy, PROV.entity, NS.DatasetPlayerActivity))
    collector.add((usage_spy, PROV.atTime, Literal("2026-04-06T00:00:00", datatype=XSD.dateTime)))

    usage_fact = NS.FactGamesUsage
    collector.add((usage_fact, RDF.type, PROV.Usage))
    collector.add((usage_fact, PROV.entity, NS.FactGames))
    collector.add((usage_fact, PROV.atTime, Literal("2026-04-18T00:00:00", datatype=XSD.dateTime)))

    usage_dim_genres = NS.DimGenresUsage
    collector.add((usage_dim_genres, RDF.type, PROV.Usage))
    collector.add((usage_dim_genres, PROV.entity, NS.DimGenres))
    collector.add((usage_dim_genres, PROV.atTime, Literal("2026-04-18T00:00:00", datatype=XSD.dateTime)))

    usage_dim_devs = NS.DimDevelopersUsage
    collector.add((usage_dim_devs, RDF.type, PROV.Usage))
    collector.add((usage_dim_devs, PROV.entity, NS.DimDevelopers))
    collector.add((usage_dim_devs, PROV.atTime, Literal("2026-04-18T00:00:00", datatype=XSD.dateTime)))

    usage_dim_locs = NS.DimLocationsUsage
    collector.add((usage_dim_locs, RDF.type, PROV.Usage))
    collector.add((usage_dim_locs, PROV.entity, NS.DimLocations))
    collector.add((usage_dim_locs, PROV.atTime, Literal("2026-04-18T00:00:00", datatype=XSD.dateTime)))

def create_associations(collector: Graph) -> None:
    etl_orchestrator = NS.ETLOrchestrator
    collector.add((etl_orchestrator, RDF.type, PROV.Role))

    data_engineer = NS.DataEngineer
    collector.add((data_engineer, RDF.type, PROV.Role))

    association_airflow = NS.AirflowAssociation
    collector.add((association_airflow, RDF.type, PROV.Association))
    collector.add((association_airflow, PROV.agent, NS.ApacheAirflow))
    collector.add((association_airflow, PROV.hadRole, NS.ETLOrchestrator))

    association_cube = NS.CubeAssociation
    collector.add((association_cube, RDF.type, PROV.Association))
    collector.add((association_cube, PROV.agent, NS.ErikLesso))
    collector.add((association_cube, PROV.hadRole, NS.DataEngineer))

def create_activities(collector: Graph) -> None:
    """
    Create activities in the provenance data graph.

    Args:
        collector (Graph): The RDFLib graph to add activities to.
    """
    airflow_activity = NS.ApacheAirflowActivity
    collector.add((airflow_activity, RDF.type, PROV.Activity))
    collector.add((airflow_activity, PROV.startedAtTime, Literal("2026-04-06T00:00:00", datatype=XSD.dateTime)))
    collector.add((airflow_activity, PROV.endedAtTime, Literal("2026-04-06T00:00:28", datatype=XSD.dateTime)))
    collector.add((airflow_activity, PROV.used, NS.WebGameDevelopers))
    collector.add((airflow_activity, PROV.used, NS.DatasetSteamGames))
    collector.add((airflow_activity, PROV.used, NS.DatasetPlayerActivity))
    collector.add((airflow_activity, PROV.qualifiedUsage, NS.WebGameDevelopersUsage))
    collector.add((airflow_activity, PROV.qualifiedUsage, NS.SteamGamesUsage))
    collector.add((airflow_activity, PROV.qualifiedUsage, NS.PlayerActivityUsage))
    collector.add((airflow_activity, PROV.wasAssociatedWith, NS.ApacheAirflow))
    collector.add((airflow_activity, PROV.qualifiedAssociation, NS.AirflowAssociation))

    cube_activity = NS.DataCubeCreationActivity
    collector.add((cube_activity, RDF.type, PROV.Activity))
    collector.add((cube_activity, PROV.startedAtTime, Literal("2026-04-18T00:00:00", datatype=XSD.dateTime)))
    collector.add((cube_activity, PROV.endedAtTime, Literal("2026-04-18T00:00:05", datatype=XSD.dateTime)))
    collector.add((cube_activity, PROV.used, NS.FactGames))
    collector.add((cube_activity, PROV.used, NS.DimGenres))
    collector.add((cube_activity, PROV.used, NS.DimDevelopers))
    collector.add((cube_activity, PROV.used, NS.DimLocations))
    collector.add((cube_activity, PROV.qualifiedUsage, NS.FactGamesUsage))
    collector.add((cube_activity, PROV.qualifiedUsage, NS.DimGenresUsage))
    collector.add((cube_activity, PROV.qualifiedUsage, NS.DimDevelopersUsage))
    collector.add((cube_activity, PROV.qualifiedUsage, NS.DimLocationsUsage))
    collector.add((cube_activity, PROV.wasAssociatedWith, NS.ErikLesso))
    collector.add((cube_activity, PROV.qualifiedAssociation, NS.CubeAssociation))
    collector.add((cube_activity, PROV.wasInformedBy, NS.ApacheAirflowActivity))

if __name__ == "__main__":
    if len(sys.argv) != 2:
        logging.error("Usage: python script.py <output_file_path>")
        sys.exit(1)
    
    prov_data = create_prov_data()
    prov_data.serialize(format="trig", destination=sys.argv[1])