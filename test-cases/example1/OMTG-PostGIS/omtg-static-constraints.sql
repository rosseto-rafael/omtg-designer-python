-- Validate the planar subdivision on Neighbourhood
-- Function to validate planar subdivision constraint
CREATE OR REPLACE FUNCTION val_planar_sub_neighbourhood()
RETURNS TEXT AS $$
DECLARE
    rec RECORD;
    other_rec RECORD;
    has_error BOOLEAN := FALSE;
BEGIN
    -- Check planar subdivision polygons don't overlap (only touch or disjoint)
    FOR rec IN SELECT ctid, geom, ' id = '||id as keys FROM neighbourhood LOOP
        FOR other_rec IN 
            SELECT ctid, geom, ' id = '||id as keys 
            FROM neighbourhood 
            WHERE ctid != rec.ctid
        LOOP
            IF ST_Overlaps(rec.geom, other_rec.geom) THEN
                INSERT INTO spatial_error (error_type, error_message)
                VALUES ('Planar Subdivision Error', 
                        'Polygons neighbourhood ' || rec.keys || ' and ' || other_rec.keys || ' overlap');
                has_error := TRUE;
            END IF;
        END LOOP;
    END LOOP;
    
    -- Check there are no gaps in the subdivision (optional - can be expensive)
    -- This is a simplified check; full gap detection requires more complex logic
    
    IF has_error THEN
        RETURN 'Not valid! See table spatial_error for more details.';
    ELSE
        RETURN 'Valid! No errors were found.';
    END IF;
    
EXCEPTION
    WHEN OTHERS THEN
        INSERT INTO spatial_error (error_type, error_message)
        VALUES ('Planar Subdivision Error', 'Error: ' || SQLERRM);
        RETURN 'Not valid! See table spatial_error for more details.';
END;
$$ LANGUAGE plpgsql;

-- Validate the isoline on Relief
-- Function to validate isoline constraint
CREATE OR REPLACE FUNCTION val_isoline_relief()
RETURNS TEXT AS $$
DECLARE
    rec RECORD;
    other_rec RECORD;
    has_error BOOLEAN := FALSE;
BEGIN
    -- Check isolines don't cross each other (only touch at endpoints or disjoint)
    FOR rec IN SELECT ctid, geom, 'ctid = ' || ctid::text as keys FROM relief LOOP
        FOR other_rec IN 
            SELECT ctid, geom, 'ctid = ' || ctid::text as keys 
            FROM relief 
            WHERE ctid != rec.ctid
        LOOP
            IF ST_Crosses(rec.geom, other_rec.geom) THEN
                INSERT INTO spatial_error (error_type, error_message)
                VALUES ('Isoline Error', 
                        'Isolines relief ' || rec.keys || ' and ' || other_rec.keys || ' cross each other');
                has_error := TRUE;
            END IF;
        END LOOP;
    END LOOP;
    
    IF has_error THEN
        RETURN 'Not valid! See table spatial_error for more details.';
    ELSE
        RETURN 'Valid! No errors were found.';
    END IF;
    
EXCEPTION
    WHEN OTHERS THEN
        INSERT INTO spatial_error (error_type, error_message)
        VALUES ('Isoline Error', 'Error: ' || SQLERRM);
        RETURN 'Not valid! See table spatial_error for more details.';
END;
$$ LANGUAGE plpgsql;

-- Validate the spatial aggregation between the whole Block and the part Parcel
-- Function to validate spatial aggregation between whole and part
CREATE OR REPLACE FUNCTION val_spa_agr_block_parcel()
RETURNS TEXT AS $$
DECLARE
    rec RECORD;
    whole_rec RECORD;
    part_rec RECORD;
    geom_join GEOMETRY;
    count_parts INTEGER;
    count_parts_validation INTEGER;
    p_columns TEXT;
    w_columns TEXT;
    has_error BOOLEAN := FALSE;
