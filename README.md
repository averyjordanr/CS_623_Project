# CS623 Transactions Project (Avery)

## Infrastructure
- PostgreSQL
- Python (psycopg2)
- GitHub

## Description
This project demonstrates how a relational database preserves correctness and consistency using
referential integrity constraints, triggers, and explicit transaction control.

The database consists of three relations:
- Product
- Depot
- Stock

A Python script executes a sequence of transactions that modify these tables while enforcing
database rules. Each transaction is executed with explicit `COMMIT` and `ROLLBACK` logic to
demonstrate the ACID properties of database transactions:
- Atomicity
- Consistency
- Isolation
- Durability

## Reactive Constraints
This project uses multiple forms of reactive constraints:

### Declarative Constraints
- PRIMARY KEY constraints
- FOREIGN KEY constraints
- CHECK constraints
- ON DELETE CASCADE
- ON UPDATE CASCADE

These ensure that changes to `Product` or `Depot` automatically propagate to `Stock`, and that
invalid references cannot be inserted.

### Trigger-Based Constraints
A PostgreSQL trigger enforces a business rule:
- The total stock quantity for a product at a depot may not exceed the depot’s volume.

If this rule is violated, the trigger raises an exception and forces a transaction rollback.

## Transaction Demonstrations
The Python transaction demo executes the following transactions:

1. Delete product `p1` and cascade deletions to `Stock`
2. Delete depot `d1` and cascade deletions to `Stock`
3. Rename product `p1` → `ppl` and cascade updates to `Stock`
4. Rename depot `d1` → `dd1` and cascade updates to `Stock`
5. Insert a new product and corresponding stock record
6. Insert a new depot and corresponding stock record
7. Demonstrate rollback due to a foreign key violation
8. Demonstrate rollback due to a trigger-enforced rule violation

Each transaction shows the database state before execution, after execution (before commit),
and after commit or rollback, making the ACID properties explicit and observable.

## How to Run

1. Load the database schema, constraints, triggers, and seed data:
   ```bash
   psql -d postgres -f schema.sql
   psql -d postgres -f constraints.sql
   psql -d postgres -f triggers.sql
   psql -d postgres -f seed.sql

2. Run the transaction demo:
   ```bash
   python3 src/transactions.py
