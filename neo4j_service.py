from neo4j import GraphDatabase


class Neo4jService:

    def __init__(
        self,
        uri="bolt://localhost:7687",
        username="neo4j",
        password="12345678"
    ):

        self.driver = GraphDatabase.driver(
            uri,
            auth=(username, password)
        )

    def close(self):
        self.driver.close()

    ####################################################################
    # Constraints
    ####################################################################

    def create_constraints(self):

        queries = [

            """
            CREATE CONSTRAINT customer IF NOT EXISTS
            FOR (c:Customer)
            REQUIRE c.id IS UNIQUE
            """,

            """
            CREATE CONSTRAINT pan IF NOT EXISTS
            FOR (n:PAN)
            REQUIRE n.value IS UNIQUE
            """,

            """
            CREATE CONSTRAINT account IF NOT EXISTS
            FOR (n:Account)
            REQUIRE n.value IS UNIQUE
            """,

            """
            CREATE CONSTRAINT mobile IF NOT EXISTS
            FOR (n:Mobile)
            REQUIRE n.value IS UNIQUE
            """,

            """
            CREATE CONSTRAINT email IF NOT EXISTS
            FOR (n:Email)
            REQUIRE n.value IS UNIQUE
            """,

            """
            CREATE CONSTRAINT upi IF NOT EXISTS
            FOR (n:UPI)
            REQUIRE n.value IS UNIQUE
            """,

            """
            CREATE CONSTRAINT address IF NOT EXISTS
            FOR (n:Address)
            REQUIRE n.value IS UNIQUE
            """,

            """
            CREATE CONSTRAINT ifsc IF NOT EXISTS
            FOR (n:IFSC)
            REQUIRE n.value IS UNIQUE
            """

        ]

        with self.driver.session() as session:

            for q in queries:
                session.run(q)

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
    # Insert One Customer
    ####################################################################

    @staticmethod
    def _insert_customer(tx, row):

        tx.run("""

        MERGE (c:Customer {id:$customer_id})

        SET c.name=$name

        MERGE (pan:PAN {value:$pan})
        MERGE (acc:Account {value:$account})
        MERGE (mob:Mobile {value:$mobile})
        MERGE (email:Email {value:$email})
        MERGE (upi:UPI {value:$upi})
        MERGE (addr:Address {value:$address})
        MERGE (ifsc:IFSC {value:$ifsc})

        MERGE (c)-[:HAS_PAN]->(pan)
        MERGE (c)-[:HAS_ACCOUNT]->(acc)
        MERGE (c)-[:HAS_MOBILE]->(mob)
        MERGE (c)-[:HAS_EMAIL]->(email)
        MERGE (c)-[:HAS_UPI]->(upi)
        MERGE (c)-[:HAS_ADDRESS]->(addr)
        MERGE (c)-[:HAS_IFSC]->(ifsc)

        """,

        customer_id=row["Customer_ID"],
        name=row["Name"],
        pan=str(row["PAN"]),
        account=str(row["Account_Number"]),
        mobile=str(row["Mobile"]),
        email=str(row["Email"]),
        upi=str(row["UPI"]),
        address=str(row["Address"]),
        ifsc=str(row["IFSC"])

        )

    ####################################################################
    # Bulk Insert
    ####################################################################

    def insert_dataframe(self, dataframe):

        with self.driver.session() as session:

            for _, row in dataframe.iterrows():

                session.execute_write(
                    self._insert_customer,
                    row
                )

    ####################################################################
    # Graph Statistics
    ####################################################################

    def get_statistics(self):

        labels = [
            "Customer",
            "PAN",
            "Account",
            "Mobile",
            "Email",
            "UPI",
            "Address",
            "IFSC"
        ]

        stats = {}

        with self.driver.session() as session:

            for label in labels:

                result = session.run(
                    f"""
                    MATCH (n:{label})
                    RETURN count(n) AS cnt
                    """
                )

                stats[label] = result.single()["cnt"]

            result = session.run("""

            MATCH ()-[r]->()

            RETURN count(r) AS cnt

            """)

            stats["Relationships"] = result.single()["cnt"]

        return stats