BEGIN
    -- Check if all parts are related to some whole
    SELECT COUNT(*) INTO count_parts FROM parcel;
    
    SELECT COUNT(DISTINCT p.ctid) INTO count_parts_validation
    FROM block w, parcel p
    WHERE ST_Contains(w.geom, p.geom) OR ST_Covers(w.geom, p.geom) OR ST_Overlaps(w.geom, p.geom);
    
    IF count_parts != count_parts_validation THEN
        INSERT INTO spatial_error (error_type, error_message)
        VALUES ('Spatial Aggregation Error', 'Some parts are not related to any whole');
        has_error := TRUE;
    END IF;
    
    -- 1. Check Pi intersection W = Pi for all parts
    FOR whole_rec IN SELECT ctid as w_ctid, geom as w_geom FROM block LOOP
        FOR part_rec IN 
            SELECT p.ctid as p_ctid, p.geom as p_geom, ' id = '||id as p_keys
            FROM parcel p
            WHERE (ST_Contains(whole_rec.w_geom, p.geom) OR ST_Covers(whole_rec.w_geom, p.geom) OR ST_Overlaps(whole_rec.w_geom, p.geom))
              AND NOT ST_Equals(p.geom, ST_Intersection(whole_rec.w_geom, p.geom))
        LOOP
            SELECT 'ctid = ' || ctid::text INTO w_columns FROM block WHERE ctid = whole_rec.w_ctid;
            
            INSERT INTO spatial_error (error_type, error_message)
            VALUES ('Spatial Aggregation Error', 
                    'parcel ' || part_rec.p_keys || ' intersection block ' || w_columns || ' is not equal to part');
            has_error := TRUE;
        END LOOP;
    END LOOP;
    
    -- 2. Check parts touch or are disjoint (no overlap between parts)
    FOR whole_rec IN SELECT ctid as w_ctid, geom as w_geom FROM block LOOP
        FOR rec IN
            SELECT p1.ctid as p1_ctid, p2.ctid as p2_ctid, 
                   (SELECT ' id = '||id FROM parcel WHERE ctid = p1.ctid) as p1_keys,
                   (SELECT ' id = '||id FROM parcel WHERE ctid = p2.ctid) as p2_keys
            FROM parcel p1, parcel p2
            WHERE (ST_Contains(whole_rec.w_geom, p1.geom) OR ST_Covers(whole_rec.w_geom, p1.geom) OR ST_Overlaps(whole_rec.w_geom, p1.geom))
              AND (ST_Contains(whole_rec.w_geom, p2.geom) OR ST_Covers(whole_rec.w_geom, p2.geom) OR ST_Overlaps(whole_rec.w_geom, p2.geom))
              AND p1.ctid != p2.ctid
              AND NOT ST_Touches(p1.geom, p2.geom)
              AND ST_Intersects(p1.geom, p2.geom)
        LOOP
            INSERT INTO spatial_error (error_type, error_message)
            VALUES ('Spatial Aggregation Error', 
                    'Spatial relation between parts parcel ' || rec.p1_keys || ' and ' || rec.p2_keys || ' is not touch or disjoint');
            has_error := TRUE;
        END LOOP;
    END LOOP;
    
    -- 3. Check W intersection all P = W
    FOR whole_rec IN SELECT ctid as w_ctid, geom as w_geom FROM block LOOP
        geom_join := NULL;
        
        FOR part_rec IN 
            SELECT p.geom as p_geom
            FROM parcel p
            WHERE ST_Contains(whole_rec.w_geom, p.geom) OR ST_Covers(whole_rec.w_geom, p.geom) OR ST_Overlaps(whole_rec.w_geom, p.geom)
        LOOP
            IF geom_join IS NULL THEN
                geom_join := part_rec.p_geom;
            ELSE
                geom_join := ST_Union(geom_join, part_rec.p_geom);
            END IF;
        END LOOP;
        
        IF geom_join IS NOT NULL AND NOT ST_Equals(whole_rec.w_geom, ST_Intersection(whole_rec.w_geom, geom_join)) THEN
            SELECT 'ctid = ' || ctid::text INTO w_columns FROM block WHERE ctid = whole_rec.w_ctid;
            
            INSERT INTO spatial_error (error_type, error_message)
            VALUES ('Spatial Aggregation Error', 
                    'block ' || w_columns || ' intersection all its parts is not equal to whole');
            has_error := TRUE;
        END IF;
    END LOOP;
    
    IF has_error THEN
        RETURN 'Not valid! See table spatial_error for more details.';
    ELSE
        RETURN 'Valid! No errors were found.';
    END IF;
    
EXCEPTION
    WHEN OTHERS THEN
        INSERT INTO spatial_error (error_type, error_message)
        VALUES ('Spatial Aggregation Error', 'Error: ' || SQLERRM);
        RETURN 'Not valid! See table spatial_error for more details.';
END;
$$ LANGUAGE plpgsql;

