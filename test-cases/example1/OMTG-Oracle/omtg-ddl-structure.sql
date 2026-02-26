-- Create table Thoroughfare
CREATE TABLE Thoroughfare (
  name VARCHAR2(50),
  speed_limit INTEGER,
  CONSTRAINT pk_Thoroughfare PRIMARY KEY (name)
);
/
-- Create table Address
CREATE TABLE Address (
  number INTEGER,
  geom MDSYS.SDO_GEOMETRY
);
/
-- Insert the geom column of Address into metadata table USER_SDO_GEOM_METADATA
INSERT INTO USER_SDO_GEOM_METADATA (TABLE_NAME, COLUMN_NAME, DIMINFO, SRID)
  VALUES ('Address', 'geom',
    MDSYS.SDO_DIM_ARRAY
      (MDSYS.SDO_DIM_ELEMENT('X', -180.000000000, 180.000000000, 0.005),
      MDSYS.SDO_DIM_ELEMENT('Y', -90.000000000, 90.000000000, 0.005)),
    '29100');
/
-- Create the spatial index on geom column of Address
CREATE INDEX SIDX_Address ON Address(geom)
  INDEXTYPE IS MDSYS.SPATIAL_INDEX
  PARAMETERS ('SDO_INDX_DIMS=2, LAYER_GTYPE=POINT');
/
-- Create table Parcel
CREATE TABLE Parcel (
  id INTEGER,
  size INTEGER,
  geom MDSYS.SDO_GEOMETRY,
  CONSTRAINT pk_Parcel PRIMARY KEY (id)
);
/
-- Insert the geom column of Parcel into metadata table USER_SDO_GEOM_METADATA
INSERT INTO USER_SDO_GEOM_METADATA (TABLE_NAME, COLUMN_NAME, DIMINFO, SRID)
  VALUES ('Parcel', 'geom',
    MDSYS.SDO_DIM_ARRAY
      (MDSYS.SDO_DIM_ELEMENT('X', -180.000000000, 180.000000000, 0.005),
      MDSYS.SDO_DIM_ELEMENT('Y', -90.000000000, 90.000000000, 0.005)),
    '29100');
/
-- Create the spatial index on geom column of Parcel
CREATE INDEX SIDX_Parcel ON Parcel(geom)
  INDEXTYPE IS MDSYS.SPATIAL_INDEX
  PARAMETERS ('SDO_INDX_DIMS=2, LAYER_GTYPE=POLYGON');
/
-- Create table Crossing
CREATE TABLE Crossing (
  geom MDSYS.SDO_GEOMETRY
);
/
-- Insert the geom column of Crossing into metadata table USER_SDO_GEOM_METADATA
INSERT INTO USER_SDO_GEOM_METADATA (TABLE_NAME, COLUMN_NAME, DIMINFO, SRID)
  VALUES ('Crossing', 'geom',
    MDSYS.SDO_DIM_ARRAY
      (MDSYS.SDO_DIM_ELEMENT('X', -180.000000000, 180.000000000, 0.005),
      MDSYS.SDO_DIM_ELEMENT('Y', -90.000000000, 90.000000000, 0.005)),
    '29100');
/
-- Create the spatial index on geom column of Crossing
CREATE INDEX SIDX_Crossing ON Crossing(geom)
  INDEXTYPE IS MDSYS.SPATIAL_INDEX
  PARAMETERS ('SDO_INDX_DIMS=2, LAYER_GTYPE=POINT');
/
-- Create table Industry
CREATE TABLE Industry (
  name VARCHAR2(50),
  production_type VARCHAR2(50),
  geom MDSYS.SDO_GEOMETRY,
  CONSTRAINT pk_Industry PRIMARY KEY (name)
);
/
-- Insert the geom column of Industry into metadata table USER_SDO_GEOM_METADATA
INSERT INTO USER_SDO_GEOM_METADATA (TABLE_NAME, COLUMN_NAME, DIMINFO, SRID)
  VALUES ('Industry', 'geom',
    MDSYS.SDO_DIM_ARRAY
      (MDSYS.SDO_DIM_ELEMENT('X', -180.000000000, 180.000000000, 0.005),
      MDSYS.SDO_DIM_ELEMENT('Y', -90.000000000, 90.000000000, 0.005)),
    '29100');
