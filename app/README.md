# App Package

This directory contains the main Flask application for the OMTG Designer backend.

## Overview

The `app` package is organized in a layered architecture to provide clear separation of concerns:

1. The **routes** layer handles HTTP requests and defines API endpoints
2. The **services** layer implements the business logic
3. The **models** layer defines the data structures
4. The **utils** layer provides helper functionality

## Components

### `__init__.py`

This file initializes the Flask application, configures CORS, and registers the API routes.

### `models/`

Contains the data model definitions that represent the OMT-G conceptual model elements.

* `omtg/` - Specific OMT-G model classes:
  * `attribute.py` - Defines attributes with types and constraints
  * `cardinality.py` - Represents relationship cardinalities (1:1, 1:n, etc.)
  * `class_model.py` - Represents OMT-G classes (conventional and spatial)
  * `schema.py` - The top-level schema container
  * `relationship.py` - Base class for all relationship types
  * Various specialized relationship models for different types of connections

### `routes/`

Contains the API endpoint definitions:

* `omtg_routes.py` - Defines the three main API routes:
  * `/XMLImporter` - For XML validation
  * `/omtg2sql` - For Oracle SQL generation
  * `/omtg2postgis` - For PostGIS SQL generation

### `services/`

Contains the business logic for handling OMT-G models:

* `xml_importer_service.py` - Handles validation of XML against the schema
* `omtg2sql_service.py` - Converts OMT-G models to Oracle SQL scripts
* `omtg2postgis_service.py` - Converts OMT-G models to PostGIS SQL scripts

### `utils/`

Contains helper functions:

* `xml_parser.py` - Parses XML into OMT-G model objects
* `xml_validator.py` - Validates XML against the OMT-G schema
* `zip_util.py` - Creates ZIP files for SQL script delivery

### `resources/`

Contains static resources:

* `omtg-schema-template.xsd` - XML Schema Definition for validating OMT-G models

### `static/`

Contains static files served by Flask, such as frontend assets if present. 