from neo4j import GraphDatabase


class Neo4jService:

    def __init__(
        self,
        uri="bolt://localhost:7687",
        username="neo4j",
        password="12345678" # <-- Replace with your password
    ):

        self.driver = GraphDatabase.driver(
            uri,
            auth=(username, password)
        )

    def close(self):
        self.driver.close()

    ####################################################################
    # Delete Graph
    ####################################################################

    def clear_database(self):

        with self.driver.session() as session:
            session.run("""
            MATCH (n)
            DETACH DELETE n
            """)

    ####################################################################
    # Dynamic Single Row Insert
    ####################################################################

    @staticmethod
    def _insert_dynamic(tx, row, root_col, other_cols):
        
        # 1. Get root value and sanitize label
        root_val = str(row[root_col]).strip()
        
        # Skip if the root node is missing for this row
        if not root_val or root_val.lower() in ['nan', 'none', 'null', 'nat']:
            return 

        root_label = str(root_col).replace(" ", "_").replace(".", "")
        
        # Ensure we always use the property key "value" so our universal search works
        cypher = f"MERGE (root:{root_label} {{value: $root_val}})\n"
        params = {"root_val": root_val}

        # 2. Iterate through all other columns
        for col in other_cols:
            val = str(row[col]).strip()
            
            # Only create node/edge if the value actually exists
            if val and val.lower() not in ['nan', 'none', 'null', 'nat', '']:
                col_label = str(col).replace(" ", "_").replace(".", "")
                rel_type = f"HAS_{col_label.upper()}"
                param_key = f"val_{col_label}"

                cypher += f"MERGE (n_{col_label}:{col_label} {{value: ${param_key}}})\n"
                cypher += f"MERGE (root)-[:{rel_type}]->(n_{col_label})\n"
                params[param_key] = val

        # 3. Execute the dynamically built query
        tx.run(cypher, **params)

    ####################################################################
    # Bulk Insert
    ####################################################################

    def insert_dataframe(self, dataframe, root_col):
        
        other_cols = [c for c in dataframe.columns if c != root_col]

        with self.driver.session() as session:
            for _, row in dataframe.iterrows():
                session.execute_write(
                    self._insert_dynamic,
                    row,
                    root_col,
                    other_cols
                )

    ####################################################################
    # Dynamic Graph Statistics
    ####################################################################

    def get_statistics(self):
        stats = {}
        with self.driver.session() as session:
            
            # Get all unique node labels currently in the database
            labels_result = session.run("CALL db.labels()")
            labels = [record[0] for record in labels_result]
            
            # Count nodes per label
            for label in labels:
                result = session.run(f"MATCH (n:{label}) RETURN count(n) AS cnt")
                stats[label] = result.single()["cnt"]

            # Count total relationships
            rel_result = session.run("MATCH ()-[r]->() RETURN count(r) AS cnt")
            stats["Relationships"] = rel_result.single()["cnt"]

        return stats