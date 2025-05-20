from app.models.omtg.relationship import OMTGRelationship

class OMTGTopologicalRelationship(OMTGRelationship):
    """
    Represents a topological relationship between two OMT-G classes.
    """
    
    def __init__(self, name, class1, class2, cardinality1, cardinality2, spatial_relations=None, distance=None, unit=None):
        super().__init__(name, "topological-relationship", class1, class2)
        self.cardinality1 = cardinality1
        self.cardinality2 = cardinality2
        self.spatial_relations = spatial_relations or []
        self.distance = distance
        self.unit = unit
        
    def get_cardinality1(self):
        """Get the cardinality of the first class"""
        return self.cardinality1
    
    def get_cardinality2(self):
        """Get the cardinality of the second class"""
        return self.cardinality2
    
    def get_spatial_relations(self):
        """Get the spatial relations in this relationship"""
        return self.spatial_relations
    
    def add_spatial_relation(self, spatial_relation):
        """Add a spatial relation to this relationship"""
        self.spatial_relations.append(spatial_relation)
    
    def get_distance(self):
        """Get the distance value for near/distant relations"""
        return self.distance
    
    def get_unit(self):
        """Get the unit for the distance value"""
        return self.unit 