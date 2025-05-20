# OMTG Model Classes

This directory contains the specific classes that implement the OMT-G (Object Modeling Technique for Geographic Applications) model.

## Overview

OMT-G is a conceptual data model based on the Object Modeling Technique (OMT) with extensions for geographic applications. It provides constructs for modeling conventional (non-spatial) classes as well as different types of spatial classes and relationships.

## Class Descriptions

### `__init__.py`

Provides package exports to make imports cleaner throughout the application.

### `attribute.py`

Implements the `OMTGAttribute` class, which represents an attribute in a class:
- Name and data type
- Constraints (primary key, not null)
- Size properties (length, scale)
- Default values
- Domain values (enumeration)

### `cardinality.py`

Implements the `OMTGCardinality` class, which represents the cardinality of a relationship:
- Minimum and maximum values
- Convenience methods to check for common cardinalities (1:1, 1:n, n:m)

### `class_model.py`

Implements the `OMTGClass` class, which represents a class in the OMT-G model:
- Name and type (conventional or spatial)
- Collection of attributes
- Methods to identify primary keys
- Methods to determine class type (conventional, spatial, tesselation, etc.)

### `schema.py`

Implements the `OMTGSchema` class, which is the top-level container:
- Collections of classes and relationships
- Methods to access classes by name
- Methods to identify classes with specific characteristics (in generalizations, etc.)
- Methods to query relationships by type

### `relationship.py`

Implements the base `OMTGRelationship` class that all specific relationship types extend:
- Basic relationship properties
- Type identification methods

### `conventional_relationship.py`

Implements the `OMTGConventionalRelationship` class for standard relationships:
- Class references with cardinalities
- Relationship name
- Methods to identify cardinality patterns

### `topological_relationship.py`

Implements the `OMTGTopologicalRelationship` class for spatial relationships:
- Spatial relations (contains, touches, overlaps, etc.)
- Optional distance constraint
- Methods to check spatial relation types

### `generalization.py`

Base class for generalization relationships with common functionality.

### `conventional_generalization.py`

Implements the `OMTGConventionalGeneralization` class:
- Superclass and subclasses
- Participation constraints (total/partial)
- Disjointness constraints (disjoint/overlapping)

### `conceptual_generalization.py`

Implements the `OMTGConceptualGeneralization` class:
- Similar to conventional generalization
- Additional scale/shape distinction

### `aggregation.py`

Implements both conventional and spatial aggregation classes:
- `OMTGConventionalAggregation` for non-spatial whole-part relationships
- `OMTGSpatialAggregation` for spatial whole-part relationships

### `network.py`

Implements the `OMTGNetwork` class:
- Relationships between nodes and arcs in a network
- Network name and connected classes

### `user_restriction.py`

Implements the `OMTGUserRestriction` class:
- Custom spatial constraints between classes
- Boolean indicator of whether the relation can occur
- Associated spatial relations 