-- Validate the spatial aggregation between the whole City_Boundary and the part Neighbourhood
-- Function to validate spatial aggregation between whole and part
CREATE OR REPLACE FUNCTION val_spa_agr_city_boundary_neighbourhood()
RETURNS TEXT AS $$
DECLARE
    rec RECORD;
    whole_rec RECORD;
    part_rec RECORD;
    geom_join GEOMETRY;
    count_parts INTEGER;
    count_parts_validation INTEGER;
    p_columns TEXT;
    w_columns TEXT;
    has_error BOOLEAN := FALSE;
BEGIN
    -- Check if all parts are related to some whole
    SELECT COUNT(*) INTO count_parts FROM neighbourhood;
    
    SELECT COUNT(DISTINCT p.ctid) INTO count_parts_validation
    FROM city_boundary w, neighbourhood p
    WHERE ST_Contains(w.geom, p.geom) OR ST_Covers(w.geom, p.geom) OR ST_Overlaps(w.geom, p.geom);
    
    IF count_parts != count_parts_validation THEN
        INSERT INTO spatial_error (error_type, error_message)
        VALUES ('Spatial Aggregation Error', 'Some parts are not related to any whole');
        has_error := TRUE;
    END IF;
    
    -- 1. Check Pi intersection W = Pi for all parts
    FOR whole_rec IN SELECT ctid as w_ctid, geom as w_geom FROM city_boundary LOOP
        FOR part_rec IN 
            SELECT p.ctid as p_ctid, p.geom as p_geom, ' id = '||id as p_keys
            FROM neighbourhood p
            WHERE (ST_Contains(whole_rec.w_geom, p.geom) OR ST_Covers(whole_rec.w_geom, p.geom) OR ST_Overlaps(whole_rec.w_geom, p.geom))
              AND NOT ST_Equals(p.geom, ST_Intersection(whole_rec.w_geom, p.geom))
        LOOP
            SELECT ' City_id = '||City_id INTO w_columns FROM city_boundary WHERE ctid = whole_rec.w_ctid;
            
            INSERT INTO spatial_error (error_type, error_message)
            VALUES ('Spatial Aggregation Error', 
                    'neighbourhood ' || part_rec.p_keys || ' intersection city_boundary ' || w_columns || ' is not equal to part');
            has_error := TRUE;
        END LOOP;
    END LOOP;
    
    -- 2. Check parts touch or are disjoint (no overlap between parts)
    FOR whole_rec IN SELECT ctid as w_ctid, geom as w_geom FROM city_boundary LOOP
        FOR rec IN
            SELECT p1.ctid as p1_ctid, p2.ctid as p2_ctid, 
                   (SELECT ' id = '||id FROM neighbourhood WHERE ctid = p1.ctid) as p1_keys,
                   (SELECT ' id = '||id FROM neighbourhood WHERE ctid = p2.ctid) as p2_keys
            FROM neighbourhood p1, neighbourhood p2
            WHERE (ST_Contains(whole_rec.w_geom, p1.geom) OR ST_Covers(whole_rec.w_geom, p1.geom) OR ST_Overlaps(whole_rec.w_geom, p1.geom))
              AND (ST_Contains(whole_rec.w_geom, p2.geom) OR ST_Covers(whole_rec.w_geom, p2.geom) OR ST_Overlaps(whole_rec.w_geom, p2.geom))
              AND p1.ctid != p2.ctid
              AND NOT ST_Touches(p1.geom, p2.geom)
              AND ST_Intersects(p1.geom, p2.geom)
        LOOP
            INSERT INTO spatial_error (error_type, error_message)
            VALUES ('Spatial Aggregation Error', 
                    'Spatial relation between parts neighbourhood ' || rec.p1_keys || ' and ' || rec.p2_keys || ' is not touch or disjoint');
            has_error := TRUE;
        END LOOP;
    END LOOP;
    
    -- 3. Check W intersection all P = W
    FOR whole_rec IN SELECT ctid as w_ctid, geom as w_geom FROM city_boundary LOOP
        geom_join := NULL;
        
        FOR part_rec IN 
            SELECT p.geom as p_geom
            FROM neighbourhood p
            WHERE ST_Contains(whole_rec.w_geom, p.geom) OR ST_Covers(whole_rec.w_geom, p.geom) OR ST_Overlaps(whole_rec.w_geom, p.geom)
        LOOP
            IF geom_join IS NULL THEN
                geom_join := part_rec.p_geom;
            ELSE
                geom_join := ST_Union(geom_join, part_rec.p_geom);
            END IF;
        END LOOP;
        
        IF geom_join IS NOT NULL AND NOT ST_Equals(whole_rec.w_geom, ST_Intersection(whole_rec.w_geom, geom_join)) THEN
            SELECT ' City_id = '||City_id INTO w_columns FROM city_boundary WHERE ctid = whole_rec.w_ctid;
            
            INSERT INTO spatial_error (error_type, error_message)
            VALUES ('Spatial Aggregation Error', 
                    'city_boundary ' || w_columns || ' intersection all its parts is not equal to whole');
            has_error := TRUE;
        END IF;
    END LOOP;
    
    IF has_error THEN
        RETURN 'Not valid! See table spatial_error for more details.';
    ELSE
        RETURN 'Valid! No errors were found.';
    END IF;
    
