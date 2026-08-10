from neo4j_service import Neo4jService
from graph_queries import GraphQueries


class GraphService:

    def __init__(self):
        self.db = Neo4jService()
        self.query = GraphQueries(self.db)

    def prepare_indexes(self, columns):
        """Prepare database indexes for fast bulk ingestion."""
        self.db.create_dynamic_indexes(columns)

    def process_chunk(self, df_chunk, root_column):
        """Pass a single chunk to the high-speed batching engine."""
        self.db.insert_chunk_batch(df_chunk, root_column)

    def clear_db(self):
        self.db.clear_database()

    def statistics(self):
        return self.db.get_statistics()

    def search(self, value, depth):
        return self.query.search(value, depth)

    def close(self):
        self.db.close()