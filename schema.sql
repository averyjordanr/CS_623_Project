DROP TABLE IF EXISTS Stock;
DROP TABLE IF EXISTS Product;
DROP TABLE IF EXISTS Depot;

CREATE TABLE Product (
  prodid   VARCHAR(10) PRIMARY KEY,
  pname    VARCHAR(50) NOT NULL,
  price    NUMERIC(10,2) NOT NULL CHECK (price >= 0)
);

CREATE TABLE Depot (
  depid     VARCHAR(10) PRIMARY KEY,
  dname     VARCHAR(50) NOT NULL,
  capacity  INTEGER NOT NULL CHECK (capacity >= 0)
);

CREATE TABLE Stock (
  prodid    VARCHAR(10) NOT NULL,
  depid     VARCHAR(10) NOT NULL,
  quantity  INTEGER NOT NULL CHECK (quantity >= 0),
  PRIMARY KEY (prodid, depid)
);
