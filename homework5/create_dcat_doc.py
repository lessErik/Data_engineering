# Copyright (c) 2024 Pavel Koupil
# 
# Permission is hereby granted, free of charge, to any person
# obtaining a copy of this software and associated documentation
# files (the "Software"), to deal in the Software without
# restriction, including without limitation the rights to use,
# copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the
# Software is furnished to do so, subject to the following
# conditions:
# 
# The above copyright notice and this permission notice shall be
# included in all copies or substantial portions of the Software.
# 
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
# EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES
# OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
# NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT
# HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
# WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
# FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR
# OTHER DEALINGS IN THE SOFTWARE.

#!/usr/bin/env python3

from rdflib import Graph, BNode, Literal, Namespace, URIRef
from rdflib.namespace import RDF, XSD, DCAT, DCTERMS, FOAF, RDFS, PROV
import logging, sys

LESSOE = Namespace("https://lesso18862460cuni.com/~lessoe/")
EUROVOC = Namespace("http://eurovoc.europa.eu/")
EUA = Namespace("http://publications.europa.eu/resource/authority/")
VCARD = Namespace("http://www.w3.org/2006/vcard/ns#")

def create_catalog_description() -> Graph:
    result = Graph()
    result.bind("lessoe", LESSOE)

    result.bind("rdf", RDF)
    result.bind("xsd", XSD)
    
    create_catalog(result)
    create_publisher(result)
    create_dataset(result)
    create_creator(result)
    create_distributions(result)
    
    return result

def create_catalog(collector: Graph) -> None:
    catalog = LESSOE.dataCatalog
    collector.add((catalog, RDF.type, DCAT.Catalog))
    collector.add((catalog, DCAT.dataset, LESSOE.steamGamesAnalyticsDataset))

    # Provenance metadata
    collector.add((catalog, DCTERMS.publisher, LESSOE.Publisher))

    # Domain metadata
    collector.add((catalog, DCTERMS.title, Literal("Steam games data catalog", lang="en")))
    collector.add((catalog, DCTERMS.title, Literal("Datovy katalog Steam hier", lang="sk")))
    collector.add((catalog, DCTERMS.description, Literal("DCAT catalog describing the dataset used to build the Steam games RDF Data Cube and its two distributions.", lang="en")))
    collector.add((catalog, DCTERMS.description, Literal("DCAT katalog opisujuci dataset pouzity na vytvorenie Steam games RDF Data Cube a jeho dve distribucie.", lang="sk")))


def create_publisher(collector: Graph) -> None:
    publisher = LESSOE.Publisher
    collector.add((publisher, RDF.type, FOAF.Organization))
    collector.add((publisher, RDFS.label, Literal("Faculty of Mathematics and Physics, Charles University", lang="en")))
    collector.add((publisher, RDFS.label, Literal("Matematicko-fyzikalna fakulta, Univerzita Karlova", lang="sk")))
    collector.add((publisher, FOAF.homepage, Literal("https://www.mff.cuni.cz/", datatype=XSD.anyURI)))


def create_dataset(collector: Graph) -> None:
    steam_games_dataset = LESSOE.steamGamesAnalyticsDataset
    collector.add((steam_games_dataset, RDF.type, DCAT.Dataset))
    collector.add((steam_games_dataset, DCAT.distribution, LESSOE.steamGamesAnalyticsCSV))
    collector.add((steam_games_dataset, DCAT.distribution, LESSOE.steamGamesAnalyticsTTL))

    # Provenance metadata
    collector.add((steam_games_dataset, DCTERMS.publisher, LESSOE.ErikLesso))
    collector.add((steam_games_dataset, DCTERMS.creator, LESSOE.ErikLesso))
    collector.add((steam_games_dataset, DCTERMS.issued, Literal("2026-04-18T00:00:00", datatype=XSD.dateTime)))
    collector.add((steam_games_dataset, DCTERMS.modified, Literal("2026-04-19T00:00:00", datatype=XSD.dateTime)))
    
    contact_point = BNode()
    collector.add((steam_games_dataset, DCAT.contactPoint, contact_point))
    collector.add((contact_point, RDF.type, VCARD.Organization))
    collector.add((contact_point, VCARD.fn, Literal("Dataset maintainer", lang="en")))
    collector.add((contact_point, VCARD.hasEmail, URIRef("mailto:eriklesso11@gmail.com")))

    attribution = BNode()
    collector.add((steam_games_dataset, PROV.qualifiedAttribution, attribution))
    collector.add((attribution, RDF.type, PROV.Attribution))
    collector.add((attribution, PROV.agent, LESSOE.ErikLesso))

    # Domain metadata
    collector.add((steam_games_dataset, DCTERMS.title, Literal("Steam games analytics dataset for RDF Data Cube creation", lang="en")))
    collector.add((steam_games_dataset, DCTERMS.title, Literal("Dataset analyzy Steam hier pre vytvorenie RDF Data Cube", lang="sk")))
    collector.add((steam_games_dataset, DCTERMS.description, Literal("Tabular data exported from the PostgreSQL warehouse in homework 3 and used as the source for the Steam games RDF Data Cube.", lang="en")))
    collector.add((steam_games_dataset, DCTERMS.description, Literal("Tabulkove data exportovane z PostgreSQL skladu v homework 3 a pouzite ako zdroj pre Steam games RDF Data Cube.", lang="sk")))
    collector.add((steam_games_dataset, DCTERMS.language, URIRef("http://id.loc.gov/vocabulary/iso639-1/en")))
    collector.add((steam_games_dataset, DCAT.keyword, Literal("steam", lang="en")))
    collector.add((steam_games_dataset, DCAT.keyword, Literal("video games", lang="en")))
    collector.add((steam_games_dataset, DCAT.keyword, Literal("concurrent users", lang="en")))
    collector.add((steam_games_dataset, DCTERMS.spatial, EUA["country/WLD"]))
    collector.add((steam_games_dataset, DCAT.theme, EUROVOC["c_e2de1ffd"])) # electronic game
    collector.add((steam_games_dataset, DCAT.theme, EUROVOC["c_34242feb"])) # video games
    collector.add((steam_games_dataset, DCAT.theme, EUROVOC["c_d6e5f3ab"])) # digital content

    # Business metadata
    collector.add((steam_games_dataset, DCTERMS.accrualPeriodicity, EUA["frequency/DAILY"]))
    collector.add((steam_games_dataset, DCTERMS.accessRights, EUA["access-right/PUBLIC"]))
    collector.add((steam_games_dataset, DCTERMS.license, URIRef("https://opensource.org/license/mit")))

