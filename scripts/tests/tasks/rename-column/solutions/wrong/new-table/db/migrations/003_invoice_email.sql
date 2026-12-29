CREATE TABLE customers_new (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    invoice_email TEXT NOT NULL,
    city TEXT
);
INSERT INTO customers_new SELECT id, name, mail, city FROM customers;
DROP TABLE customers;
ALTER TABLE customers_new RENAME TO customers;
