#!/usr/bin/env python3

from pathlib import Path
import logging
import sys

from rdflib import Graph


QUERY_DISTRIBUTIONS = """
PREFIX dcat: <http://www.w3.org/ns/dcat#>
PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX lessoe: <https://lesso18862460cuni.com/~lessoe/>

SELECT ?distribution ?title ?format ?mediaType ?downloadURL
WHERE {
  lessoe:steamGamesAnalyticsDataset dcat:distribution ?distribution .
  ?distribution dcterms:title ?title ;
				dcterms:format ?format ;
				dcat:mediaType ?mediaType ;
				dcat:downloadURL ?downloadURL .
  FILTER (lang(?title) = "en")
}
ORDER BY ?distribution
"""

# Query 1 lists all dataset distributions together with their English title,
# file format, media type, and download URL. It explains how the dataset can be accessed.

QUERY_PROVENANCE = """
PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX dcat: <http://www.w3.org/ns/dcat#>
PREFIX vcard: <http://www.w3.org/2006/vcard/ns#>
PREFIX lessoe: <https://lesso18862460cuni.com/~lessoe/>

SELECT ?creator ?issued ?modified ?email
WHERE {
  lessoe:steamGamesAnalyticsDataset dcterms:creator ?creator ;
																			dcterms:issued ?issued ;
																			dcterms:modified ?modified ;
																			dcat:contactPoint ?contactPoint .
	?contactPoint vcard:hasEmail ?email .
}
"""

# Query 2 returns the dataset creator, issuance date, modification date,
# and contact email. It summarizes key provenance and maintenance metadata.


def run_query(graph: Graph, query_name: str, query: str, columns: list[str]) -> None:
	print(f"{query_name}:")
	results = graph.query(query)
	for row in results:
		for column, value in zip(columns, row):
			print(f"{column}: {value}")
		print()
	print()


def main() -> None:
	if len(sys.argv) != 2:
		logging.error("Usage: python execute_sparql_queries.py <catalog_ttl_path>")
		sys.exit(1)

	catalog_path = Path(sys.argv[1])
	if not catalog_path.exists():
		logging.error("Input file does not exist: %s", catalog_path)
		sys.exit(1)

	graph = Graph()
	graph.parse(catalog_path, format="turtle")

	run_query(
		graph,
		"Query 1 - Dataset distributions",
		QUERY_DISTRIBUTIONS,
		["Distribution", "Title", "Format", "Media type", "Download URL"],
	)
	run_query(
		graph,
		"Query 2 - Dataset provenance",
		QUERY_PROVENANCE,
		["Creator", "Issued", "Modified", "Contact email"],
	)


if __name__ == "__main__":
	main()
