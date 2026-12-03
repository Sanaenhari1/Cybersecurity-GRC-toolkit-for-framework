
import sqlite3
from pathlib import Path

# Recuperer le chemin racine du projet
BASE_DIR = Path(__file__).resolve().parent.parent

# Chemins des fichiers
DATABASE_PATH = BASE_DIR / "database" / "grc_database.db"
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"


def initialize_database():
    """Create the CyberGRC database and its tables."""

    # Creer le dossier database s'il n'existe pas
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Lire le schema SQL
    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        schema = file.read()

    # Connexion et creation des tables
    connection = sqlite3.connect(DATABASE_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(schema)
        connection.commit()

        print("CyberGRC database initialized successfully!")
        print(f"Database location: {DATABASE_PATH}")

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
