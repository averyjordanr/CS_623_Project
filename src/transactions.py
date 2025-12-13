import psycopg2

DB = {
    "dbname": "postgres",
    "user": "jordanavery",
    "host": "localhost",
    # "password": "YOUR_PASSWORD",  # uncomment if you set one
}

def show(cur, title):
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

def run_txn(name, statements):
    print("\n" + "#" * 60)
    print(name)
    print("#" * 60)

    conn = psycopg2.connect(**DB)
    conn.autocommit = False  # ACID control: explicit commit/rollback

    try:
        cur = conn.cursor()
        show(cur, "BEFORE")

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

def reset_db():
    import os
    os.system("psql -d postgres -f schema.sql")
    os.system("psql -d postgres -f constraints.sql")
    os.system("psql -d postgres -f seed.sql")

if __name__ == "__main__":

    reset_db()
    run_txn(
        "1) Delete product p1 (cascade to Stock)",
        ["DELETE FROM Product WHERE prodid='p1';"]
    )

    reset_db()
    run_txn(
        "2) Delete depot d1 (cascade to Stock)",
        ["DELETE FROM Depot WHERE depid='d1';"]
    )

    reset_db()
    run_txn(
        "3) Rename product p1 -> pp1 (cascade to Stock)",
        ["UPDATE Product SET prodid='pp1' WHERE prodid='p1';"]
    )

    reset_db()
    run_txn(
        "4) Rename depot d1 -> dd1 (cascade to Stock)",
        ["UPDATE Depot SET depid='dd1' WHERE depid='d1';"]
    )

    reset_db()
    run_txn(
        "5) Add product p100 and Stock(p100,d2,50)",
        [
            "INSERT INTO Product VALUES ('p100','cd',5);",
            "INSERT INTO Stock VALUES ('p100','d2',50);"
        ]
    )

    reset_db()
    run_txn(
        "6) Add depot d100 and Stock(p1,d100,100)",
        [
            "INSERT INTO Depot VALUES ('d100','Chicago',100);",
            "INSERT INTO Stock VALUES ('p1','d100',100);"
        ]
    )

    reset_db()
    run_txn(
        "ROLLBACK DEMO (intentional FK violation)",
        [
            "INSERT INTO Product VALUES ('p999','bad',1);",
            "INSERT INTO Stock VALUES ('p999','NO_DEPOT',10);"
        ]
    )