/
-- Create the spatial index on geom column of Industry
CREATE INDEX SIDX_Industry ON Industry(geom)
  INDEXTYPE IS MDSYS.SPATIAL_INDEX
  PARAMETERS ('SDO_INDX_DIMS=2, LAYER_GTYPE=POINT');
/
-- Create table Street_Segment
CREATE TABLE Street_Segment (
  paviment VARCHAR2(50),
  geom MDSYS.SDO_GEOMETRY
);
/
-- Insert the geom column of Street_Segment into metadata table USER_SDO_GEOM_METADATA
INSERT INTO USER_SDO_GEOM_METADATA (TABLE_NAME, COLUMN_NAME, DIMINFO, SRID)
  VALUES ('Street_Segment', 'geom',
    MDSYS.SDO_DIM_ARRAY
      (MDSYS.SDO_DIM_ELEMENT('X', -180.000000000, 180.000000000, 0.005),
      MDSYS.SDO_DIM_ELEMENT('Y', -90.000000000, 90.000000000, 0.005)),
    '29100');
/
-- Create the spatial index on geom column of Street_Segment
CREATE INDEX SIDX_Street_Segment ON Street_Segment(geom)
  INDEXTYPE IS MDSYS.SPATIAL_INDEX
  PARAMETERS ('SDO_INDX_DIMS=2, LAYER_GTYPE=LINESTRING');
/
-- Create table Neighbourhood
CREATE TABLE Neighbourhood (
  id INTEGER,
  name VARCHAR2(50),
  geom MDSYS.SDO_GEOMETRY,
  CONSTRAINT pk_Neighbourhood PRIMARY KEY (id)
);
/
-- Create the Spatial_error table to contains spatial integrity constraint error messages
CREATE TABLE Spatial_error (
  type VARCHAR2(100),
  error VARCHAR2(500)
);
/
-- Insert the geom column of Neighbourhood into metadata table USER_SDO_GEOM_METADATA
INSERT INTO USER_SDO_GEOM_METADATA (TABLE_NAME, COLUMN_NAME, DIMINFO, SRID)
  VALUES ('Neighbourhood', 'geom',
    MDSYS.SDO_DIM_ARRAY
      (MDSYS.SDO_DIM_ELEMENT('X', -180.000000000, 180.000000000, 0.005),
      MDSYS.SDO_DIM_ELEMENT('Y', -90.000000000, 90.000000000, 0.005)),
    '29100');
/
-- Create the spatial index on geom column of Neighbourhood
CREATE INDEX SIDX_Neighbourhood ON Neighbourhood(geom)
  INDEXTYPE IS MDSYS.SPATIAL_INDEX
  PARAMETERS ('SDO_INDX_DIMS=2, LAYER_GTYPE=POLYGON');
/
-- Create table Block
CREATE TABLE Block (
  zoning_type VARCHAR2(50),
  geom MDSYS.SDO_GEOMETRY
);
/
-- Insert the geom column of Block into metadata table USER_SDO_GEOM_METADATA
INSERT INTO USER_SDO_GEOM_METADATA (TABLE_NAME, COLUMN_NAME, DIMINFO, SRID)
  VALUES ('Block', 'geom',
    MDSYS.SDO_DIM_ARRAY
      (MDSYS.SDO_DIM_ELEMENT('X', -180.000000000, 180.000000000, 0.005),
      MDSYS.SDO_DIM_ELEMENT('Y', -90.000000000, 90.000000000, 0.005)),
    '29100');