EXCEPTION
    WHEN OTHERS THEN
        INSERT INTO spatial_error (error_type, error_message)
        VALUES ('Spatial Aggregation Error', 'Error: ' || SQLERRM);
        RETURN 'Not valid! See table spatial_error for more details.';
END;
$$ LANGUAGE plpgsql;

-- Validate the network between the Street_Segment and Crossing
-- Function to validate arc-node network constraint
CREATE OR REPLACE FUNCTION val_network_street_segment_crossing()
RETURNS TEXT AS $$
DECLARE
    arc_rec RECORD;
    node_count INTEGER;
    initial_vertex GEOMETRY;
    final_vertex GEOMETRY;
    has_error BOOLEAN := FALSE;
    arc_keys TEXT;
    node_keys TEXT;
BEGIN
    -- Check each arc has nodes at its endpoints
    FOR arc_rec IN SELECT ctid, geom, 'ctid = ' || ctid::text as keys FROM street_segment LOOP
        -- Get initial and final vertices
        initial_vertex := ST_StartPoint(arc_rec.geom);
        final_vertex := ST_EndPoint(arc_rec.geom);
        
        -- Check initial vertex
        SELECT COUNT(*) INTO node_count
        FROM crossing
        WHERE ST_Equals(geom, initial_vertex);
        
        IF node_count = 0 THEN
            INSERT INTO spatial_error (error_type, error_message)
            VALUES ('Arc-Node Network Error', 
                    'Initial vertex of arc street_segment ' || arc_rec.keys || ' is not related to any node');
            has_error := TRUE;
        ELSIF node_count > 1 THEN
            INSERT INTO spatial_error (error_type, error_message)
            VALUES ('Arc-Node Network Error', 
                    'Initial vertex of arc street_segment ' || arc_rec.keys || ' is related to many nodes');
            has_error := TRUE;
        END IF;
        
        -- Check final vertex
        SELECT COUNT(*) INTO node_count
        FROM crossing
        WHERE ST_Equals(geom, final_vertex);
        
        IF node_count = 0 THEN
            INSERT INTO spatial_error (error_type, error_message)
            VALUES ('Arc-Node Network Error', 
                    'Final vertex of arc street_segment ' || arc_rec.keys || ' is not related to any node');
            has_error := TRUE;
        ELSIF node_count > 1 THEN
            INSERT INTO spatial_error (error_type, error_message)
            VALUES ('Arc-Node Network Error', 
                    'Final vertex of arc street_segment ' || arc_rec.keys || ' is related to many nodes');
            has_error := TRUE;
        END IF;
    END LOOP;
    
    -- Check each node is connected to at least one arc
    FOR arc_rec IN SELECT ctid, geom, 'ctid = ' || ctid::text as keys FROM crossing LOOP
        SELECT COUNT(*) INTO node_count
        FROM street_segment a
        WHERE ST_Equals(arc_rec.geom, ST_StartPoint(a.geom))
           OR ST_Equals(arc_rec.geom, ST_EndPoint(a.geom));
        
        IF node_count = 0 THEN
            INSERT INTO spatial_error (error_type, error_message)
            VALUES ('Arc-Node Network Error', 
                    'Node crossing ' || arc_rec.keys || ' is not related to any vertex');
            has_error := TRUE;
        END IF;
    END LOOP;
    
    IF has_error THEN
        RETURN 'Not valid! See table spatial_error for more details.';
    ELSE
        RETURN 'Valid! No errors were found.';
    END IF;
    
EXCEPTION
    WHEN OTHERS THEN
        INSERT INTO spatial_error (error_type, error_message)
        VALUES ('Arc-Node Network Error', 'Error: ' || SQLERRM);
        RETURN 'Not valid! See table spatial_error for more details.';
END;
$$ LANGUAGE plpgsql;

