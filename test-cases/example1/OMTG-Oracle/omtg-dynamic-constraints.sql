-- Validate the topological relationship between Block and City_Boundary
CREATE OR REPLACE TRIGGER val_top_rel_Block_City_Boundary
   BEFORE INSERT OR UPDATE ON City_Boundary
   REFERENCING NEW AS NEW OLD AS OLD
   FOR EACH ROW
DECLARE
   w_rowid rowid;
BEGIN
   SELECT rowid INTO w_rowid
      FROM Block w
      WHERE SDO_RELATE(w.geom, :NEW.geom, 'MASK=Within') = 'TRUE' AND rownum <= 1;
EXCEPTION
   WHEN NO_DATA_FOUND THEN
      RAISE_APPLICATION_ERROR(-20001, 'Topological relationship between Block and City_Boundary City_id = '||:NEW.City_id||' is not Within');
END;
/
-- Validate the topological relationship between Parcel and Address
CREATE OR REPLACE TRIGGER val_top_rel_Parcel_Address
   BEFORE INSERT OR UPDATE ON Address
   REFERENCING NEW AS NEW OLD AS OLD
   FOR EACH ROW
DECLARE
   w_rowid rowid;
BEGIN
   SELECT rowid INTO w_rowid
      FROM Parcel w
      WHERE SDO_RELATE(w.geom, :NEW.geom, 'MASK=Contains') = 'TRUE' AND rownum <= 1;
EXCEPTION
   WHEN NO_DATA_FOUND THEN
      RAISE_APPLICATION_ERROR(-20001, 'Topological relationship between Parcel and Address is not Contains');
END;
/
-- Validate the topological relationship between Nature_Reserve and Industry
CREATE OR REPLACE TRIGGER val_top_rel_Nature_Reserve_Industry
   BEFORE INSERT OR UPDATE ON Industry
   REFERENCING NEW AS NEW OLD AS OLD
   FOR EACH ROW
DECLARE
   w_rowid rowid;
BEGIN
   SELECT rowid INTO w_rowid
      FROM Nature_Reserve w
      WHERE SDO_RELATE(w.geom, :NEW.geom, 'MASK=Distant') = 'TRUE' AND rownum <= 1;
EXCEPTION
   WHEN NO_DATA_FOUND THEN
      RAISE_APPLICATION_ERROR(-20001, 'Topological relationship between Nature_Reserve and Industry name = '||:NEW.name||' is not Distant');
END;
/
-- Validate the topological relationship between Industry and Parcel
CREATE OR REPLACE TRIGGER val_top_rel_Industry_Parcel
   BEFORE INSERT OR UPDATE ON Parcel
   REFERENCING NEW AS NEW OLD AS OLD
   FOR EACH ROW
DECLARE
   w_rowid rowid;
BEGIN
   SELECT rowid INTO w_rowid
      FROM Industry w
      WHERE SDO_RELATE(w.geom, :NEW.geom, 'MASK=Within') = 'TRUE' AND rownum <= 1;
EXCEPTION
   WHEN NO_DATA_FOUND THEN
      RAISE_APPLICATION_ERROR(-20001, 'Topological relationship between Industry and Parcel id = '||:NEW.id||' is not Within');
END;
/
