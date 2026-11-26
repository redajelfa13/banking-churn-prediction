import subprocess
import os
import time

from dotenv import load_dotenv

load_dotenv()

DB_NAME = os.getenv("DB_NAME", "churn_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
SCHEMA = "banking"

DATA_DIR = os.path.abspath("data")

TABLES = [
    ("clients", "clients.csv"),
    ("details_comptes", "details_comptes.csv"),
    ("transacions_clients", "transacions_clients.csv"),
    ("pnb", "pnb.csv"),
    ("credits", "credits.csv"),
    ("credits_avec_libelle", "credits_avec_libelle.csv"),
    ("transactions_monetique", "transactions_monetique.csv"),
    ("soldes", "soldes.csv"),
]


INDEX_SQL = """
CREATE INDEX IF NOT EXISTS idx_dc_client 
ON banking.details_comptes(ID_CLIENT);

CREATE INDEX IF NOT EXISTS idx_tx_client 
ON banking.transacions_clients(ID_CLIENT);

CREATE INDEX IF NOT EXISTS idx_pnb_client 
ON banking.pnb(ID_CLIENT);

CREATE INDEX IF NOT EXISTS idx_cred_client 
ON banking.credits(ID_CLIENT);

CREATE INDEX IF NOT EXISTS idx_credlib_client 
ON banking.credits_avec_libelle(ID_CLIENT);

CREATE INDEX IF NOT EXISTS idx_mon_client 
ON banking.transactions_monetique(ID_CLIENT);

CREATE INDEX IF NOT EXISTS idx_sol_client 
ON banking.soldes(ID_CLIENT);

CREATE INDEX IF NOT EXISTS idx_tx_date 
ON banking.transacions_clients(DCO);

CREATE INDEX IF NOT EXISTS idx_mon_date 
ON banking.transactions_monetique(TRANSACTION_DATE);
"""


VERIFY_SQL = """
SELECT table_name, row_count FROM (
    SELECT 'clients' AS table_name, COUNT(*) AS row_count FROM banking.clients
    UNION ALL
    SELECT 'details_comptes', COUNT(*) FROM banking.details_comptes
    UNION ALL
    SELECT 'transacions_clients', COUNT(*) FROM banking.transacions_clients
    UNION ALL
    SELECT 'pnb', COUNT(*) FROM banking.pnb
    UNION ALL
    SELECT 'credits', COUNT(*) FROM banking.credits
    UNION ALL
    SELECT 'credits_avec_libelle', COUNT(*) FROM banking.credits_avec_libelle
    UNION ALL
    SELECT 'transactions_monetique', COUNT(*) FROM banking.transactions_monetique
    UNION ALL
    SELECT 'soldes', COUNT(*) FROM banking.soldes
) t
ORDER BY table_name;
"""


def run_psql(sql):
    cmd = [
        "psql",
        "-U", DB_USER,
        "-h", DB_HOST,
        "-p", DB_PORT,
        "-d", DB_NAME,
        "-c", sql
    ]

    return subprocess.run(
        cmd,
        capture_output=True,
        text=True
    )


def copy_csv(table, filename):

    path = os.path.join(DATA_DIR, filename)

    column_map = {
        "details_comptes": """
        (ANNEE,
         MOIS,
         ID_COMPTE,
         ID_CLIENT,
         AGENCE_COMPTE,
         DEVISE_COMPTE,
         DT_OUV_CPT,
         DT_FERM_CPT,
         DT_INST_FERM,
         FL_INST_FERM,
         LIB_TYP_CPT,
         ID_CHAPITRE,
         FL_FERM_CPT,
         DT_DERN_CREDIT,
         DT_DERN_DEBIT,
         FL_SENS_CPT,
         ENCOURS_MOYEN_MENSUEL,
         ENCOURS_MOYEN_CUMULE,
         ENCOURS_FIN_PERIODE,
         MOUV_CREDITEUR_MENSUEL_MOYEN,
         MOUV_DEBITEUR_MENSUEL_MOYEN,
         MOUV_CREDITEUR_MENSUEL_CUMULE,
         MOUV_DEBITEUR_MENSUEL_CUMULE)
        """,

        "transacions_clients": """
        (ID_CLIENT,
         ID_COMPTENUMERO,
         ID_AGENCE,
         ID_DEVISE,
         ID_DATE,
         DCO,
         DVA,
         MON,
         SENS,
         LIB,
         ETA,
         OPE)
        """
    }

    columns = column_map.get(table, "")

    sql = (
        f"\\COPY {SCHEMA}.{table} {columns} "
        f"FROM '{path}' "
        "CSV HEADER NULL '';"
    )

    result = run_psql(sql)

    if result.returncode != 0:
        print(f"{table} failed")
        print(result.stderr)
        return False

    print(f"{table} imported")
    print(result.stdout.strip())

    return True

def main():

    print("=" * 60)
    print("Banking AI -> PostgreSQL Loader")
    print("=" * 60)

    start = time.time()

    print("\nCleaning existing data...")

    truncate_sql = """
    TRUNCATE TABLE
        banking.transactions_monetique,
        banking.transacions_clients,
        banking.soldes,
        banking.credits_avec_libelle,
        banking.credits,
        banking.pnb,
        banking.details_comptes,
        banking.clients
    RESTART IDENTITY CASCADE;
    """

    result = run_psql(truncate_sql)

    if result.returncode != 0:
        print(result.stderr)
        return

    print("Database cleaned.")

    print("\nImporting CSV files")

    for table, file in TABLES:
        if not copy_csv(table, file):
            return

    print("\nCreating indexes")

    for statement in INDEX_SQL.split(";"):
        if statement.strip():
            result = run_psql(statement)

            if result.returncode == 0:
                print("✅ index created")
            else:
                print(result.stderr)

    print("\n📊 Verification")

    result = run_psql(VERIFY_SQL)
    print(result.stdout)

    print(
        f"\nFinished in {time.time()-start:.2f}s"
    )

if __name__ == "__main__":
    main()
