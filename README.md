# OMTG Designer - Python Backend

This is the Python backend for the OMTG Designer application, which provides services for converting OMT-G conceptual models to SQL scripts for Oracle and PostGIS databases.

## Overview

The OMTG Designer Python backend is a Flask-based web application that handles OMT-G (Object Modeling Technique for Geographic Applications) models. It allows users to validate their models and convert them into database implementation scripts for both Oracle and PostGIS spatial databases.

Key features:
- XML validation for OMT-G models against the schema
- Converting OMT-G models to Oracle SQL scripts
- Converting OMT-G models to PostGIS SQL scripts
- REST API for integration with frontend applications

## Architecture

The application follows a layered architecture:

1. **Routes Layer**: API endpoints that handle HTTP requests and responses
2. **Services Layer**: Core business logic for validation and SQL script generation
3. **Models Layer**: Data structures representing OMT-G elements
4. **Utils Layer**: Helper utilities for XML parsing, validation, and file handling

## Requirements

- Python 3.8+
- Flask
- Flask-CORS
- defusedxml
- xmlschema
- lxml

## Installation

1. Clone the repository
2. Install the required packages:

```bash
pip install -r requirements.txt
```

## Running the Application

```bash
python run.py
```

The application will start on port 8080 by default.

## Running with Docker

### Using Docker Compose (Recommended)

```bash
docker-compose up
```

The application will be available at http://localhost:8080

### Using Docker directly

```bash
docker build -t omtg-designer .
docker run -p 8080:8080 omtg-designer
```

The application will be available at http://localhost:8080

## API Endpoints

### XML Validation

```
POST /XMLImporter
```

Validates an OMT-G XML document against the schema.

**Request Body**: Raw XML content of the OMT-G model
**Response**: JSON with validation status
  - Status 202: Valid XML
  - Status 400: Invalid XML

Example response:
```json
{
  "valid": true,
  "message": "Valid XML document"
}
```

### Oracle SQL Generation

```
POST /omtg2sql
```

Converts an OMT-G XML document to Oracle SQL scripts and returns them as a ZIP file.

**Request Body**: Raw XML content of the OMT-G model
**Response**: ZIP file containing SQL scripts

### PostGIS SQL Generation

```
POST /omtg2postgis
```

Converts an OMT-G XML document to PostGIS SQL scripts and returns them as a ZIP file.

**Request Body**: Raw XML content of the OMT-G model
**Response**: ZIP file containing SQL scripts

## Project Structure

```
omtg-python/
├── app/                         # Main application package
│   ├── __init__.py              # Flask application initialization
│   ├── models/                  # Data models
│   │   └── omtg/                # OMTG data models
│   │       ├── attribute.py     # Attribute model
│   │       ├── cardinality.py   # Cardinality model
│   │       ├── class_model.py   # Class model
│   │       ├── schema.py        # Schema model
│   │       ├── relationship.py  # Base relationship model
│   │       └── ...              # Other specialized models
│   ├── routes/                  # API route definitions
│   │   └── omtg_routes.py       # API endpoints
│   ├── services/                # Business logic services
│   │   ├── omtg2sql_service.py       # Oracle SQL generation
│   │   ├── omtg2postgis_service.py   # PostGIS SQL generation
│   │   └── xml_importer_service.py   # XML validation
│   ├── utils/                   # Utility functions
│   │   ├── xml_parser.py        # XML parsing utilities
│   │   ├── xml_validator.py     # XML validation utilities
│   │   └── zip_util.py          # ZIP file creation utilities
│   └── resources/               # Static resources
│       └── omtg-schema-template.xsd  # XML schema for validation
├── run.py                       # Application entry point
├── requirements.txt             # Python dependencies
├── Dockerfile                   # Docker configuration
├── docker-compose.yml           # Docker Compose configuration
└── README.md                    # Project documentation
```

## Key Components

### Models Layer
The models represent the structural components of the OMT-G conceptual model:
- `OMTGSchema`: Top-level container for all classes and relationships
- `OMTGClass`: Represents a conventional or spatial class in the schema
- `OMTGAttribute`: Class attributes with their types and constraints
- Various relationship types:
  - `OMTGConventionalRelationship`: Standard relationships with cardinalities
  - `OMTGTopologicalRelationship`: Spatial relationships with topological constraints
  - `OMTGGeneralization`: Inheritance hierarchies
  - `OMTGAggregation`: Whole-part relationships
  - `OMTGNetwork`: Network structures with nodes and arcs

### Services Layer
- `XMLImporterService`: Handles XML validation against the schema
- `OMTG2SQLService`: Generates Oracle SQL scripts from OMT-G models
- `OMTG2PostgisService`: Generates PostGIS SQL scripts from OMT-G models

### Utils Layer
- `XMLParser`: Parses XML documents into OMTG model objects
- `XMLValidator`: Validates XML against the OMT-G schema
- `ZipUtil`: Creates ZIP files for SQL script delivery

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is released under the MIT License. 