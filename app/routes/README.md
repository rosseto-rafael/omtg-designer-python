# Routes

This directory contains the API route definitions for the OMTG Designer backend.

## Overview

The routes act as the interface between HTTP clients and the application's business logic. They handle incoming requests, delegate to the appropriate services, and format responses.

## Files

### `omtg_routes.py`

This file defines a Flask Blueprint with three main API endpoints:

#### 1. `/XMLImporter` (POST)

- **Purpose**: Validates an OMT-G XML document against the schema
- **Request**: Raw XML content in the request body
- **Response**:
  - Status 202 with JSON `{"valid": true, "message": "Valid XML document"}` if valid
  - Status 400 with JSON `{"valid": false, "message": "Invalid XML document"}` if invalid
- **Implementation**: Uses the `XMLImporterService` to validate the XML

#### 2. `/omtg2sql` (POST)

- **Purpose**: Converts an OMT-G XML document to Oracle SQL scripts
- **Request**: Raw XML content in the request body
- **Response**: ZIP file containing SQL scripts (DDL, static constraints, dynamic constraints)
  - `mimetype='octet/stream'`
  - `download_name='OMTG-SQL.zip'`
- **Implementation**: Uses the `OMTG2SQLService` to process the XML and generate SQL

#### 3. `/omtg2postgis` (POST)

- **Purpose**: Converts an OMT-G XML document to PostGIS SQL scripts
- **Request**: Raw XML content in the request body
- **Response**: ZIP file containing SQL scripts (DDL, static constraints, dynamic constraints)
  - `mimetype='octet/stream'`
  - `download_name='OMTG-Postgis.zip'`
- **Implementation**: Uses the `OMTG2PostgisService` to process the XML and generate SQL

## Error Handling

All routes include try-except blocks to catch and handle exceptions:
- Any exceptions are converted to string responses with a 500 status code
- This provides basic error reporting to clients

## Blueprint Registration

The Blueprint (`bp`) defined in this module is registered in the `app/__init__.py` file during application creation. 