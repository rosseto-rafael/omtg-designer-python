from app.models.omtg.relationship import OMTGRelationship

class OMTGConventionalAggregation(OMTGRelationship):
    """
    Represents a conventional aggregation relationship between two OMT-G classes.
    """
    
    def __init__(self, name, class1, class2, cardinality1, cardinality2):
        super().__init__(name, "conventional-aggregation", class1, class2)
        self.cardinality1 = cardinality1
        self.cardinality2 = cardinality2
        
    def get_cardinality1(self):
        """Get the cardinality of the first class"""
        return self.cardinality1
    
    def get_cardinality2(self):
        """Get the cardinality of the second class"""
        return self.cardinality2


class OMTGSpatialAggregation(OMTGRelationship):
    """
    Represents a spatial aggregation relationship between two OMT-G classes.
    """
    
    def __init__(self, name, class1, class2, cardinality1, cardinality2):
        super().__init__(name, "spatial-aggregation", class1, class2)
        self.cardinality1 = cardinality1
        self.cardinality2 = cardinality2
        
    def get_cardinality1(self):
        """Get the cardinality of the first class"""
        return self.cardinality1
    
    def get_cardinality2(self):
        """Get the cardinality of the second class"""
        return self.cardinality2 