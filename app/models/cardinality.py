class OMTGCardinality:
    """
    Represents cardinality in an OMT-G relationship.
    """
    
    ONE_TO_ONE = "1:1"
    ONE_TO_MANY = "1:n"
    MANY_TO_ONE = "n:1"
    MANY_TO_MANY = "n:m"
    
    def __init__(self, min_value, max_value):
        self.min = min_value
        self.max = max_value
        
    def __str__(self):
        return f"{self.min}..{self.max}"
    
    def is_equal(self, other_cardinality):
        """Check if this cardinality is equal to another one"""
        if isinstance(other_cardinality, str):
            return self.__str__() == other_cardinality
        return (self.min == other_cardinality.min and 
                self.max == other_cardinality.max) 