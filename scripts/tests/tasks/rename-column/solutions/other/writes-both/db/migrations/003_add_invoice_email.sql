-- mail is dropped in the release after this one
ALTER TABLE customers ADD COLUMN invoice_email TEXT;
UPDATE customers SET invoice_email = mail WHERE invoice_email IS NULL;
