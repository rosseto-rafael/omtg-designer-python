# Resources

This directory contains static resources used by the OMTG Designer backend.

## Overview

The resources include reference files, templates, and configuration that are not code but are required for the application to function correctly.

## Files

### `omtg-schema-template.xsd`

This is the XML Schema Definition (XSD) file that defines the structure of valid OMT-G XML documents:

- **Purpose**: Validation of XML documents against the OMT-G standard
- **Used by**: `XMLValidator` to ensure XML conformity
- **Format**: W3C XML Schema Definition

**Key Components**:

1. **Schema Root Element**:
   - `omtg-conceptual-schema`: The root element for any OMT-G model

2. **Class Definitions**:
   - Defines the structure for OMT-G classes
   - Includes conventional and spatial class types
   - Attribute definitions with various data types and constraints

3. **Relationship Definitions**:
   - Conventional relationships
   - Topological relationships
   - Aggregations (conventional and spatial)
   - Network relationships
   - Generalizations (conventional and conceptual)
   - User restrictions

4. **Spatial Types**:
   - Point, line, polygon
   - TIN, isolines
   - Planar subdivision, tesselation
   - Network structures (nodes, unidirectional lines, bidirectional lines)

5. **Constraints**:
   - Key and keyref constraints to ensure referential integrity
   - Enumeration constraints for specific values
   - Cardinality constraints

## Usage

The schema is loaded by the `XMLValidator` utility class to validate incoming XML documents before they are parsed and processed. This ensures that only well-formed and valid OMT-G models are accepted for processing. 