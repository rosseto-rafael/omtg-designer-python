-- Create table Bus_Line
CREATE TABLE Bus_Line (
  Line_number INTEGER,
  Description VARCHAR(50),
  Operator VARCHAR(20),
  CONSTRAINT pk_Bus_Line PRIMARY KEY (Line_number)
);

-- Create table Bus_Route_Segment
CREATE TABLE Bus_Route_Segment (
  Traverse_time TIME,
  Segment_Number INTEGER,
  geom ast_uniline
);

-- Create the spatial index on geom column of Bus_Route_Segment
CREATE INDEX SIDX_Bus_Route_Segment
  ON Bus_Route_Segment
  USING GIST (geom);

-- Create table Bus_Stop
CREATE TABLE Bus_Stop (
  Stop_ID INTEGER,
  Shelter_type VARCHAR(50),
  geom ast_node,
  CONSTRAINT pk_Bus_Stop PRIMARY KEY (Stop_ID)
);

-- Create the spatial index on geom column of Bus_Stop
CREATE INDEX SIDX_Bus_Stop
  ON Bus_Stop
  USING GIST (geom);

-- Create table School_District
CREATE TABLE School_District (
  District_name VARCHAR(50),
  School_Capacity INTEGER,
  geom ast_polygon,
  CONSTRAINT pk_School_District PRIMARY KEY (District_name)
);

-- Create the spatial index on geom column of School_District
CREATE INDEX SIDX_School_District
  ON School_District
  USING GIST (geom);

-- Add new column (foreign key) on table Bus_Route_Segment due conventional-relationship-Bus_Line-Includes-Bus_Route_Segment
ALTER TABLE Bus_Route_Segment
  ADD COLUMN Bus_Line_Line_number INTEGER;

-- Add foreign key constraint on table Bus_Route_Segment due conventional-relationship-Bus_Line-Includes-Bus_Route_Segment
ALTER TABLE Bus_Route_Segment ADD
  CONSTRAINT fk_Bus_Route_Segment_ref_Bus_Line
  FOREIGN KEY (Bus_Line_Line_number)
  REFERENCES Bus_Line(Line_number);

