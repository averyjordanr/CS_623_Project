import subprocess
import psycopg2

DB = {
    "dbname": "postgres",
    "user": "jordanavery",
    "host": "localhost",
    # "password": "YOUR_PASSWORD",  # uncomment if you set one
}


def banner(title: str, ch: str = "#") -> None:
    print("\n" + ch * 60)
    print(title)
    print(ch * 60)


def show(cur, title: str) -> None:
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

    cur.execute("SELECT * FROM Product ORDER BY prodid;")
    print("\nProduct:")
    for r in cur.fetchall():
        print(" ", r)

    cur.execute("SELECT * FROM Depot ORDER BY depid;")
    print("\nDepot:")
    for r in cur.fetchall():
        print(" ", r)

    cur.execute("SELECT * FROM Stock ORDER BY prodid, depid;")
    print("\nStock:")
    for r in cur.fetchall():
        print(" ", r)


def run_txn(name: str, statements: list[str]) -> None:
    banner(name)

    conn = psycopg2.connect(**DB)
    conn.autocommit = False  # explicit transaction control

    try:
        cur = conn.cursor()

        show(cur, "BEFORE")

        # Execute all statements as ONE atomic transaction
        for stmt in statements:
            cur.execute(stmt)

        show(cur, "AFTER (before commit)")
        conn.commit()
        print("\nCOMMIT OK")

    except Exception as e:
        conn.rollback()
        print("\nROLLBACK:", e)

        # show state after rollback (proof for video)
        cur = conn.cursor()
        show(cur, "AFTER ROLLBACK")

    finally:
        conn.close()


def reset_db() -> None:
    """
    Rebuild schema + constraints + triggers + seed data.
    This guarantees a known starting state for each demo transaction.
    """
    def run_file(path: str) -> None:
        subprocess.run(
            ["psql", "-d", "postgres", "-f", path],
            check=True,
            capture_output=True,
            text=True,
        )

    # Order matters:
    # 1) schema: tables and basic checks/types
    # 2) constraints: FK + cascade rules
    # 3) triggers: reactive business rule enforcement
    # 4) seed: baseline dataset
    run_file("schema.sql")
    run_file("constraints.sql")
    run_file("triggers.sql")
    run_file("seed.sql")


if __name__ == "__main__":

    # 1) The product p1 is deleted from Product and Stock.
    reset_db()
    run_txn(
        "1) Delete product p1 (ON DELETE CASCADE removes Stock rows)",
        [
            "DELETE FROM Product WHERE prodid = 'p1';"
        ]
    )

    # 2) The depot d1 is deleted from Depot and Stock.
    reset_db()
    run_txn(
        "2) Delete depot d1 (ON DELETE CASCADE removes Stock rows)",
        [
            "DELETE FROM Depot WHERE depid = 'd1';"
        ]
    )

    # 3) The product p1 changes its name to ppl in Product and Stock.
    # This is a primary key update; ON UPDATE CASCADE propagates into Stock.
    reset_db()
    run_txn(
        "3) Rename product p1 -> ppl (ON UPDATE CASCADE updates Stock.prodid)",
        [
            "UPDATE Product SET prodid = 'ppl' WHERE prodid = 'p1';"
        ]
    )

    # 4) The depot d1 changes its name to dd1 in Depot and Stock.
    reset_db()
    run_txn(
        "4) Rename depot d1 -> dd1 (ON UPDATE CASCADE updates Stock.depid)",
        [
            "UPDATE Depot SET depid = 'dd1' WHERE depid = 'd1';"
        ]
    )

    # 5) Add a product (p100, cd, 5) in Product and (p100, d2, 50) in Stock.
    reset_db()
    run_txn(
        "5) Insert Product(p100, cd, 5) and Stock(p100, d2, 50) (FK must succeed)",
        [
            "INSERT INTO Product (prodid, pname, price) VALUES ('p100', 'cd', 5.00);",
            "INSERT INTO Stock (prodid, depid, quantity) VALUES ('p100', 'd2', 50.00);"
        ]
    )

    # 6) Add a depot (d100, Chicago, 100) in Depot and (p1, d100, 100) in Stock.
    # Depot column is volume (not capacity).
    reset_db()
    run_txn(
        "6) Insert Depot(d100, Chicago, 100) and Stock(p1, d100, 100) (FK must succeed)",
        [
            "INSERT INTO Depot (depid, addr, volume) VALUES ('d100', 'Chicago', 100);",
            "INSERT INTO Stock (prodid, depid, quantity) VALUES ('p1', 'd100', 100.00);"
        ]
    )

    # ROLLBACK DEMO A (FK violation): forces rollback of entire transaction
    reset_db()
    run_txn(
        "ROLLBACK DEMO A: FK violation (Stock references a non-existent Depot)",
        [
            "INSERT INTO Product (prodid, pname, price) VALUES ('p999', 'bad', 1.00);",
            "INSERT INTO Stock (prodid, depid, quantity) VALUES ('p999', 'NO_DEPOT', 10.00);"
        ]
    )

    # ROLLBACK DEMO B (TRIGGER): requires triggers.sql to be installed.
    # Example trigger concept: prevent stock quantity from exceeding depot volume (or any rule you implemented).
    reset_db()
    run_txn(
        "ROLLBACK DEMO B: Trigger-enforced rule violation (forces rollback)",
        [
            # This should violate your trigger rule. Adjust values if your trigger uses a different threshold/rule.
            "INSERT INTO Stock (prodid, depid, quantity) VALUES ('p2', 'd1', 999999.00);"
        ]
    )
