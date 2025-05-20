from app.models.omtg.relationship import OMTGRelationship

class OMTGGeneralization(OMTGRelationship):
    """
    Base class for generalization relationships.
    """
    
    def __init__(self, name, rel_type, super_class, sub_classes=None):
        super().__init__(name, rel_type, super_class)
        self.sub_classes = sub_classes or []
        
    def get_super_class(self):
        """Get the super class name"""
        return self.class1
    
    def get_sub_classes(self):
        """Get the list of sub class names"""
        return self.sub_classes
    
    def add_sub_class(self, sub_class):
        """Add a sub class to this generalization"""
        if sub_class not in self.sub_classes:
            self.sub_classes.append(sub_class)


class OMTGConventionalGeneralization(OMTGGeneralization):
    """
    Represents a conventional generalization relationship.
    """
    
    def __init__(self, name, super_class, sub_classes=None, disjoint=False, total=False):
        super().__init__(name, "conventional-generalization", super_class, sub_classes)
        self.disjoint = disjoint
        self.total = total
        
    def is_disjoint(self):
        """Check if this generalization is disjoint"""
        return self.disjoint
    
    def is_total(self):
        """Check if this generalization is total"""
        return self.total


class OMTGConceptualGeneralization(OMTGGeneralization):
    """
    Represents a conceptual generalization relationship.
    """
    
    def __init__(self, name, super_class, sub_classes=None, disjoint=False):
        super().__init__(name, "conceptual-generalization", super_class, sub_classes)
        self.disjoint = disjoint
        
    def is_disjoint(self):
        """Check if this generalization is disjoint"""
        return self.disjoint 