-- Validate the topological relationship between School_District and Bus_Stop
CREATE TRIGGER School_District_Bus_Stop_Contains_insert_update_trigger
  AFTER INSERT OR UPDATE ON School_District
  FOR EACH STATEMENT
  EXECUTE PROCEDURE ast_spatialrelationship('School_District', 'geom', 'Bus_Stop', 'geom', 'contains');


-- Validate the network between the Bus_Route_Segment and Bus_Stop
CREATE TRIGGER bus_route_segment_bus_stop_arc_trigger
  AFTER INSERT OR UPDATE ON bus_route_segment
  FOR EACH STATEMENT
  EXECUTE PROCEDURE ast_arcnodenetwork('bus_route_segment', 'geom', 'bus_stop', 'geom');
  
  
