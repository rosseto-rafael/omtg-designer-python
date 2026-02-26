-- Create table Thoroughfare
CREATE TABLE Thoroughfare (
  name VARCHAR(50),
  speed_limit INTEGER,
  CONSTRAINT pk_Thoroughfare PRIMARY KEY (name)
);

-- Create table Address
CREATE TABLE Address (
  number INTEGER,
  geom GEOMETRY(POINT, 4326)
);

-- Create the spatial index on geom column of Address
CREATE INDEX sidx_address
  ON Address
  USING GIST (geom);

-- Create table Parcel
CREATE TABLE Parcel (
  id INTEGER,
  size INTEGER,
  geom GEOMETRY(POLYGON, 4326),
  CONSTRAINT pk_Parcel PRIMARY KEY (id)
);

-- Create the spatial index on geom column of Parcel
CREATE INDEX sidx_parcel
  ON Parcel
  USING GIST (geom);

-- Create table Crossing
CREATE TABLE Crossing (
  geom GEOMETRY(POINT, 4326)
);

-- Create the spatial index on geom column of Crossing
CREATE INDEX sidx_crossing
  ON Crossing
  USING GIST (geom);

-- Create table Industry
CREATE TABLE Industry (
  name VARCHAR(50),
  production_type VARCHAR(50),
  geom GEOMETRY(POINT, 4326),
  CONSTRAINT pk_Industry PRIMARY KEY (name)
);

-- Create the spatial index on geom column of Industry
CREATE INDEX sidx_industry
  ON Industry
  USING GIST (geom);

-- Create table Street_Segment
CREATE TABLE Street_Segment (
  paviment VARCHAR(50),
  geom GEOMETRY(LINESTRING, 4326)
);

-- Create the spatial index on geom column of Street_Segment
CREATE INDEX sidx_street_segment
  ON Street_Segment
  USING GIST (geom);

-- Create table Neighbourhood
CREATE TABLE Neighbourhood (
  id INTEGER,
  name VARCHAR(50),
  geom GEOMETRY(POLYGON, 4326),
  CONSTRAINT pk_Neighbourhood PRIMARY KEY (id)
);

-- Create the spatial_error table to store spatial integrity constraint error messages
CREATE TABLE IF NOT EXISTS spatial_error (
  id SERIAL PRIMARY KEY,
  error_type VARCHAR(100),
  error_message VARCHAR(500),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create the spatial index on geom column of Neighbourhood
CREATE INDEX sidx_neighbourhood
  ON Neighbourhood
  USING GIST (geom);

-- Create table Block
CREATE TABLE Block (
  zoning_type VARCHAR(50),
  geom GEOMETRY(POLYGON, 4326)
);

-- Create the spatial index on geom column of Block
CREATE INDEX sidx_block
  ON Block
  USING GIST (geom);

-- Create table Nature_Reserve
CREATE TABLE Nature_Reserve (
  name VARCHAR(50),
  geom GEOMETRY(POLYGON, 4326),
  CONSTRAINT pk_Nature_Reserve PRIMARY KEY (name)
);

-- Create the spatial index on geom column of Nature_Reserve
CREATE INDEX sidx_nature_reserve
  ON Nature_Reserve
  USING GIST (geom);

-- Create table Relief
CREATE TABLE Relief (
  altitude INTEGER,
  geom GEOMETRY(LINESTRING, 4326)
);

-- Create the spatial index on geom column of Relief
CREATE INDEX sidx_relief
  ON Relief
  USING GIST (geom);

-- Create table City_Point
CREATE TABLE City_Point (
  City_id INTEGER NOT NULL,
  City_name VARCHAR(50) NOT NULL,
  geom GEOMETRY(POINT, 4326),
  CONSTRAINT pk_City_Point PRIMARY KEY (City_id)
);

-- Create the spatial index on geom column of City_Point
CREATE INDEX sidx_city_point
  ON City_Point
  USING GIST (geom);

-- Create table City_Boundary
CREATE TABLE City_Boundary (
  City_id INTEGER NOT NULL,
  City_name VARCHAR(50) NOT NULL,
  geom GEOMETRY(POLYGON, 4326),
  CONSTRAINT pk_City_Boundary PRIMARY KEY (City_id)
);

-- Create the spatial index on geom column of City_Boundary
CREATE INDEX sidx_city_boundary
  ON City_Boundary
  USING GIST (geom);

-- Add new column (foreign key) on table Street_Segment due conventional-aggregation-Thoroughfare-Street_Segment
ALTER TABLE Street_Segment
  ADD COLUMN Thoroughfare_name VARCHAR(50);

-- Add foreign key constraint on table Street_Segment due conventional-aggregation-Thoroughfare-Street_Segment
ALTER TABLE Street_Segment ADD
  CONSTRAINT fk_Street_Segment_ref_Thoroughfare
  FOREIGN KEY (Thoroughfare_name)
  REFERENCES Thoroughfare(name);

-- Add new column (foreign key) on table Address due conventional-relationship-Address-belongs to-Thoroughfare
ALTER TABLE Address
  ADD COLUMN Thoroughfare_name VARCHAR(50);

-- Add foreign key constraint on table Address due conventional-relationship-Address-belongs to-Thoroughfare
ALTER TABLE Address ADD
  CONSTRAINT fk_Address_ref_Thoroughfare
  FOREIGN KEY (Thoroughfare_name)
  REFERENCES Thoroughfare(name);

