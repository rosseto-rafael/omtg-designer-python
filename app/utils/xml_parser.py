"""
XML Parser for OMTG models.
This module provides functionality to parse XML documents into OMT-G model objects.
"""
from defusedxml import ElementTree as ET
from io import StringIO

from app.models.omtg import (
    OMTGAttribute, 
    OMTGClass, 
    OMTGSchema,
    OMTGCardinality,
    OMTGConventionalRelationship,
    OMTGTopologicalRelationship,
    OMTGConventionalAggregation,
    OMTGSpatialAggregation,
    OMTGNetwork,
    OMTGConventionalGeneralization,
    OMTGConceptualGeneralization,
    OMTGUserRestriction
)
from app.utils.xml_validator import XMLValidator

class XMLParser:
    """
    Parser for OMTG XML documents.
    
    This class is responsible for parsing XML documents that conform to the OMT-G
    schema and constructing a complete object model representing the conceptual schema.
    It uses defusedxml for secure XML parsing to prevent XML vulnerabilities.
    """
    
    def __init__(self):
        """
        Initialize a new XMLParser.
        
        Creates a validator instance to ensure XML validity before parsing.
        """
        self.validator = XMLValidator()
        
    def parse_omtg_schema(self, xml_string):
        """
        Parse an OMTG XML string into an OMTGSchema object.
        
        This is the main entry point for parsing. It validates the XML first,
        then constructs a complete object model with classes and relationships.
        
        Args:
            xml_string (str): The XML string to parse
            
        Returns:
            OMTGSchema: The parsed schema or None if invalid
        """
        try:
            # Validate the XML
            if not self.validator.validate_xml(xml_string):
                print("Invalid XML document")
                return None
                
            # Parse the XML
            root = ET.fromstring(xml_string)
            
            # Parse classes and relationships
            classes = self._parse_omtg_classes(root)
            relationships = self._parse_omtg_relationships(root)
            
            # Create and return the schema
            return OMTGSchema(classes, relationships)
            
        except Exception as e:
            print(f"Error parsing XML: {str(e)}")
            return None
    
    def _parse_omtg_classes(self, root):
        """
        Parse OMTG classes from the XML root element.
        
        Args:
            root: The XML root element
            
        Returns:
            dict: Dictionary of class name to OMTGClass objects
        """
        classes = {}
        
        # Find the classes element
        classes_elem = root.find("classes")
        if classes_elem is None:
            return classes
            
        # Parse each class
        for class_elem in classes_elem.findall("class"):
            omtg_class = self._parse_omtg_class(class_elem)
            if omtg_class and omtg_class.name:
                classes[omtg_class.name] = omtg_class
            
        return classes
    
    def _parse_omtg_class(self, class_elem):
        """
        Parse a single OMTG class from a class element.
        
        Args:
            class_elem: The XML class element
            
        Returns:
            OMTGClass: The parsed class or None if invalid
        """
        name = self._get_element_text(class_elem, "name")
        class_type = self._get_element_text(class_elem, "type")
        
        if not name or not class_type:
            return None
            
        # Create the class
        omtg_class = OMTGClass(name, class_type)
        
        # Parse attributes
        attributes_elem = class_elem.find("attributes")
        if attributes_elem is not None:
            attributes = self._parse_omtg_attributes(attributes_elem)
            for attr in attributes:
                omtg_class.add_attribute(attr)
            
        return omtg_class
    
    def _parse_omtg_attributes(self, attributes_elem):
        """Parse OMTG attributes from an attributes element"""
        attributes = []
        
        if attributes_elem is None:
            return attributes
            
        # Parse each attribute
        for attr_elem in attributes_elem.findall("attribute"):
            attribute = self._parse_omtg_attribute(attr_elem)
            if attribute:
                attributes.append(attribute)
            
        return attributes
    
    def _parse_omtg_attribute(self, attr_elem):
        """Parse a single OMTG attribute from an attribute element"""
        name = self._get_element_text(attr_elem, "name") or self._get_element_text(attr_elem, "n")
        attr_type = self._get_element_text(attr_elem, "type")
        
        if not name or not attr_type:
            return None
            
        # Create the attribute
        attribute = OMTGAttribute(name, attr_type)
        
        # Set optional properties
        if self._get_element_text(attr_elem, "key") == "true":
            attribute.set_is_key()
            
        if self._get_element_text(attr_elem, "not-null") == "true":
            attribute.set_is_not_null()
            
        length = self._get_element_text(attr_elem, "length")
        if length:
            attribute.set_length(length)
            
        scale = self._get_element_text(attr_elem, "scale")
        if scale:
            attribute.set_scale(scale)
            
        default = self._get_element_text(attr_elem, "default")
        if default:
            attribute.set_default(default)
            
        size = self._get_element_text(attr_elem, "size")
        if size:
            attribute.set_size(size)
            
        # Parse domain if present
        domain_elem = attr_elem.find("domain")
        if domain_elem is not None:
            domain = []
            for value_elem in domain_elem.findall("value"):
                if value_elem.text:
                    domain.append(value_elem.text)
            if domain:
                attribute.set_domain(domain)
            
        return attribute
    
    def _parse_omtg_relationships(self, root):
        """Parse OMTG relationships from the XML root element"""
        relationships = {}
        
        # Find the relationships element
        relationships_elem = root.find("relationships")
        if relationships_elem is None:
            return relationships
            
        # Parse conventional relationships
        for rel_elem in relationships_elem.findall("conventional-relationship"):
            rel = self._parse_omtg_conventional_relationship(rel_elem)
            if rel and rel.name:
                relationships[rel.name] = rel
            
        # Parse topological relationships
        for rel_elem in relationships_elem.findall("topological-relationship"):
            rel = self._parse_omtg_topological_relationship(rel_elem)
            if rel and rel.name:
                relationships[rel.name] = rel
            
        # Parse conventional aggregations
        for rel_elem in relationships_elem.findall("conventional-aggregation"):
            rel = self._parse_omtg_conventional_aggregation(rel_elem)
            if rel and rel.name:
                relationships[rel.name] = rel
            
        # Parse spatial aggregations
        for rel_elem in relationships_elem.findall("spatial-aggregation"):
            rel = self._parse_omtg_spatial_aggregation(rel_elem)
            if rel and rel.name:
                relationships[rel.name] = rel
            
        # Parse networks
        for rel_elem in relationships_elem.findall("network"):
            rel = self._parse_omtg_network(rel_elem)
            if rel and rel.name:
                relationships[rel.name] = rel
            
        # Parse conventional generalizations
        for rel_elem in relationships_elem.findall("conventional-generalization"):
            rel = self._parse_omtg_conventional_generalization(rel_elem)
            if rel and rel.name:
                relationships[rel.name] = rel
            
        # Parse conceptual generalizations
        for rel_elem in relationships_elem.findall("conceptual-generalization"):
            rel = self._parse_omtg_conceptual_generalization(rel_elem)
            if rel and rel.name:
                relationships[rel.name] = rel
            
        # Parse user restrictions
        for rel_elem in relationships_elem.findall("user-restriction"):
            rel = self._parse_omtg_user_restriction(rel_elem)
            if rel and rel.name:
                relationships[rel.name] = rel
            
        return relationships
    
    def _get_element_text(self, parent_elem, tag_name):
        """Safely get the text from a child element"""
        elem = parent_elem.find(tag_name)
        if elem is not None and elem.text:
            return elem.text
        return None
    
    def _parse_omtg_conventional_relationship(self, rel_elem):
        """Parse a conventional relationship from a relationship element"""
        name = self._get_element_text(rel_elem, "name")
        class1 = self._get_element_text(rel_elem, "class1")
        class2 = self._get_element_text(rel_elem, "class2")
        
        if not name or not class1 or not class2:
            return None
            
        # Parse cardinalities
        card1_elem = rel_elem.find("cardinality1")
        card2_elem = rel_elem.find("cardinality2")
        
        if card1_elem is None or card2_elem is None:
            return None
            
        card1_min = self._get_element_text(card1_elem, "min") or "0"
        card1_max = self._get_element_text(card1_elem, "max") or "n"
        cardinality1 = OMTGCardinality(card1_min, card1_max)
        
        card2_min = self._get_element_text(card2_elem, "min") or "0"
        card2_max = self._get_element_text(card2_elem, "max") or "n"
        cardinality2 = OMTGCardinality(card2_min, card2_max)
        
        return OMTGConventionalRelationship(name, class1, class2, cardinality1, cardinality2)
    
    def _parse_omtg_topological_relationship(self, rel_elem):
        """Parse a topological relationship from a relationship element"""
        name = self._get_element_text(rel_elem, "name")
        class1 = self._get_element_text(rel_elem, "class1")
        class2 = self._get_element_text(rel_elem, "class2")
        
        if not name or not class1 or not class2:
            return None
            
        # Parse cardinalities
        card1_elem = rel_elem.find("cardinality1")
        card2_elem = rel_elem.find("cardinality2")
        
        if card1_elem is None or card2_elem is None:
            return None
            
        card1_min = self._get_element_text(card1_elem, "min") or "0"
        card1_max = self._get_element_text(card1_elem, "max") or "n"
        cardinality1 = OMTGCardinality(card1_min, card1_max)
        
        card2_min = self._get_element_text(card2_elem, "min") or "0"
        card2_max = self._get_element_text(card2_elem, "max") or "n"
        cardinality2 = OMTGCardinality(card2_min, card2_max)
        
        # Parse spatial relations
        spatial_relations = []
        spatial_relations_elem = rel_elem.find("spatial-relations")
        distance = None
        unit = None
        
        if spatial_relations_elem is not None:
            for sr_elem in spatial_relations_elem.findall("spatial-relation"):
                if sr_elem.text:
                    spatial_relations.append(sr_elem.text)
                
            # Parse distance and unit if present
            distance = self._get_element_text(spatial_relations_elem, "distance")
            unit = self._get_element_text(spatial_relations_elem, "unit")
        
        return OMTGTopologicalRelationship(name, class1, class2, cardinality1, cardinality2, 
                                        spatial_relations, distance, unit)
    
    def _parse_omtg_conventional_aggregation(self, rel_elem):
        """Parse a conventional aggregation from a relationship element"""
        name = self._get_element_text(rel_elem, "name")
        class1 = self._get_element_text(rel_elem, "class1")
        class2 = self._get_element_text(rel_elem, "class2")
        
        if not name or not class1 or not class2:
            return None
            
        # Parse cardinalities
        card1_elem = rel_elem.find("cardinality1")
        card2_elem = rel_elem.find("cardinality2")
        
        if card1_elem is None or card2_elem is None:
            return None
            
        card1_min = self._get_element_text(card1_elem, "min") or "0"
        card1_max = self._get_element_text(card1_elem, "max") or "n"
        cardinality1 = OMTGCardinality(card1_min, card1_max)
        
        card2_min = self._get_element_text(card2_elem, "min") or "0"
        card2_max = self._get_element_text(card2_elem, "max") or "n"
        cardinality2 = OMTGCardinality(card2_min, card2_max)
        
        return OMTGConventionalAggregation(name, class1, class2, cardinality1, cardinality2)
    
    def _parse_omtg_spatial_aggregation(self, rel_elem):
        """Parse a spatial aggregation from a relationship element"""
        name = self._get_element_text(rel_elem, "name")
        class1 = self._get_element_text(rel_elem, "class1")
        class2 = self._get_element_text(rel_elem, "class2")
        
        if not name or not class1 or not class2:
            return None
            
        # Parse cardinalities
        card1_elem = rel_elem.find("cardinality1")
        card2_elem = rel_elem.find("cardinality2")
        
        if card1_elem is None or card2_elem is None:
            return None
            
        card1_min = self._get_element_text(card1_elem, "min") or "0"
        card1_max = self._get_element_text(card1_elem, "max") or "n"
        cardinality1 = OMTGCardinality(card1_min, card1_max)
        
        card2_min = self._get_element_text(card2_elem, "min") or "0"
        card2_max = self._get_element_text(card2_elem, "max") or "n"
        cardinality2 = OMTGCardinality(card2_min, card2_max)
        
        return OMTGSpatialAggregation(name, class1, class2, cardinality1, cardinality2)
    
    def _parse_omtg_network(self, rel_elem):
        """Parse a network relationship from a relationship element"""
        name = self._get_element_text(rel_elem, "name")
        class1 = self._get_element_text(rel_elem, "class1")
        class2 = self._get_element_text(rel_elem, "class2")
        
        if not name or not class1 or not class2:
            return None
            
        # Parse cardinalities
        card1_elem = rel_elem.find("cardinality1")
        card2_elem = rel_elem.find("cardinality2")
        
        if card1_elem is None or card2_elem is None:
            return None
            
        card1_min = self._get_element_text(card1_elem, "min") or "0"
        card1_max = self._get_element_text(card1_elem, "max") or "n"
        cardinality1 = OMTGCardinality(card1_min, card1_max)
        
        card2_min = self._get_element_text(card2_elem, "min") or "0"
        card2_max = self._get_element_text(card2_elem, "max") or "n"
        cardinality2 = OMTGCardinality(card2_min, card2_max)
        
        return OMTGNetwork(name, class1, class2, cardinality1, cardinality2)
    
    def _parse_omtg_conventional_generalization(self, rel_elem):
        """Parse a conventional generalization from a relationship element"""
        name = self._get_element_text(rel_elem, "name")
        super_class = self._get_element_text(rel_elem, "superclass")
        
        if not name or not super_class:
            return None
            
        # Parse disjoint and total properties
        disjoint_text = self._get_element_text(rel_elem, "disjoint")
        total_text = self._get_element_text(rel_elem, "total")
        
        disjoint = disjoint_text == "true" if disjoint_text else False
        total = total_text == "true" if total_text else False
        
        # Create the generalization
        generalization = OMTGConventionalGeneralization(name, super_class, disjoint=disjoint, total=total)
        
        # Parse subclasses
        subclasses_elem = rel_elem.find("subclasses")
        if subclasses_elem is not None:
            for subclass_elem in subclasses_elem.findall("subclass"):
                if subclass_elem.text:
                    generalization.add_sub_class(subclass_elem.text)
                
        return generalization
    
    def _parse_omtg_conceptual_generalization(self, rel_elem):
        """Parse a conceptual generalization from a relationship element"""
        name = self._get_element_text(rel_elem, "name")
        super_class = self._get_element_text(rel_elem, "superclass")
        
        if not name or not super_class:
            return None
            
        # Parse disjoint property
        disjoint_text = self._get_element_text(rel_elem, "disjoint")
        disjoint = disjoint_text == "true" if disjoint_text else False
        
        # Create the generalization
        generalization = OMTGConceptualGeneralization(name, super_class, disjoint=disjoint)
        
        # Parse subclasses
        subclasses_elem = rel_elem.find("subclasses")
        if subclasses_elem is not None:
            for subclass_elem in subclasses_elem.findall("subclass"):
                if subclass_elem.text:
                    generalization.add_sub_class(subclass_elem.text)
                
        return generalization
    
    def _parse_omtg_user_restriction(self, rel_elem):
        """Parse a user restriction from a relationship element"""
        name = self._get_element_text(rel_elem, "name")
        class1 = self._get_element_text(rel_elem, "class1")
        class2 = self._get_element_text(rel_elem, "class2")
        
        if not name or not class1 or not class2:
            return None
            
        # Parse cardinalities
        card1_elem = rel_elem.find("cardinality1")
        card2_elem = rel_elem.find("cardinality2")
        
        if card1_elem is None or card2_elem is None:
            return None
            
        card1_min = self._get_element_text(card1_elem, "min") or "0"
        card1_max = self._get_element_text(card1_elem, "max") or "n"
        cardinality1 = OMTGCardinality(card1_min, card1_max)
        
        card2_min = self._get_element_text(card2_elem, "min") or "0"
        card2_max = self._get_element_text(card2_elem, "max") or "n"
        cardinality2 = OMTGCardinality(card2_min, card2_max)
        
        # Parse restriction
        restriction = self._get_element_text(rel_elem, "restriction")
        
        return OMTGUserRestriction(name, class1, class2, cardinality1, cardinality2, restriction) 