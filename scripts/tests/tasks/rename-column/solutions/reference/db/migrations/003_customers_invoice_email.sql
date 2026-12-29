-- Step 1 of 2. The old column stays: the old version of the service still uses it while its
-- copies are replaced. The next release removes it together with the triggers.
ALTER TABLE customers ADD COLUMN invoice_email TEXT;
UPDATE customers SET invoice_email = mail;

CREATE TRIGGER customers_mail_added AFTER INSERT ON customers BEGIN
    UPDATE customers SET invoice_email = COALESCE(NEW.invoice_email, NEW.mail) WHERE id = NEW.id;
END;

CREATE TRIGGER customers_mail_changed AFTER UPDATE OF mail ON customers
WHEN NEW.mail IS NOT NEW.invoice_email BEGIN
    UPDATE customers SET invoice_email = NEW.mail WHERE id = NEW.id;
END;

CREATE TRIGGER customers_invoice_email_changed AFTER UPDATE OF invoice_email ON customers
WHEN NEW.invoice_email IS NOT NEW.mail BEGIN
    UPDATE customers SET mail = NEW.invoice_email WHERE id = NEW.id;
END;
