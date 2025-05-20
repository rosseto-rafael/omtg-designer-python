# Utils

This directory contains utility classes and helper functions used throughout the OMTG Designer backend.

## Overview

The utilities provide common functionality that is shared across different parts of the application, especially for XML processing and file generation.

## Files

### `xml_parser.py`

This utility handles parsing XML documents into OMT-G model objects:

- **Class**: `XMLParser`
- **Key method**: `parse_omtg_schema(xml_string)`
- **Functionality**:
  - Safely parses XML using `defusedxml` to prevent XML vulnerabilities
  - Validates the XML against the OMT-G schema
  - Constructs a complete object model of the OMT-G schema
  - Handles parsing of classes, attributes, and various relationship types
  - Returns an `OMTGSchema` object with all components
- **Implementation Details**:
  - Uses the visitor pattern to process XML elements
  - Handles different kinds of relationships with specialized parsers
  - Provides robust error handling during parsing

### `xml_validator.py`

This utility validates XML documents against the OMT-G schema:

- **Class**: `XMLValidator`
- **Key method**: `validate_xml(xml_string)`
- **Functionality**:
  - Validates XML against the OMT-G schema definition
  - Returns a boolean indicating validity
  - Uses the `xmlschema` library for validation
  - Loads the schema from the resources directory

### `zip_util.py`

This utility generates ZIP files containing SQL scripts:

- **Class**: `ZipUtil`
- **Key method**: `create_zip_file(ddl_sw, static_sw, dynamic_sw)`
- **Functionality**:
  - Creates a ZIP file in memory from multiple StringIO objects
  - Each StringIO object contains a different SQL script
  - Returns the ZIP file as bytes
  - Ensures proper file naming and encoding
- **Implementation Details**:
  - Uses Python's built-in `zipfile` module
  - Creates files with standard names for DDL, static constraints, and dynamic constraints
  - Handles the conversion of StringIO data to bytes
  - Ensures proper closing of resources

## Common Pattern

These utility classes are designed to be:
1. Focused on a single responsibility
2. Reusable across different parts of the application
3. Independent of the application's domain logic when possible
4. Well-encapsulated with clear interfaces 