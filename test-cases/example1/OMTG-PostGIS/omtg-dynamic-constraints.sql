-- Validate the topological relationship between Block and City_Boundary
-- Trigger function to validate topological relationship
CREATE OR REPLACE FUNCTION trg_val_top_rel_block_city_boundary_func()
RETURNS TRIGGER AS $$
DECLARE
    found_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO found_count
    FROM block a
    WHERE ST_Within(a.geom, NEW.geom)
    LIMIT 1;
    
    IF found_count = 0 THEN
        RAISE EXCEPTION 'Topological relationship between block and city_boundary (City_id = %) is not within', NEW.City_id;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create trigger
DROP TRIGGER IF EXISTS trg_val_top_rel_block_city_boundary ON city_boundary;
CREATE TRIGGER trg_val_top_rel_block_city_boundary
    BEFORE INSERT OR UPDATE ON city_boundary
    FOR EACH ROW
    EXECUTE FUNCTION trg_val_top_rel_block_city_boundary_func();

-- Validate the topological relationship between Parcel and Address
-- Trigger function to validate topological relationship
CREATE OR REPLACE FUNCTION trg_val_top_rel_parcel_address_func()
RETURNS TRIGGER AS $$
DECLARE
    found_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO found_count
    FROM parcel a
    WHERE ST_Contains(a.geom, NEW.geom)
    LIMIT 1;
    
    IF found_count = 0 THEN
        RAISE EXCEPTION 'Topological relationship between parcel and address () is not contains';
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create trigger
DROP TRIGGER IF EXISTS trg_val_top_rel_parcel_address ON address;
CREATE TRIGGER trg_val_top_rel_parcel_address
    BEFORE INSERT OR UPDATE ON address
    FOR EACH ROW
    EXECUTE FUNCTION trg_val_top_rel_parcel_address_func();

-- Validate the topological relationship DISTANT between Nature_Reserve and Industry
-- Trigger function to validate DISTANT topological relationship
CREATE OR REPLACE FUNCTION trg_val_top_rel_nature_reserve_industry_distant_func()
RETURNS TRIGGER AS $$
DECLARE
    found_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO found_count
    FROM nature_reserve a
    WHERE NOT ST_DWithin(a.geom, NEW.geom, 800)
    LIMIT 1;
    
    IF found_count = 0 THEN
        RAISE EXCEPTION 'Topological relationship DISTANT between nature_reserve and industry (name = %) is not satisfied (distance=800)', NEW.name;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create trigger
DROP TRIGGER IF EXISTS trg_val_top_rel_nature_reserve_industry_distant ON industry;
CREATE TRIGGER trg_val_top_rel_nature_reserve_industry_distant
    BEFORE INSERT OR UPDATE ON industry
    FOR EACH ROW
    EXECUTE FUNCTION trg_val_top_rel_nature_reserve_industry_distant_func();

-- Validate the topological relationship between Industry and Parcel
-- Trigger function to validate topological relationship
CREATE OR REPLACE FUNCTION trg_val_top_rel_industry_parcel_func()
RETURNS TRIGGER AS $$
DECLARE
    found_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO found_count
    FROM industry a
    WHERE ST_Within(a.geom, NEW.geom)
    LIMIT 1;
    
    IF found_count = 0 THEN
        RAISE EXCEPTION 'Topological relationship between industry and parcel (id = %) is not within', NEW.id;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create trigger
DROP TRIGGER IF EXISTS trg_val_top_rel_industry_parcel ON parcel;
CREATE TRIGGER trg_val_top_rel_industry_parcel
    BEFORE INSERT OR UPDATE ON parcel
    FOR EACH ROW
    EXECUTE FUNCTION trg_val_top_rel_industry_parcel_func();

