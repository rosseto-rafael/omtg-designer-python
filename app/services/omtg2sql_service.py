import io

from app.utils.xml_parser import XMLParser
from app.utils.zip_util import ZipUtil

class OMTG2SQLService:
    """
    Service for converting OMTG XML to Oracle SQL.
    """
    
    def __init__(self):
        self.parser = XMLParser()
        
    def process_xml(self, xml_string):
        """
        Process an XML string and generate Oracle SQL scripts.
        
        Args:
            xml_string (str): The XML string to process
            
        Returns:
            bytes: A ZIP file containing the SQL scripts
        """
        # Parse the XML into an OMTG schema
        omtg_schema = self.parser.parse_omtg_schema(xml_string)
        if not omtg_schema:
            raise ValueError("Invalid XML document")
        
        # Create SQL writers
        ddl_sw = io.StringIO()
        static_sw = io.StringIO()
        dynamic_sw = io.StringIO()
        
        # Generate SQL
        self._generate_sql(omtg_schema, ddl_sw, static_sw, dynamic_sw)
        
        # Create ZIP file
        return ZipUtil.create_zip_file(ddl_sw, static_sw, dynamic_sw)
    
    def _generate_sql(self, omtg_schema, ddl_sw, static_sw, dynamic_sw):
        """
        Generate Oracle SQL from an OMTG schema.
        
        Args:
            omtg_schema: The OMTG schema
            ddl_sw: StringIO for DDL SQL
            static_sw: StringIO for static constraints SQL
            dynamic_sw: StringIO for dynamic constraints SQL
        """
        # Map classes not in generalization
        for omtg_class in omtg_schema.get_classes_not_in_generalization():
            self._map_class(omtg_class, ddl_sw)
        
        # Map generalizations
        for rel in omtg_schema.relationships.values():
            if rel.type_equals("conventional-generalization"):
                super_class = omtg_schema.get_class(rel.get_super_class())
                sub_classes = omtg_schema.get_sub_classes_by_generalization(rel)
                
                if rel.is_total():
                    if rel.is_disjoint():
                        self._map_conventional_generalization_total_disjoint(rel, super_class, sub_classes, ddl_sw, static_sw, dynamic_sw)
                    else:
                        self._map_conventional_generalization_total_overlap(rel, super_class, sub_classes, ddl_sw, static_sw, dynamic_sw)
                else:
                    if rel.is_disjoint():
                        self._map_conventional_generalization_partial_disjoint(rel, super_class, sub_classes, ddl_sw, static_sw, dynamic_sw)
                    else:
                        self._map_conventional_generalization_partial_overlap(rel, super_class, sub_classes, ddl_sw, static_sw, dynamic_sw)
            
            elif rel.type_equals("conceptual-generalization"):
                super_class = omtg_schema.get_class(rel.get_super_class())
                sub_classes = omtg_schema.get_sub_classes_by_generalization(rel)
                
                if rel.is_disjoint():
                    self._map_conceptual_generalization_disjoint(rel, super_class, sub_classes, ddl_sw, static_sw, dynamic_sw)
                else:
                    self._map_conceptual_generalization_overlap(rel, super_class, sub_classes, ddl_sw, static_sw, dynamic_sw)
        
        # Map other relationships
        super_classes = omtg_schema.get_super_classes_of_total_generalization()
        
        for rel in omtg_schema.get_relationships_without_generalization():
            class_a = omtg_schema.get_class(rel.get_class1())
            class_b = omtg_schema.get_class(rel.get_class2())
            
            # Check if classes are tesselations
            is_tesselation = class_a.is_tesselation() or class_b.is_tesselation()
            
            class_a_list = None
            if class_a in super_classes:
                class_a_list = omtg_schema.get_sub_classes_by_generalization(class_a)
                
            class_b_list = None
            if class_b in super_classes:
                class_b_list = omtg_schema.get_sub_classes_by_generalization(class_b)
            
            # Map different relationship types
            if rel.type_equals("conventional-relationship"):
                if rel.cardinality_is_equal("1:1"):
                    self._map_conventional_relationship_11(rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw)
                elif rel.cardinality_is_equal("1:n"):
                    self._map_conventional_relationship_1n(rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw)
                elif rel.cardinality_is_equal("n:1"):
                    self._map_conventional_relationship_n1(rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw)
                else:
                    self._map_conventional_relationship_nm(rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw)
            
            elif rel.type_equals("topological-relationship") and not is_tesselation:
                self._map_topological_relationship(rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw)
            
            elif rel.type_equals("conventional-aggregation"):
                self._map_conventional_aggregation(rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw)
            
            elif rel.type_equals("spatial-aggregation") and not is_tesselation:
                self._map_spatial_aggregation(rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw)
            
            elif rel.type_equals("network"):
                if class_b.type.lower() == "node":
                    # class_a = arc, class_b = node
                    self._map_network(rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw)
                else:
                    # class_a = node, class_b = arc
                    self._map_network(rel, class_b, class_a, class_b_list, class_a_list, ddl_sw, static_sw, dynamic_sw)
            
            elif rel.type_equals("user-restriction") and not is_tesselation:
                self._map_user_restriction(rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw)
    
    # The following methods would implement the actual SQL generation logic
    # For brevity, we'll just add stubs that would be filled with actual logic
    
    def _map_class(self, omtg_class, ddl_sw):
        """Map a class to SQL"""
        # This would generate the CREATE TABLE statement for the class
        ddl_sw.write(f"-- Creating table for {omtg_class.name}\n")
        ddl_sw.write(f"CREATE TABLE {omtg_class.name} (\n")
        
        # Add columns for attributes
        columns = []
        primary_keys = []
        
        for attr in omtg_class.attributes:
            column_def = f"  {attr.name} {self._map_type(attr.type)}"
            
            if attr.length:
                column_def += f"({attr.length}"
                if attr.scale:
                    column_def += f", {attr.scale}"
                column_def += ")"
                
            if attr.is_not_null:
                column_def += " NOT NULL"
                
            if attr.default:
                column_def += f" DEFAULT {attr.default}"
                
            columns.append(column_def)
            
            if attr.is_key:
                primary_keys.append(attr.name)
        
        # If spatial, add geometry column
        if not omtg_class.is_conventional():
            columns.append(f"  geom SDO_GEOMETRY")
        
        # Add primary key constraint if we have primary keys
        if primary_keys:
            pk_constraint = f"  CONSTRAINT PK_{omtg_class.name} PRIMARY KEY ({', '.join(primary_keys)})"
            columns.append(pk_constraint)
        
        ddl_sw.write(',\n'.join(columns))
        ddl_sw.write("\n);\n\n")
    
    def _map_type(self, attr_type):
        """Map an OMTG attribute type to an Oracle SQL type"""
        type_mapping = {
            "INTEGER": "NUMBER",
            "DOUBLE": "NUMBER",
            "VARCHAR": "VARCHAR2",
            "CHAR": "CHAR",
            "DATE": "DATE",
            "BOOLEAN": "NUMBER(1)",
            "TIMESTAMP": "TIMESTAMP",
        }
        
        return type_mapping.get(attr_type.upper(), attr_type)
    
    # Generalization mapping methods
    def _map_conventional_generalization_total_disjoint(self, rel, super_class, sub_classes, ddl_sw, static_sw, dynamic_sw):
        """Map a conventional total disjoint generalization"""
        pass
    
    def _map_conventional_generalization_total_overlap(self, rel, super_class, sub_classes, ddl_sw, static_sw, dynamic_sw):
        """Map a conventional total overlap generalization"""
        pass
    
    def _map_conventional_generalization_partial_disjoint(self, rel, super_class, sub_classes, ddl_sw, static_sw, dynamic_sw):
        """Map a conventional partial disjoint generalization"""
        pass
    
    def _map_conventional_generalization_partial_overlap(self, rel, super_class, sub_classes, ddl_sw, static_sw, dynamic_sw):
        """Map a conventional partial overlap generalization"""
        pass
    
    def _map_conceptual_generalization_disjoint(self, rel, super_class, sub_classes, ddl_sw, static_sw, dynamic_sw):
        """Map a conceptual disjoint generalization"""
        pass
    
    def _map_conceptual_generalization_overlap(self, rel, super_class, sub_classes, ddl_sw, static_sw, dynamic_sw):
        """Map a conceptual overlap generalization"""
        pass
    
    # Relationship mapping methods
    def _map_conventional_relationship_11(self, rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw):
        """Map a conventional 1:1 relationship"""
        pass
    
    def _map_conventional_relationship_1n(self, rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw):
        """Map a conventional 1:n relationship"""
        pass
    
    def _map_conventional_relationship_n1(self, rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw):
        """Map a conventional n:1 relationship"""
        pass
    
    def _map_conventional_relationship_nm(self, rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw):
        """Map a conventional n:m relationship"""
        pass
    
    def _map_topological_relationship(self, rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw):
        """Map a topological relationship"""
        pass
    
    def _map_conventional_aggregation(self, rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw):
        """Map a conventional aggregation"""
        pass
    
    def _map_spatial_aggregation(self, rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw):
        """Map a spatial aggregation"""
        pass
    
    def _map_network(self, rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw):
        """Map a network relationship"""
        pass
    
    def _map_user_restriction(self, rel, class_a, class_b, class_a_list, class_b_list, ddl_sw, static_sw, dynamic_sw):
        """Map a user restriction"""
        pass 