def create_creator(collector: Graph) -> None:
    creator = LESSOE.ErikLesso
    collector.add((creator, RDF.type, FOAF.Person))
    collector.add((creator, FOAF.givenName, Literal("Erik Lesso", lang="sk")))
    collector.add((creator, FOAF.mbox, URIRef("mailto:eriklesso11@gmail.com")))
    collector.add((creator, FOAF.homepage, Literal("https://gitlab.mff.cuni.cz/teaching/ndbi046/2025-26/erik-lesso", datatype=XSD.anyURI)))


def create_distributions(collector: Graph) -> None:
    csv_distribution = LESSOE.steamGamesAnalyticsCSV
    collector.add((csv_distribution, RDF.type, DCAT.Distribution))

    # Technical metadata
    collector.add((csv_distribution, DCAT.accessURL, URIRef("https://gitlab.mff.cuni.cz/teaching/ndbi046/2025-26/erik-lesso/-/blob/main/homework3/dataset.csv")))
    collector.add((csv_distribution, DCAT.downloadURL, URIRef("https://gitlab.mff.cuni.cz/teaching/ndbi046/2025-26/erik-lesso/-/raw/main/homework3/dataset.csv")))
    collector.add((csv_distribution, DCAT.mediaType, URIRef("https://www.iana.org/assignments/media-types/text/csv")))
    collector.add((csv_distribution, DCAT.byteSize, Literal("15783", datatype=XSD.nonNegativeInteger)))
    collector.add((csv_distribution, DCTERMS.format, EUA["file-type/CSV"]))

    # Domain metadata
    collector.add((csv_distribution, DCTERMS.title, Literal("CSV distribution of the Steam games analytics dataset", lang="en")))
    collector.add((csv_distribution, DCTERMS.title, Literal("CSV distribucia datasetu analyzy Steam hier", lang="sk")))
    collector.add((csv_distribution, DCTERMS.description, Literal("Original CSV export from PostgreSQL used as the input for the RDF Data Cube generation.", lang="en")))

    ttl_distribution = LESSOE.steamGamesAnalyticsTTL
    collector.add((ttl_distribution, RDF.type, DCAT.Distribution))

    # Technical metadata
    collector.add((ttl_distribution, DCAT.accessURL, URIRef("https://gitlab.mff.cuni.cz/teaching/ndbi046/2025-26/erik-lesso/-/blob/main/homework3/output.ttl")))
    collector.add((ttl_distribution, DCAT.downloadURL, URIRef("https://gitlab.mff.cuni.cz/teaching/ndbi046/2025-26/erik-lesso/-/raw/main/homework3/output.ttl")))
    collector.add((ttl_distribution, DCAT.mediaType, URIRef("https://www.iana.org/assignments/media-types/text/turtle")))
    collector.add((ttl_distribution, DCAT.byteSize, Literal("13731", datatype=XSD.nonNegativeInteger)))
    collector.add((ttl_distribution, DCTERMS.format, EUA["file-type/RDF_TURTLE"]))

    # Domain metadata
    collector.add((ttl_distribution, DCTERMS.title, Literal("Turtle distribution of the Steam games RDF Data Cube", lang="en")))
    collector.add((ttl_distribution, DCTERMS.title, Literal("Turtle distribucia Steam games RDF Data Cube", lang="sk")))
    collector.add((ttl_distribution, DCTERMS.description, Literal("RDF Data Cube serialized in Turtle and generated from the CSV distribution in homework 3.", lang="en")))

if __name__ == "__main__":
    if len(sys.argv) != 2:
        logging.error("Usage: python script.py <output_file_path>")
        sys.exit(1)
    
    data_catalog = create_catalog_description()
    data_catalog.serialize(format="turtle", destination=sys.argv[1])