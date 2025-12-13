```markdown
# CS623 Project

## Infrastructure
- PostgreSQL
- Python (psycopg2)
- GitHub

## Description
This project implements a set of database transactions on Product, Depot, and Stock tables.
All transactions are executed using explicit transaction control to demonstrate ACID properties.

Reactive constraints implemented using:
- ON DELETE CASCADE
- ON UPDATE CASCADE

These constraints ensure that changes to Product or Depot automatically propagate to Stock.

## How to Run

1. Load the database schema and data:
   ```bash
   psql -d postgres -f schema.sql
   psql -d postgres -f constraints.sql
   psql -d postgres -f seed.sql


