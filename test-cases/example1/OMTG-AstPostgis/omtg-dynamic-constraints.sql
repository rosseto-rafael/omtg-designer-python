-- Validate the topological relationship between Block and City_Boundary
CREATE TRIGGER Block_City_Boundary_Within_insert_update_trigger
  AFTER INSERT OR UPDATE ON Block
  FOR EACH STATEMENT
  EXECUTE PROCEDURE ast_spatialrelationship('Block', 'geom', 'City_Boundary', 'geom', 'within');


-- Validate the topological relationship between Parcel and Address
CREATE TRIGGER Parcel_Address_Contains_insert_update_trigger
  AFTER INSERT OR UPDATE ON Parcel
  FOR EACH STATEMENT
  EXECUTE PROCEDURE ast_spatialrelationship('Parcel', 'geom', 'Address', 'geom', 'contains');


-- Validate the topological relationship DISTANT between Nature_Reserve and Industry
CREATE TRIGGER Nature_Reserve_Industry_near_insert_update_trigger
  AFTER INSERT OR UPDATE ON Nature_Reserve
  FOR EACH STATEMENT
  EXECUTE PROCEDURE ast_spatialrelationship('Nature_Reserve', 'geom', 'Industry', 'geom', '800');

  
-- Validate the topological relationship between Industry and Parcel
CREATE TRIGGER Industry_Parcel_Within_insert_update_trigger
  AFTER INSERT OR UPDATE ON Industry
  FOR EACH STATEMENT
  EXECUTE PROCEDURE ast_spatialrelationship('Industry', 'geom', 'Parcel', 'geom', 'within');


-- Validate the spatial aggregation between the whole Block and the part Parcel
CREATE TRIGGER val_spa_agr_Block_Parcel
AFTER INSERT OR UPDATE OR DELETE ON Parcel
   FOR EACH STATEMENT
   EXECUTE PROCEDURE ast_aggregation('Parcel', 'geom', 'Block', 'geom');

   
-- Validate the spatial aggregation between the whole City_Boundary and the part Neighbourhood
CREATE TRIGGER val_spa_agr_City_Boundary_Neighbourhood
AFTER INSERT OR UPDATE OR DELETE ON Neighbourhood
   FOR EACH STATEMENT
   EXECUTE PROCEDURE ast_aggregation('Neighbourhood', 'geom', 'City_Boundary', 'geom');

   
-- Validate the network between the Street_Segment and Crossing
CREATE TRIGGER street_segment_crossing_arc_trigger
  AFTER INSERT OR UPDATE ON street_segment
  FOR EACH STATEMENT
  EXECUTE PROCEDURE ast_arcnodenetwork('street_segment', 'geom', 'crossing', 'geom');
  
  