/
-- Create the spatial index on geom column of Block
CREATE INDEX SIDX_Block ON Block(geom)
  INDEXTYPE IS MDSYS.SPATIAL_INDEX
  PARAMETERS ('SDO_INDX_DIMS=2, LAYER_GTYPE=POLYGON');
/
-- Create table Nature_Reserve
CREATE TABLE Nature_Reserve (
  name VARCHAR2(50),
  geom MDSYS.SDO_GEOMETRY,
  CONSTRAINT pk_Nature_Reserve PRIMARY KEY (name)
);
/
-- Insert the geom column of Nature_Reserve into metadata table USER_SDO_GEOM_METADATA
INSERT INTO USER_SDO_GEOM_METADATA (TABLE_NAME, COLUMN_NAME, DIMINFO, SRID)
  VALUES ('Nature_Reserve', 'geom',
    MDSYS.SDO_DIM_ARRAY
      (MDSYS.SDO_DIM_ELEMENT('X', -180.000000000, 180.000000000, 0.005),
      MDSYS.SDO_DIM_ELEMENT('Y', -90.000000000, 90.000000000, 0.005)),
    '29100');
/
-- Create the spatial index on geom column of Nature_Reserve
CREATE INDEX SIDX_Nature_Reserve ON Nature_Reserve(geom)
  INDEXTYPE IS MDSYS.SPATIAL_INDEX
  PARAMETERS ('SDO_INDX_DIMS=2, LAYER_GTYPE=POLYGON');
/
-- Create table Relief
CREATE TABLE Relief (
  altitude INTEGER,
  geom MDSYS.SDO_GEOMETRY
);
/
-- Insert the geom column of Relief into metadata table USER_SDO_GEOM_METADATA
INSERT INTO USER_SDO_GEOM_METADATA (TABLE_NAME, COLUMN_NAME, DIMINFO, SRID)
  VALUES ('Relief', 'geom',
    MDSYS.SDO_DIM_ARRAY
      (MDSYS.SDO_DIM_ELEMENT('X', -180.000000000, 180.000000000, 0.005),
      MDSYS.SDO_DIM_ELEMENT('Y', -90.000000000, 90.000000000, 0.005)),
    '29100');
/
-- Create the spatial index on geom column of Relief
CREATE INDEX SIDX_Relief ON Relief(geom)
  INDEXTYPE IS MDSYS.SPATIAL_INDEX
  PARAMETERS ('SDO_INDX_DIMS=2, LAYER_GTYPE=POLYGON');
/
-- Create table City_Point
CREATE TABLE City_Point (
  City_id INTEGER NOT NULL,
  City_name VARCHAR2(50) NOT NULL,
  geom MDSYS.SDO_GEOMETRY,
  CONSTRAINT pk_City_Point PRIMARY KEY (City_id)
);
/
-- Insert the geom column of City_Point into metadata table USER_SDO_GEOM_METADATA
INSERT INTO USER_SDO_GEOM_METADATA (TABLE_NAME, COLUMN_NAME, DIMINFO, SRID)
  VALUES ('City_Point', 'geom',
    MDSYS.SDO_DIM_ARRAY
      (MDSYS.SDO_DIM_ELEMENT('X', -180.000000000, 180.000000000, 0.005),
      MDSYS.SDO_DIM_ELEMENT('Y', -90.000000000, 90.000000000, 0.005)),
    '29100');
/
-- Create the spatial index on geom column of City_Point
CREATE INDEX SIDX_City_Point ON City_Point(geom)
  INDEXTYPE IS MDSYS.SPATIAL_INDEX
  PARAMETERS ('SDO_INDX_DIMS=2, LAYER_GTYPE=POINT');
