# Models

This directory contains the data model classes that represent OMT-G (Object Modeling Technique for Geographic Applications) conceptual model elements.

## Overview

The models represent the structural components of an OMT-G schema, including classes, attributes, and relationships. These are used throughout the application to represent the conceptual model in memory, allowing for conversion to various SQL implementations.

## Structure

### `omtg/` Directory

This subdirectory contains all the specific model classes for OMT-G elements:

* `__init__.py` - Package exports for easy imports
* `attribute.py` - Represents class attributes with types and constraints
* `cardinality.py` - Represents relationship cardinalities (1:1, 1:n, n:m)
* `class_model.py` - Represents classes in OMT-G (conventional and spatial)
* `schema.py` - The top-level container that holds all classes and relationships
* `relationship.py` - Base class for all relationship types

#### Relationship Types

Various specialized relationship classes inherit from the base `relationship.py`:

* `conventional_relationship.py` - Standard relationships with cardinalities
* `topological_relationship.py` - Spatial relationships with topological constraints
* `generalization.py` - Inheritance hierarchies between classes
* `conventional_generalization.py` - Standard generalization
* `conceptual_generalization.py` - Specialized generalization for conceptual differences
* `aggregation.py` - Whole-part relationships
* `network.py` - Network relationships between nodes and arcs
* `user_restriction.py` - Custom spatial restrictions defined by users

## Key Concepts

### OMTGSchema

This is the root class that contains all elements of an OMT-G schema, including classes and relationships. It provides methods to access classes and relationships, as well as to identify specific patterns like classes in generalization hierarchies.

### OMTGClass

Represents a class in the OMT-G model, which can be either conventional (non-spatial) or one of several spatial types (point, line, polygon, etc.). It contains attributes and has methods to identify its characteristics.

### OMTGAttribute

Represents an attribute of a class, including its name, type, constraints (primary key, not null), and other properties like length and scale for numeric types.

### Relationships

Various relationship types connect classes in different ways:
- Conventional relationships with cardinalities
- Topological relationships for spatial constraints
- Generalizations for inheritance hierarchies
- Aggregations for composite structures
- Networks for connecting nodes via arcs

Each relationship type has its own properties and methods to support SQL generation. 