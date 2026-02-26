-- Create table Bus_Line
CREATE TABLE Bus_Line (
  Line_number INTEGER,
  Description VARCHAR2(50),
  Operator VARCHAR2(20),
  CONSTRAINT pk_Bus_Line PRIMARY KEY (Line_number)
);
/
-- Create table Bus_Route_Segment
CREATE TABLE Bus_Route_Segment (
  Traverse_time TIMESTAMP,
  Segment_Number INTEGER,
  geom MDSYS.SDO_GEOMETRY
);
/
-- Insert the geom column of Bus_Route_Segment into metadata table USER_SDO_GEOM_METADATA
INSERT INTO USER_SDO_GEOM_METADATA (TABLE_NAME, COLUMN_NAME, DIMINFO, SRID)
  VALUES ('Bus_Route_Segment', 'geom',
    MDSYS.SDO_DIM_ARRAY
      (MDSYS.SDO_DIM_ELEMENT('X', -180.000000000, 180.000000000, 0.005),
      MDSYS.SDO_DIM_ELEMENT('Y', -90.000000000, 90.000000000, 0.005)),
    '29100');
/
-- Create the spatial index on geom column of Bus_Route_Segment
CREATE INDEX SIDX_Bus_Route_Segment ON Bus_Route_Segment(geom)
  INDEXTYPE IS MDSYS.SPATIAL_INDEX
  PARAMETERS ('SDO_INDX_DIMS=2, LAYER_GTYPE=LINESTRING');
/
-- Create table Bus_Stop
CREATE TABLE Bus_Stop (
  Stop_ID INTEGER,
  Shelter_type VARCHAR2(50),
  geom MDSYS.SDO_GEOMETRY,
  CONSTRAINT pk_Bus_Stop PRIMARY KEY (Stop_ID)
);
/
-- Insert the geom column of Bus_Stop into metadata table USER_SDO_GEOM_METADATA
INSERT INTO USER_SDO_GEOM_METADATA (TABLE_NAME, COLUMN_NAME, DIMINFO, SRID)
  VALUES ('Bus_Stop', 'geom',
    MDSYS.SDO_DIM_ARRAY
      (MDSYS.SDO_DIM_ELEMENT('X', -180.000000000, 180.000000000, 0.005),
      MDSYS.SDO_DIM_ELEMENT('Y', -90.000000000, 90.000000000, 0.005)),
    '29100');
/
-- Create the spatial index on geom column of Bus_Stop
CREATE INDEX SIDX_Bus_Stop ON Bus_Stop(geom)
  INDEXTYPE IS MDSYS.SPATIAL_INDEX
  PARAMETERS ('SDO_INDX_DIMS=2, LAYER_GTYPE=POINT');
/
-- Create table School_District
CREATE TABLE School_District (
  District_name VARCHAR2(50),
  School_Capacity INTEGER,
  geom MDSYS.SDO_GEOMETRY,
  CONSTRAINT pk_School_District PRIMARY KEY (District_name)
);
/
-- Insert the geom column of School_District into metadata table USER_SDO_GEOM_METADATA
INSERT INTO USER_SDO_GEOM_METADATA (TABLE_NAME, COLUMN_NAME, DIMINFO, SRID)
  VALUES ('School_District', 'geom',
    MDSYS.SDO_DIM_ARRAY
      (MDSYS.SDO_DIM_ELEMENT('X', -180.000000000, 180.000000000, 0.005),
      MDSYS.SDO_DIM_ELEMENT('Y', -90.000000000, 90.000000000, 0.005)),
    '29100');
/
-- Create the spatial index on geom column of School_District
CREATE INDEX SIDX_School_District ON School_District(geom)
  INDEXTYPE IS MDSYS.SPATIAL_INDEX
  PARAMETERS ('SDO_INDX_DIMS=2, LAYER_GTYPE=POLYGON');
/
-- Create the Spatial_error table to contains spatial integrity constraint error messages
CREATE TABLE Spatial_error (
  type VARCHAR2(100),
  error VARCHAR2(500)
);
/
-- Add new column (foreign key) on table Bus_Route_Segment due conventional-relationship-Bus_Line-Includes-Bus_Route_Segment
ALTER TABLE Bus_Route_Segment ADD (
  Bus_Line_Line_number INTEGER
);
/
-- Add foreign key constraint on table Bus_Route_Segment due conventional-relationship-Bus_Line-Includes-Bus_Route_Segment
ALTER TABLE Bus_Route_Segment ADD
  CONSTRAINT fk_Bus_Route_Segment_ref_Bus_Line
  FOREIGN KEY (Bus_Line_Line_number)
  REFERENCES Bus_Line(Line_number);
/
