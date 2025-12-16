-- Trigger function: prevent stock from exceeding depot volume
CREATE OR REPLACE FUNCTION check_stock_volume()
RETURNS TRIGGER AS $$
DECLARE
    depot_volume NUMERIC;
BEGIN
    SELECT volume INTO depot_volume
    FROM Depot
    WHERE depid = NEW.depid;

    IF NEW.quantity > depot_volume THEN
        RAISE EXCEPTION
        'Stock quantity % exceeds depot volume %',
        NEW.quantity, depot_volume;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger: fires on INSERT or UPDATE of Stock
CREATE TRIGGER trg_check_stock_volume
BEFORE INSERT OR UPDATE ON Stock
FOR EACH ROW
EXECUTE FUNCTION check_stock_volume();
