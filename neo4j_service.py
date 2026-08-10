from neo4j import GraphDatabase
import pandas as pd


class Neo4jService:

    def __init__(
        self,
        uri="bolt://localhost:7687",
        username="neo4j",
        password="12345678"  # <-- Replace with your password
    ):
        self.driver = GraphDatabase.driver(
            uri,
            auth=(username, password)
        )

    def close(self):
        self.driver.close()

    def clear_database(self):
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")

    ####################################################################
    # Dynamic Index Creation (CRITICAL FOR 80M+ ROWS)
    ####################################################################

    def create_dynamic_indexes(self, columns):
        """Creates range indexes on all dynamic labels to prevent slowdowns."""
        with self.driver.session() as session:
            for col in columns:
                clean_label = str(col).replace(" ", "_").replace(".", "")
                query = f"""
                CREATE INDEX index_{clean_label.lower()} IF NOT EXISTS
                FOR (n:{clean_label}) ON (n.value)
                """
                session.run(query)

    ####################################################################
    # High-Speed Vectorized Batch Insertion using UNWIND
    ####################################################################

    def insert_chunk_batch(self, df: pd.DataFrame, root_col: str):
        """Inserts a chunk of data using optimized UNWIND batching."""
        root_label = str(root_col).replace(" ", "_").replace(".", "")
        other_cols = [c for c in df.columns if c != root_col]

        # Clean string values and drop complete NaN rows for root
        df = df.copy()
        df[root_col] = df[root_col].astype(str).str.strip()
        df = df[~df[root_col].isin(['nan', 'None', 'null', 'NaN', 'NaT', ''])]

        if df.empty:
            return

        with self.driver.session() as session:
            # 1. Batch insert all Root Nodes first
            root_vals = df[root_col].unique().tolist()
            session.run(
                f"UNWIND $batch AS val MERGE (r:{root_label} {{value: val}})",
                batch=root_vals
            )

            # 2. Batch insert each connected attribute column
            for col in other_cols:
                col_label = str(col).replace(" ", "_").replace(".", "")
                rel_type = f"HAS_{col_label.upper()}"

                # Extract non-null pairs using fast Pandas operations
                sub_df = df[[root_col, col]].dropna()
                sub_df[col] = sub_df[col].astype(str).str.strip()
                sub_df = sub_df[~sub_df[col].isin(['nan', 'None', 'null', 'NaN', 'NaT', ''])]

                if sub_df.empty:
                    continue

                # Prepare fast list of dict pairs: [{'root': '...', 'val': '...'}, ...]
                pairs = sub_df.rename(columns={root_col: "root", col: "val"}).to_dict('records')

                # Execute batch connection in Cypher
                cypher = f"""
                UNWIND $pairs AS pair
                MATCH (r:{root_label} {{value: pair.root}})
                MERGE (a:{col_label} {{value: pair.val}})
                MERGE (r)-[:{rel_type}]->(a)
                """
                session.run(cypher, pairs=pairs)

    ####################################################################
    # Dynamic Graph Statistics
    ####################################################################

####################################################################
    # Dynamic Graph Statistics (Cleaned)
    ####################################################################

    def get_statistics(self):
        stats = {}
        with self.driver.session() as session:
            
            # 1. Get all labels that exist in database metadata
            labels_result = session.run("CALL db.labels()")
            labels = [record[0] for record in labels_result]
            
            # 2. Count nodes and ONLY add to stats if count > 0
            for label in labels:
                result = session.run(f"MATCH (n:{label}) RETURN count(n) AS cnt")
                cnt = result.single()["cnt"]
                
                if cnt > 0:
                    stats[label] = cnt

            # 3. Count total relationships and add if > 0
            rel_result = session.run("MATCH ()-[r]->() RETURN count(r) AS cnt")
            rel_cnt = rel_result.single()["cnt"]
            
            if rel_cnt > 0:
                stats["Relationships"] = rel_cnt

        return stats