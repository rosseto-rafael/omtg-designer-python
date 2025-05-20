"""
OMTG Schema Model.
This module defines the top-level container for an OMT-G conceptual model.
"""

class OMTGSchema:
    """
    Represents an OMT-G schema with classes and relationships.
    
    The schema is the root element that contains all components of an OMT-G model,
    including classes (conventional and spatial) and various types of relationships.
    It provides methods to access and query these components.
    """
    
    def __init__(self, classes=None, relationships=None):
        """
        Initialize a new OMTGSchema.
        
        Args:
            classes (dict): Dictionary of class name to OMTGClass objects
            relationships (dict): Dictionary of relationship name to relationship objects
        """
        self.classes = classes or {}
        self.relationships = relationships or {}
        
    def get_class(self, class_name):
        """
        Get a class by its name.
        
        Args:
            class_name (str): The name of the class to retrieve
            
        Returns:
            OMTGClass: The class with the specified name, or None if not found
        """
        return self.classes.get(class_name)
    
    def get_classes_not_in_generalization(self):
        """
        Get all classes that are not part of any generalization relationship.
        
        Returns:
            list: List of OMTGClass objects not participating in generalizations
        """
        classes_in_generalization = self.get_classes_in_generalization()
        return [cls for cls in self.classes.values() if cls not in classes_in_generalization]
    
    def get_classes_in_generalization(self):
        """
        Get all classes that are part of a generalization relationship.
        
        Returns:
            list: List of OMTGClass objects participating in generalizations
        """
        generalization_classes = []
        generalization_classes.extend(self.get_sub_classes())
        generalization_classes.extend(self.get_super_classes())
        return generalization_classes
    
    def get_super_classes(self):
        """
        Get all super classes in generalization relationships.
        
        Returns:
            list: List of OMTGClass objects that are super classes
        """
        super_classes = []
        for rel in self.relationships.values():
            if rel.type_equals("conventional-generalization") or rel.type_equals("conceptual-generalization"):
                super_class = self.get_class(rel.get_super_class())
                super_classes.append(super_class)
        return super_classes
    
    def get_super_classes_of_total_generalization(self):
        """
        Get all super classes in total generalization relationships.
        
        Returns:
            list: List of OMTGClass objects that are super classes in total generalizations
        """
        super_classes = []
        for rel in self.relationships.values():
            if rel.type_equals("conventional-generalization") and rel.is_total():
                super_class = self.get_class(rel.get_super_class())
                super_classes.append(super_class)
        return super_classes
    
    def get_sub_classes(self):
        """
        Get all sub classes in generalization relationships.
        
        Returns:
            list: List of OMTGClass objects that are sub classes
        """
        sub_classes = []
        for rel in self.relationships.values():
            if rel.type_equals("conventional-generalization") or rel.type_equals("conceptual-generalization"):
                for sub_class_name in rel.get_sub_classes():
                    sub_class = self.get_class(sub_class_name)
                    if sub_class not in sub_classes:
                        sub_classes.append(sub_class)
        return sub_classes
    
    def get_sub_classes_by_generalization(self, generalization):
        """
        Get all sub classes for a specific generalization relationship.
        
        Args:
            generalization: The generalization relationship
            
        Returns:
            list: List of OMTGClass objects that are sub classes in the specified generalization
        """
        sub_classes = []
        for sub_class_name in generalization.get_sub_classes():
            sub_class = self.get_class(sub_class_name)
            sub_classes.append(sub_class)
        return sub_classes
    
    def get_relationships_without_generalization(self):
        """
        Get all relationships that are not generalizations.
        
        Returns:
            list: List of relationship objects excluding generalizations
        """
        return [rel for rel in self.relationships.values() 
                if not (rel.type_equals("conventional-generalization") or 
                        rel.type_equals("conceptual-generalization"))] 