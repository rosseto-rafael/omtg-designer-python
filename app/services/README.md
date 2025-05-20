# Services

This directory contains the core business logic services of the OMTG Designer backend.

## Overview

The services layer implements the application's core functionality, separated from HTTP handling and data modeling. Each service is responsible for a specific domain function related to OMT-G models.

## Files

### `xml_importer_service.py`

This service handles validation of OMT-G XML documents against the schema:

- **Class**: `XMLImporterService`
- **Key method**: `validate_xml(xml_string)`
- **Functionality**:
  - Validates that an XML string conforms to the OMT-G schema
  - Returns a dictionary with validation status and message
  - Uses `XMLValidator` from the utils layer

### `omtg2sql_service.py`

This service converts OMT-G XML documents to Oracle SQL scripts:

- **Class**: `OMTG2SQLService`
- **Key method**: `process_xml(xml_string)`
- **Functionality**:
  - Parses the XML into an OMT-G schema object
  - Generates DDL (Data Definition Language) SQL scripts
  - Generates static constraints SQL scripts
  - Generates dynamic constraints SQL scripts
  - Creates a ZIP file containing all generated scripts
  - Uses `XMLParser` and `ZipUtil` from the utils layer
- **Implementation Details**:
  - Maps classes not in generalization hierarchies
  - Maps different types of generalizations (total/partial, disjoint/overlapping)
  - Maps various relationship types (conventional, topological, aggregation, network)
  - Handles different cardinality patterns (1:1, 1:n, n:m)
  - Generates appropriate constraints for spatial classes

### `omtg2postgis_service.py`

This service converts OMT-G XML documents to PostGIS SQL scripts:

- **Class**: `OMTG2PostgisService`
- **Key method**: `process_xml(xml_string)`
- **Functionality**:
  - Similar to `OMTG2SQLService` but tailored for PostGIS
  - Parses the XML into an OMT-G schema object
  - Generates DDL SQL scripts with PostGIS-specific data types
  - Generates static constraints SQL scripts
  - Generates dynamic constraints SQL scripts
  - Creates a ZIP file containing all generated scripts
  - Uses `XMLParser` and `ZipUtil` from the utils layer
- **Implementation Details**:
  - Uses PostGIS geometry types and functions instead of Oracle SDO_GEOMETRY
  - Handles spatial relationships using PostGIS spatial functions
  - Implements different indexing strategies appropriate for PostGIS

## Common Pattern

All services follow a similar pattern:
1. The service constructor initializes any needed dependencies
2. A main processing method takes an XML string as input
3. The method delegates to private helper methods for specific tasks
4. The result is returned in an appropriate format (validation status or ZIP file) 