/
-- Create table City_Boundary
CREATE TABLE City_Boundary (
  City_id INTEGER NOT NULL,
  City_name VARCHAR2(50) NOT NULL,
  geom MDSYS.SDO_GEOMETRY,
  CONSTRAINT pk_City_Boundary PRIMARY KEY (City_id)
);
/
-- Insert the geom column of City_Boundary into metadata table USER_SDO_GEOM_METADATA
INSERT INTO USER_SDO_GEOM_METADATA (TABLE_NAME, COLUMN_NAME, DIMINFO, SRID)
  VALUES ('City_Boundary', 'geom',
    MDSYS.SDO_DIM_ARRAY
      (MDSYS.SDO_DIM_ELEMENT('X', -180.000000000, 180.000000000, 0.005),
      MDSYS.SDO_DIM_ELEMENT('Y', -90.000000000, 90.000000000, 0.005)),
    '29100');
/
-- Create the spatial index on geom column of City_Boundary
CREATE INDEX SIDX_City_Boundary ON City_Boundary(geom)
  INDEXTYPE IS MDSYS.SPATIAL_INDEX
  PARAMETERS ('SDO_INDX_DIMS=2, LAYER_GTYPE=POLYGON');
/
-- Add new column (foreign key) on table Street_Segment due conventional-aggregation-Thoroughfare-Street_Segment
ALTER TABLE Street_Segment ADD (
  Thoroughfare_name VARCHAR2(50)
);
/
-- Add foreign key constraint on table Street_Segment due conventional-aggregation-Thoroughfare-Street_Segment
ALTER TABLE Street_Segment ADD
  CONSTRAINT fk_Street_Segment_ref_Thoroughfare
  FOREIGN KEY (Thoroughfare_name)
  REFERENCES Thoroughfare(name);
/
-- Create the Sa_aux table to support spatial aggregation constraint
CREATE TABLE Sa_aux (
  w_rowid ROWID,
  p_rowid ROWID,
  p_geom MDSYS.SDO_GEOMETRY
);
/
-- Insert the geom column of Sa_aux into metadata table USER_SDO_GEOM_METADATA
INSERT INTO USER_SDO_GEOM_METADATA (TABLE_NAME, COLUMN_NAME, DIMINFO, SRID)
  VALUES ('Sa_aux', 'p_geom',
    MDSYS.SDO_DIM_ARRAY
      (MDSYS.SDO_DIM_ELEMENT('X', -180.000000000, 180.000000000, 0.005),
      MDSYS.SDO_DIM_ELEMENT('Y', -90.000000000, 90.000000000, 0.005)),
    '29100');
/
-- Create the spatial index on geom column of Sa_aux
CREATE INDEX SIDX_Sa_aux ON Sa_aux(p_geom)
  INDEXTYPE IS MDSYS.SPATIAL_INDEX
  PARAMETERS ('SDO_INDX_DIMS=2, LAYER_GTYPE=POLYGON');
/
-- Insert the geom column of Sa_aux into metadata table USER_SDO_GEOM_METADATA
INSERT INTO USER_SDO_GEOM_METADATA (TABLE_NAME, COLUMN_NAME, DIMINFO, SRID)
  VALUES ('Sa_aux', 'p_geom',
    MDSYS.SDO_DIM_ARRAY
      (MDSYS.SDO_DIM_ELEMENT('X', -180.000000000, 180.000000000, 0.005),
      MDSYS.SDO_DIM_ELEMENT('Y', -90.000000000, 90.000000000, 0.005)),
    '29100');
/
-- Create the spatial index on geom column of Sa_aux
CREATE INDEX SIDX_Sa_aux ON Sa_aux(p_geom)
  INDEXTYPE IS MDSYS.SPATIAL_INDEX
  PARAMETERS ('SDO_INDX_DIMS=2, LAYER_GTYPE=POLYGON');
/
-- Add new column (foreign key) on table Address due conventional-relationship-Address-belongs to-Thoroughfare
ALTER TABLE Address ADD (
  Thoroughfare_name VARCHAR2(50)
);
/
-- Add foreign key constraint on table Address due conventional-relationship-Address-belongs to-Thoroughfare
ALTER TABLE Address ADD
  CONSTRAINT fk_Address_ref_Thoroughfare
  FOREIGN KEY (Thoroughfare_name)
  REFERENCES Thoroughfare(name);
/
