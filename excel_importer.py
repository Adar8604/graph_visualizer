import pandas as pd
from neo4j_service import Neo4jService

# -----------------------------
# Change this to your Excel file
# -----------------------------
EXCEL_FILE = "KYC_Complex_Linkage_Dataset.xlsx"


def main():

    # Read Excel
    df = pd.read_excel(EXCEL_FILE)

    print(f"Loaded {len(df)} records")

    # Connect Neo4j
    db = Neo4jService(
        password="12345678"      # <-- Replace with your password
    )

    # Import
    db.insert_dataframe(df)

    print("\nImport Complete\n")

    # Print statistics
    stats = db.get_statistics()

    for k, v in stats.items():
        print(f"{k:15}: {v}")

    db.close()


if __name__ == "__main__":
    main()