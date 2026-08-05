from neo4j_service import Neo4jService


class GraphQueries:

    def __init__(self, db: Neo4jService):
        self.db = db

    ##############################################################
    # Universal Search
    ##############################################################

    def search(self, value, depth=1):

        query = f"""
        MATCH (start {{value:$value}})
        MATCH p=(start)-[*1..{depth}]-(n)
        RETURN p
        """

        with self.db.driver.session() as session:

            result = session.run(query, value=value)

            nodes = {}
            edges = {}

            for record in result:

                path = record["p"]

                for node in path.nodes:

                    if node.id not in nodes:

                        nodes[node.id] = {

                            "id": node.id,
                            "label": list(node.labels)[0],
                            "title": node.get("value", node.get("name")),
                            "properties": dict(node)

                        }

                for rel in path.relationships:

                    key = (
                        rel.start_node.id,
                        rel.end_node.id,
                        rel.type
                    )

                    if key not in edges:

                        edges[key] = {

                            "source": rel.start_node.id,
                            "target": rel.end_node.id,
                            "label": rel.type

                        }

            return list(nodes.values()), list(edges.values())