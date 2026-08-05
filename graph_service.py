from neo4j_service import Neo4jService
from graph_queries import GraphQueries


class GraphService:

    def __init__(self):
        self.db = Neo4jService()
        self.query = GraphQueries(self.db)

    ##########################################################

    def import_excel(self, df, root_column):
        
        # Clear previous graph
        self.db.clear_database()
        
        # Insert using dynamic columns
        self.db.insert_dataframe(df, root_column)

        return self.db.get_statistics()

    ##########################################################

    def statistics(self):
        return self.db.get_statistics()

    ##########################################################

    def search(self, value, depth):
        return self.query.search(value, depth)

    ##########################################################

    def close(self):
        self.db.close()