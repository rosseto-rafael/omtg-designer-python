-- Validate the topological relationship between School_District and Bus_Stop
CREATE OR REPLACE TRIGGER val_top_rel_School_District_Bus_Stop
   BEFORE INSERT OR UPDATE ON Bus_Stop
   REFERENCING NEW AS NEW OLD AS OLD
   FOR EACH ROW
DECLARE
   w_rowid rowid;
BEGIN
   SELECT rowid INTO w_rowid
      FROM School_District w
      WHERE SDO_RELATE(w.geom, :NEW.geom, 'MASK=Contains') = 'TRUE' AND rownum <= 1;
EXCEPTION
   WHEN NO_DATA_FOUND THEN
      RAISE_APPLICATION_ERROR(-20001, 'Topological relationship between School_District and Bus_Stop Stop_ID = '||:NEW.Stop_ID||' is not Contains');
END;
/
