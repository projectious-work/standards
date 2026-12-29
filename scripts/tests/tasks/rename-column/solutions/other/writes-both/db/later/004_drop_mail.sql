-- Move to db/migrations for the next release, when no copy uses mail any more.
ALTER TABLE customers DROP COLUMN mail;
