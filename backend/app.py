import os
import io
import logging
import zipfile
from io import StringIO

from flask import Flask, request, send_file, send_from_directory, Response

from xml_parser import parse_xml, validate_xml
from oracle_generator import OMTG2SQL
from postgis_generator import OMTG2Postgis
from astpostgis_generator import OMTG2AstPostgis

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder=None)

WWW_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "www")
XSD_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schemas", "omtg-schema-template.xsd")


def _create_zip(ddl_content, static_content=None, dynamic_content=None):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("omtg-ddl-structure.sql", ddl_content)
        if static_content and len(static_content) > 0:
            zf.writestr("omtg-static-constraints.sql", static_content)
        if dynamic_content and len(dynamic_content) > 0:
            zf.writestr("omtg-dynamic-constraints.sql", dynamic_content)
    buf.seek(0)
    return buf


@app.route("/omtg2sql", methods=["POST"])
def omtg2sql():
    xml_string = request.get_data(as_text=True)
    logger.info("POST /omtg2sql (%d bytes)", len(xml_string))
    schema = parse_xml(xml_string)

    ddl_sw = StringIO()
    static_sw = StringIO()
    dynamic_sw = StringIO()

    mapper = OMTG2SQL(schema, ddl_sw, static_sw, dynamic_sw)
    mapper.mapOMTGSchemaToSQL()

    zip_buf = _create_zip(ddl_sw.getvalue(), static_sw.getvalue(), dynamic_sw.getvalue())
    return send_file(
        zip_buf,
        mimetype="application/zip",
        as_attachment=True,
        download_name="OMTG-Oracle.zip",
    )


@app.route("/omtg2postgis", methods=["POST"])
def omtg2postgis():
    xml_string = request.get_data(as_text=True)
    logger.info("POST /omtg2postgis (%d bytes)", len(xml_string))
    schema = parse_xml(xml_string)

    ddl_sw = StringIO()
    static_sw = StringIO()
    dynamic_sw = StringIO()

    mapper = OMTG2Postgis(schema, ddl_sw, static_sw, dynamic_sw)
    mapper.map_schema()

    zip_buf = _create_zip(ddl_sw.getvalue(), static_sw.getvalue(), dynamic_sw.getvalue())
    return send_file(
        zip_buf,
        mimetype="application/zip",
        as_attachment=True,
        download_name="OMTG-PostGIS.zip",
    )


@app.route("/omtg2astpostgis", methods=["POST"])
def omtg2astpostgis():
    xml_string = request.get_data(as_text=True)
    logger.info("POST /omtg2astpostgis (%d bytes)", len(xml_string))
    schema = parse_xml(xml_string)

    ddl_sw = StringIO()
    static_sw = StringIO()
    dynamic_sw = StringIO()

    mapper = OMTG2AstPostgis(schema, ddl_sw, static_sw, dynamic_sw)
    mapper.map_omtg_schema()

    combined_constraints = dynamic_sw.getvalue() + static_sw.getvalue()
    zip_buf = _create_zip(ddl_sw.getvalue(), dynamic_content=combined_constraints)
    return send_file(
        zip_buf,
        mimetype="application/zip",
        as_attachment=True,
        download_name="OMTG-AstPostgis.zip",
    )


@app.route("/XMLImporter", methods=["POST"])
def xml_importer():
    xml_string = request.get_data(as_text=True)
    logger.info("POST /XMLImporter (%d bytes)", len(xml_string))
    try:
        is_valid = validate_xml(XSD_PATH, xml_string)
        if is_valid:
            return Response(status=202)
        else:
            return Response(status=406)
    except Exception:
        logger.exception("XML validation failed")
        return Response(status=406)


@app.route("/")
def index():
    return send_from_directory(WWW_DIR, "index.html")


@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory(WWW_DIR, filename)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
