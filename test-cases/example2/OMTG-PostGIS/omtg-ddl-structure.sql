-- Create table Bus_Line
CREATE TABLE Bus_Line (
  Line_number INTEGER,
  Description VARCHAR(50),
  Operator VARCHAR(20),
  CONSTRAINT pk_Bus_Line PRIMARY KEY (Line_number)
);

-- Create table Bus_Route_Segment
CREATE TABLE Bus_Route_Segment (
  Traverse_time TIMESTAMP,
  Segment_Number INTEGER,
  geom GEOMETRY(LINESTRING, 4326)
);

-- Create the spatial index on geom column of Bus_Route_Segment
CREATE INDEX sidx_bus_route_segment
  ON Bus_Route_Segment
  USING GIST (geom);

-- Create table Bus_Stop
CREATE TABLE Bus_Stop (
  Stop_ID INTEGER,
  Shelter_type VARCHAR(50),
  geom GEOMETRY(POINT, 4326),
  CONSTRAINT pk_Bus_Stop PRIMARY KEY (Stop_ID)
);

-- Create the spatial index on geom column of Bus_Stop
CREATE INDEX sidx_bus_stop
  ON Bus_Stop
  USING GIST (geom);

-- Create table School_District
CREATE TABLE School_District (
  District_name VARCHAR(50),
  School_Capacity INTEGER,
  geom GEOMETRY(POLYGON, 4326),
  CONSTRAINT pk_School_District PRIMARY KEY (District_name)
);

-- Create the spatial index on geom column of School_District
CREATE INDEX sidx_school_district
  ON School_District
  USING GIST (geom);

-- Create the spatial_error table to store spatial integrity constraint error messages
CREATE TABLE IF NOT EXISTS spatial_error (
  id SERIAL PRIMARY KEY,
  error_type VARCHAR(100),
  error_message VARCHAR(500),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Add new column (foreign key) on table Bus_Route_Segment due conventional-relationship-Bus_Line-Includes-Bus_Route_Segment
ALTER TABLE Bus_Route_Segment
  ADD COLUMN Bus_Line_Line_number INTEGER;

-- Add foreign key constraint on table Bus_Route_Segment due conventional-relationship-Bus_Line-Includes-Bus_Route_Segment
ALTER TABLE Bus_Route_Segment ADD
  CONSTRAINT fk_Bus_Route_Segment_ref_Bus_Line
  FOREIGN KEY (Bus_Line_Line_number)
  REFERENCES Bus_Line(Line_number);

