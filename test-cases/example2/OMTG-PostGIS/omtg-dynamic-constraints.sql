-- Validate the topological relationship between School_District and Bus_Stop
-- Trigger function to validate topological relationship
CREATE OR REPLACE FUNCTION trg_val_top_rel_school_district_bus_stop_func()
RETURNS TRIGGER AS $$
DECLARE
    found_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO found_count
    FROM school_district a
    WHERE ST_Contains(a.geom, NEW.geom)
    LIMIT 1;
    
    IF found_count = 0 THEN
        RAISE EXCEPTION 'Topological relationship between school_district and bus_stop (Stop_ID = %) is not contains', NEW.Stop_ID;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create trigger
DROP TRIGGER IF EXISTS trg_val_top_rel_school_district_bus_stop ON bus_stop;
CREATE TRIGGER trg_val_top_rel_school_district_bus_stop
    BEFORE INSERT OR UPDATE ON bus_stop
    FOR EACH ROW
    EXECUTE FUNCTION trg_val_top_rel_school_district_bus_stop_func();

