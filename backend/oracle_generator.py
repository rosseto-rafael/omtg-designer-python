"""Oracle SQL generator for OMTG schemas."""

import os

from omtg_model import OMTGCardinality
from format_sql import FormatSQL
from sql_writer import SQLWriter

_TEMPLATE_DIR = os.path.join(os.path.dirname(__file__), 'templates', 'oracle')


# ---------------------------------------------------------------------------
# OMTG2OracleSQLMapper
# ---------------------------------------------------------------------------

class OMTG2OracleSQLMapper:

    @staticmethod
    def map_attribute_type(attr_type, length, scale):
        if attr_type and attr_type.lower() == "varchar":
            return "VARCHAR2(" + (length if length else "50") + ")"
        if attr_type and attr_type.lower() == "real":
            return "NUMBER"
        if attr_type and attr_type.lower() == "time":
            return "TIMESTAMP"
        if attr_type and attr_type.lower() == "text":
            return "VARCHAR2(300)"
        return attr_type.upper() if attr_type else ""

    @staticmethod
    def map_class_type(class_type):
        if not class_type:
            return "UNKNOWN_GEOMETRY"
        ct = class_type.lower()
        if ct in ("point", "node", "sample"):
            return "POINT"
        if ct == "line":
            return "LINE"
        if ct in ("polygon", "tin", "isolines", "planar-subdivision"):
            return "POLYGON"
        if ct in ("un-line", "bi-line"):
            return "LINESTRING"
        if ct == "tesselation":
            return ""
        return "UNKNOWN_GEOMETRY"


# ---------------------------------------------------------------------------
# OracleDDLWriter
# ---------------------------------------------------------------------------

class OracleDDLWriter(SQLWriter):

    def __init__(self, output):
        super().__init__(output)
        self._create_sa_aux_table = True
        self._create_spatial_error_table = True

    # ---- column helpers ----

    def _appendColumn(self, columnName, columnType, defaultValue=None,
                      notNullValue=False, prefix=None, hasComma=True):
        sql = columnName.strip() + " " + columnType.strip()
        if prefix is not None:
            sql = prefix + "_" + sql
        if defaultValue is not None:
            sql += " DEFAULT '" + defaultValue + "'"
        if notNullValue:
            sql += " NOT NULL"
        if hasComma:
            sql += ","
        self.appendSQL(sql, 2)

    def _appendColumnSimple(self, columnName, columnType, hasComma):
        self._appendColumn(columnName, columnType, hasComma=hasComma)

    def _appendColumnWithComma(self, columnName, columnType, prefix, hasComma):
        self._appendColumn(columnName, columnType, prefix=prefix, hasComma=hasComma)

    def _appendColumns(self, columnsName, columnsType, length, scale,
                       notNullColumns, defaultColumns, spatialType,
                       sizeColumns, numberPrimaryKeys, hasDomain):
        for i in range(len(columnsName)):
            if sizeColumns[i] is None or str(sizeColumns[i]).lower() == "1":
                self._appendColumn(
                    columnsName[i],
                    OMTG2OracleSQLMapper.map_attribute_type(
                        columnsType[i], length[i], scale[i]),
                    defaultValue=defaultColumns[i],
                    notNullValue=notNullColumns[i],
                )

        has_trailing = numberPrimaryKeys > 0 or hasDomain
        if spatialType and spatialType.lower() == "tesselation":
            self._appendColumnSimple("geom", "MDSYS.SDO_GEORASTER", has_trailing)
        elif spatialType and spatialType.lower() != "conventional":
            self._appendColumnSimple("geom", "MDSYS.SDO_GEOMETRY", has_trailing)

    def _appendColumnsFK(self, columns, types, length, scale, prefix):
        for i in range(len(columns)):
            is_last = (i == len(columns) - 1)
            self._appendColumnWithComma(
                columns[i],
                OMTG2OracleSQLMapper.map_attribute_type(types[i], length[i], scale[i]),
                prefix,
                not is_last,
            )

    def _appendColumnsWithComma(self, columns, types, length, scale, prefix):
        for i in range(len(columns)):
            self._appendColumnWithComma(
                columns[i],
                OMTG2OracleSQLMapper.map_attribute_type(types[i], length[i], scale[i]),
                prefix,
                True,
            )

    # ---- check constraints ----

    def _appendCheckConstraints(self, domainColumns, columnsName, numberOfPrimaryKeys):
        for i in range(len(domainColumns)):
            if domainColumns[i] is not None:
                check = ("CONSTRAINT CHECK_" + columnsName[i] +
                         " CHECK (" + columnsName[i] + " IN (" +
                         FormatSQL.toStringWithTokenSeparator(domainColumns[i]) +
                         "))")
                if numberOfPrimaryKeys > 0:
                    self.appendSQL(check + ",", 2)
                else:
                    self.appendSQL(check, 2)

    # ---- public methods ----

    def appendCreateTable(self, tableName, columnsName, columnsType, length, scale,
                          keysName, notNullColumns, defaultColumns, spatialType,
                          domainColumns, sizeColumns, hasDomain):
        self.appendComment("Create table " + tableName)
        self.appendSQL("CREATE TABLE " + tableName + " (")
        self._appendColumns(columnsName, columnsType, length, scale,
                            notNullColumns, defaultColumns, spatialType,
                            sizeColumns, len(keysName), hasDomain)
        self._appendCheckConstraints(domainColumns, columnsName, len(keysName))
        if len(keysName) > 0:
            self.appendSQL(
                "CONSTRAINT pk_" + tableName +
                " PRIMARY KEY (" + FormatSQL.toString(keysName) + ")", 2)
        self.appendSQL(");")
        self.appendSQL("/")

    def appendCreateTableMN(self, tableName, tableA, tableB,
                            columnsNameM, columnsTypeM, lengthM, scaleM,
                            columnsNameN, columnsTypeN, lengthN, scaleN):
        self.appendComment("Create table " + tableName)
        self.appendSQL("CREATE TABLE " + tableName + " (")
        self._appendColumnsWithComma(columnsNameM, columnsTypeM, lengthM, scaleM, tableA)
        self._appendColumnsWithComma(columnsNameN, columnsTypeN, lengthN, scaleN, tableB)
        self.appendSQL(
            "CONSTRAINT pk_" + tableName +
            " PRIMARY KEY (" + FormatSQL.toString(columnsNameM, tableA) + "," +
            FormatSQL.toString(columnsNameN, tableB) + ")", 2)
        self.appendSQL(");")
        self.appendSQL("/")

    def appendAlterTableAddColumn(self, relationshipName, mainTableName,
                                  secTableName, keysName, keysType, length, scale):
        self.appendComment("Add new column (foreign key) on table " +
                           mainTableName + " due " + relationshipName)
        self.appendSQL("ALTER TABLE " + mainTableName + " ADD (")
        self._appendColumnsFK(keysName, keysType, length, scale, secTableName)
        self.appendSQL(");")
        self.appendSQL("/")

    def appendAlterTableAddForeignKeyConstraints(self, relationshipName,
                                                 mainTableName, secTableName,
                                                 keysName):
        self.appendComment("Add foreign key constraint on table " +
                           mainTableName + " due " + relationshipName)
        self.appendSQL("ALTER TABLE " + mainTableName + " ADD")
        self.appendSQL(
            "CONSTRAINT fk_" +
            FormatSQL.validateLengthName(mainTableName) + "_ref_" +
            FormatSQL.validateLengthName(secTableName), 2)
        self.appendSQL(
            "FOREIGN KEY (" + FormatSQL.toString(keysName, secTableName) + ")", 2)
        self.appendSQL(
            "REFERENCES " + secTableName +
            "(" + FormatSQL.toString(keysName) + ");", 2)
        self.appendSQL("/")

    def appendAlterTableAddForeignKeyConstraintsMN(self, relationshipName,
                                                   mainTableName,
                                                   tableNameM, keysNameTableM,
                                                   tableNameN, keysNameTableN):
        self.appendAlterTableAddForeignKeyConstraints(
            relationshipName, mainTableName, tableNameM, keysNameTableM)
        self.appendAlterTableAddForeignKeyConstraints(
            relationshipName, mainTableName, tableNameN, keysNameTableN)

    def appendInsertIntoUserSdoGeomMetadata(self, tableName, srid,
                                            geomColumnName="geom"):
        self.appendComment(
            "Insert the geom column of " + tableName +
            " into metadata table USER_SDO_GEOM_METADATA")
        self.appendSQL(
            "INSERT INTO USER_SDO_GEOM_METADATA "
            "(TABLE_NAME, COLUMN_NAME, DIMINFO, SRID)")
        self.appendSQL(
            "VALUES ('" + tableName + "', '" + geomColumnName + "',", 2)
        self.appendSQL("MDSYS.SDO_DIM_ARRAY", 4)
        self.appendSQL(
            "(MDSYS.SDO_DIM_ELEMENT('X', -180.000000000, 180.000000000, 0.005),", 6)
        self.appendSQL(
            "MDSYS.SDO_DIM_ELEMENT('Y', -90.000000000, 90.000000000, 0.005)),", 6)
        self.appendSQL("'29100');", 4)
        self.appendSQL("/")

    def appendCreateSpatialIndex(self, tableName, geomType,
                                 geomColumnName="geom"):
        self.appendComment(
            "Create the spatial index on geom column of " + tableName)
        self.appendSQL(
            "CREATE INDEX SIDX_" + tableName + " ON " + tableName +
            "(" + geomColumnName + ")")
        self.appendSQL("INDEXTYPE IS MDSYS.SPATIAL_INDEX", 2)
        self.appendSQL(
            "PARAMETERS ('SDO_INDX_DIMS=2, LAYER_GTYPE=" + geomType + "');", 2)
        self.appendSQL("/")

    def _createMultivaluedTable(self, tableName, baseTableName,
                                keysName, keysType, keysLength, keysScale,
                                mvColName, mvColType, mvColLength, mvColScale):
        self.appendComment("Create multivalued table " + tableName)
        self.appendSQL("CREATE TABLE " + tableName + " (")
        self._appendColumnsWithComma(
            keysName, keysType, keysLength, keysScale, baseTableName)
        self._appendColumnSimple(
            mvColName,
            OMTG2OracleSQLMapper.map_attribute_type(mvColType, mvColLength, mvColScale),
            True)
        self.appendSQL(
            "CONSTRAINT pk_" + tableName + " PRIMARY KEY (" +
            FormatSQL.toString(keysName, baseTableName) + "," +
            mvColName + "),", 2)
        self.appendSQL(
            "CONSTRAINT fk_" + tableName + "_ref_" + baseTableName, 2)
        self.appendSQL(
            "FOREIGN KEY (" + FormatSQL.toString(keysName, baseTableName) + ")", 4)
        self.appendSQL(
            "REFERENCES " + baseTableName +
            "(" + FormatSQL.toString(keysName) + ")", 4)
        self.appendSQL(");")
        self.appendSQL("/")

    def createMultivaluedTables(self, tableName, columnsName, columnsType,
                                columnsLength, columnsScale,
                                keysName, keysType, keysLength, keysScale,
                                sizeAttribute):
        for i in range(len(sizeAttribute)):
            if sizeAttribute[i] is not None and str(sizeAttribute[i]) != "1":
                self._createMultivaluedTable(
                    columnsName[i] + "_" + tableName, tableName,
                    keysName, keysType, keysLength, keysScale,
                    columnsName[i], columnsType[i],
                    columnsLength[i], columnsScale[i])

    def createSaAuxTable(self):
        if self._create_sa_aux_table:
            self.appendComment(
                "Create the Sa_aux table to support "
                "spatial aggregation constraint")
            self.appendSQL("CREATE TABLE Sa_aux (")
            self._appendColumnSimple("w_rowid", "ROWID", True)
            self._appendColumnSimple("p_rowid", "ROWID", True)
            self._appendColumnSimple("p_geom", "MDSYS.SDO_GEOMETRY", False)
            self.appendSQL(");")
            self.appendSQL("/")
        self._create_sa_aux_table = False

    def createSpatialErrorTable(self):
        if self._create_spatial_error_table:
            self.appendComment(
                "Create the Spatial_error table to contains "
                "spatial integrity constraint error messages")
            self.appendSQL("CREATE TABLE Spatial_error (")
            self._appendColumnSimple("type", "VARCHAR2(100)", True)
            self._appendColumnSimple("error", "VARCHAR2(500)", False)
            self.appendSQL(");")
            self.appendSQL("/")
        self._create_spatial_error_table = False


# ---------------------------------------------------------------------------
# OracleOnLineConstraintsWriter
# ---------------------------------------------------------------------------

class OracleOnLineConstraintsWriter(SQLWriter):

    def __init__(self, output):
        super().__init__(output)

    @staticmethod
    def _readTemplateLines(filename):
        filepath = os.path.join(_TEMPLATE_DIR, filename)
        with open(filepath, 'r') as f:
            return [line.rstrip('\r\n') for line in f]

    # ---- private processing helpers ----

    @staticmethod
    def _processTableNames(sql, aTableName, bTableName, bTableKeys):
        if "<VAL_TOP_REL_NAME>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<VAL_TOP_REL_NAME>",
                FormatSQL.validateLengthName(aTableName) + "_" +
                FormatSQL.validateLengthName(bTableName))
        if "<B_TABLE_NAME>" in sql:
            sql = FormatSQL.replaceAll(sql, "<B_TABLE_NAME>", bTableName)
        if "<A_TABLE_NAME>" in sql:
            sql = FormatSQL.replaceAll(sql, "<A_TABLE_NAME>", aTableName)
        if "<B_TABLE_KEYS>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<B_TABLE_KEYS>",
                FormatSQL.columnsToString2(bTableKeys, ":NEW.", ""))
        return sql

    @staticmethod
    def _processSpatialRelation(sql, aTableName, bTableName,
                                bTableKeys, spatialRelation):
        sql = OracleOnLineConstraintsWriter._processTableNames(
            sql, aTableName, bTableName, bTableKeys)
        if "<COMMENT>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<COMMENT>",
                "-- Validate the topological relationship "
                "between " + aTableName + " and " + bTableName)
        if "<SPATIAL_RELATION_MASK>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<SPATIAL_RELATION_MASK>",
                FormatSQL.toStringMask(spatialRelation))
        if "<SPATIAL_RELATION>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<SPATIAL_RELATION>",
                FormatSQL.toString(spatialRelation))
        return sql

    @staticmethod
    def _processSpatialRelationNear(sql, aTableName, bTableName,
                                    bTableKeys, distance, unit):
        sql = OracleOnLineConstraintsWriter._processTableNames(
            sql, aTableName, bTableName, bTableKeys)
        if "<COMMENT>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<COMMENT>",
                "-- Validate the topological relationship near "
                "between " + aTableName + " and " + bTableName)
        if "<DISTANCE>" in sql:
            sql = FormatSQL.replace(sql, "<DISTANCE>", distance)
        return sql

    @staticmethod
    def _processUserRestriction(sql, aTableName, bTableName,
                                bTableKeys, spatialRelation,
                                spatialRelationCanOccur):
        sql = OracleOnLineConstraintsWriter._processTableNames(
            sql, aTableName, bTableName, bTableKeys)
        if "<COMMENT>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<COMMENT>",
                "-- Validate the user-defined restriction "
                "between " + aTableName + " and " + bTableName)
        if "<SPATIAL_RELATION_MASK>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<SPATIAL_RELATION_MASK>",
                FormatSQL.toStringMask(spatialRelation))
        if "<SPATIAL_RELATION>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<SPATIAL_RELATION>",
                FormatSQL.toString(spatialRelation))
        if "<OPERATOR>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<OPERATOR>",
                "=" if spatialRelationCanOccur else "!=")
        if "<IS_ISNOT>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<IS_ISNOT>",
                "is not" if spatialRelationCanOccur else "is")
        return sql

    @staticmethod
    def _processUserRestrictionNear(sql, aTableName, bTableName,
                                    bTableKeys, distance, unit,
                                    spatialRelationCanOccur):
        sql = OracleOnLineConstraintsWriter._processTableNames(
            sql, aTableName, bTableName, bTableKeys)
        if "<COMMENT>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<COMMENT>",
                "-- Validate the user-defined restriction near "
                "between " + aTableName + " and " + bTableName)
        if "<DISTANCE>" in sql:
            sql = FormatSQL.replace(sql, "<DISTANCE>", distance)
        if "<UNIT>" in sql:
            sql = FormatSQL.replace(sql, "<UNIT>", unit)
        if "<OPERATOR>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<OPERATOR>",
                "=" if spatialRelationCanOccur else "!=")
        if "<IS_ISNOT>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<IS_ISNOT>",
                "is" if spatialRelationCanOccur else "is not")
        return sql

    @staticmethod
    def _generateSelectsDisjointConstraint(subClassesTableNames,
                                           subClassTableKeys,
                                           superClassTableName,
                                           subClassTableName):
        output = ""
        for i in range(len(subClassesTableNames)):
            if subClassesTableNames[i].lower() != subClassTableName.lower():
                select = (
                    "   SELECT count(*) INTO n"
                    "\n      FROM <SUBCLASSES_TABLE_NAMES>"
                    "\n      WHERE <DISJOINT_CONDITION>;")
                select = FormatSQL.replace(
                    select, "<SUBCLASSES_TABLE_NAMES>",
                    FormatSQL.tableToString(subClassesTableNames[i]))
                select = FormatSQL.replace(
                    select, "<DISJOINT_CONDITION>",
                    FormatSQL.keysToString(subClassTableKeys,
                                           superClassTableName))
                raise_stmt = (
                    "   IF (n >= 1) THEN"
                    "\n      RAISE_APPLICATION_ERROR(-20001, "
                    "'Disjoint constraint of generalization on table "
                    "<SUBCLASS_TABLE_NAME> <SUBCLASS_TABLE_KEYS>"
                    "is violated');"
                    "\n   END IF;")
                raise_stmt = FormatSQL.replace(
                    raise_stmt, "<SUBCLASS_TABLE_NAME>", subClassTableName)
                raise_stmt = FormatSQL.replace(
                    raise_stmt, "<SUBCLASS_TABLE_KEYS>",
                    FormatSQL.columnsToString2(subClassTableKeys, ":NEW.",
                                               superClassTableName))
                output += select + "\n\n" + raise_stmt + "\n\n"
        return output

    @staticmethod
    def _processDisjointConstraint(sql, subClassTableName,
                                   subClassTableKeys,
                                   subClassesTableNames,
                                   superClassTableName):
        if "<COMMENT>" in sql:
            sql = FormatSQL.replace(
                sql, "<COMMENT>",
                "-- Validate the disjoint constraint on subclass " +
                subClassTableName)
        if "<VAL_DISJOINT_GEN_NAME>" in sql:
            sql = FormatSQL.replace(
                sql, "<VAL_DISJOINT_GEN_NAME>",
                FormatSQL.validateLengthName(subClassTableName))
        if "<SUBCLASS_TABLE_NAME>" in sql:
            sql = FormatSQL.replace(
                sql, "<SUBCLASS_TABLE_NAME>", subClassTableName)
        if "<SELECTS>" in sql:
            sql = FormatSQL.replace(
                sql, "<SELECTS>",
                OracleOnLineConstraintsWriter._generateSelectsDisjointConstraint(
                    subClassesTableNames, subClassTableKeys,
                    superClassTableName, subClassTableName))
        return sql

    @staticmethod
    def _processPartialConstraint(sql, superClassTableName,
                                  subClassTableKeys,
                                  subClassesTableNames):
        if "<COMMENT>" in sql:
            sql = FormatSQL.replace(
                sql, "<COMMENT>",
                "-- Validate the partial constraint on superclass " +
                superClassTableName)
        if "<VAL_PARTIAL_GEN_NAME>" in sql:
            sql = FormatSQL.replace(
                sql, "<VAL_PARTIAL_GEN_NAME>",
                FormatSQL.validateLengthName(superClassTableName))
        if "<SUPERCLASS_TABLE_NAME>" in sql:
            sql = FormatSQL.replace(
                sql, "<SUPERCLASS_TABLE_NAME>", superClassTableName)
        if "<SUBCLASSES_TABLE_NAMES>" in sql:
            sql = FormatSQL.replace(
                sql, "<SUBCLASSES_TABLE_NAMES>",
                FormatSQL.tableToString(subClassesTableNames))
        if "<PARTIAL_CONDITION>" in sql:
            sql = FormatSQL.replace(
                sql, "<PARTIAL_CONDITION>",
                FormatSQL.keysToString(subClassTableKeys,
                                       len(subClassesTableNames),
                                       superClassTableName, ""))
        if "<SUPERCLASS_TABLE_KEYS>" in sql:
            sql = FormatSQL.replace(
                sql, "<SUPERCLASS_TABLE_KEYS>",
                FormatSQL.columnsToString2(subClassTableKeys, ":NEW.", ""))
        return sql

    # ---- public methods ----

    def appendTopologicalRelationshipConstraint(self, aTableName, bTableName,
                                                bTableKeys, spatialRelations):
        for line in self._readTemplateLines(
                "validate_topological_relationship_template.sql"):
            sql = self._processSpatialRelation(
                line, aTableName, bTableName, bTableKeys, spatialRelations)
            self.appendSQL(sql)

    def appendTopologicalRelationshipNearConstraint(self, aTableName,
                                                    bTableName, bTableKeys,
                                                    distance, unit):
        for line in self._readTemplateLines(
                "validate_topological_relationship_near_template.sql"):
            sql = self._processSpatialRelationNear(
                line, aTableName, bTableName, bTableKeys, distance, unit)
            self.appendSQL(sql)

    def appendUserRestrictionConstraint(self, aTableName, bTableName,
                                        bTableKeys, spatialRelations,
                                        spatialRelationCanOccur):
        for line in self._readTemplateLines(
                "validate_user_restriction_template.sql"):
            sql = self._processUserRestriction(
                line, aTableName, bTableName, bTableKeys,
                spatialRelations, spatialRelationCanOccur)
            self.appendSQL(sql)

    def appendUserRestrictionNearConstraint(self, aTableName, bTableName,
                                            bTableKeys, distance, unit,
                                            spatialRelationCanOccur):
        for line in self._readTemplateLines(
                "validate_user_restriction_near_template.sql"):
            sql = self._processUserRestrictionNear(
                line, aTableName, bTableName, bTableKeys,
                distance, unit, spatialRelationCanOccur)
            self.appendSQL(sql)

    def appendDisjointConstraint(self, subClassTableName,
                                 subClassTableKeys,
                                 subClassesTableNames):
        for line in self._readTemplateLines(
                "validate_disjoint_generalization_template.sql"):
            sql = self._processDisjointConstraint(
                line, subClassTableName, subClassTableKeys,
                subClassesTableNames, "")
            self.appendSQL(sql)

    def appendDisjointConstraintWithPartial(self, subClassTableName,
                                            subClassTableKeys,
                                            subClassesTableNames,
                                            superClassTableName):
        for line in self._readTemplateLines(
                "validate_disjoint_generalization_template.sql"):
            sql = self._processDisjointConstraint(
                line, subClassTableName, subClassTableKeys,
                subClassesTableNames, superClassTableName)
            self.appendSQL(sql)

    def appendPartialConstraint(self, superClassTableName,
                                subClassTableKeys,
                                subClassesTableNames):
        for line in self._readTemplateLines(
                "validate_partial_generalization_template.sql"):
            sql = self._processPartialConstraint(
                line, superClassTableName, subClassTableKeys,
                subClassesTableNames)
            self.appendSQL(sql)


# ---------------------------------------------------------------------------
# OracleOffLineConstraintsWriter
# ---------------------------------------------------------------------------

class OracleOffLineConstraintsWriter(SQLWriter):

    def __init__(self, output):
        super().__init__(output)
        self._create_aux_get_point_function = True
        self._create_aux_join_geometry_function = True

    @staticmethod
    def _readTemplateLines(filename):
        filepath = os.path.join(_TEMPLATE_DIR, filename)
        with open(filepath, 'r') as f:
            return [line.rstrip('\r\n') for line in f]

    # ---- private processing helpers ----

    @staticmethod
    def _processSpatialAggregationConstraint(sql, wholeTableName,
                                             wholeTableKeys, partTableName,
                                             partTableKeys):
        if "<COMMENT>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<COMMENT>",
                "-- Validate the spatial aggregation between the whole " +
                wholeTableName + " and the part " + partTableName)
        if "<VAL_SPA_AGR_NAME>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<VAL_SPA_AGR_NAME>",
                FormatSQL.validateLengthName(wholeTableName) + "_" +
                FormatSQL.validateLengthName(partTableName))
        if "<WHOLE_TABLE_NAME>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<WHOLE_TABLE_NAME>", wholeTableName)
        if "<PART_TABLE_NAME>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<PART_TABLE_NAME>", partTableName)
        if "<WHOLE_TABLE_KEYS>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<WHOLE_TABLE_KEYS>",
                FormatSQL.columnsToString(wholeTableKeys))
        if "<PART_TABLE_KEYS>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<PART_TABLE_KEYS>",
                FormatSQL.columnsToString(partTableKeys))
        return sql

    @staticmethod
    def _processPlanarSubdivisionConstraint(sql, planarSubTableName,
                                            planarSubTableKeys):
        if "<COMMENT>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<COMMENT>",
                "-- Validate the planar subdivision on " +
                planarSubTableName)
        if "<VAL_PLA_SUB_NAME>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<VAL_PLA_SUB_NAME>",
                FormatSQL.validateLengthName(planarSubTableName))
        if "<PLANAR_SUB_TABLE_NAME>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<PLANAR_SUB_TABLE_NAME>", planarSubTableName)
        if "<PLANAR_SUB_TABLE_KEYS>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<PLANAR_SUB_TABLE_KEYS>",
                FormatSQL.columnsToString(planarSubTableKeys))
        return sql

    @staticmethod
    def _processIsolineConstraint(sql, isolineTableName, isolineTableKeys):
        if "<COMMENT>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<COMMENT>",
                "-- Validate the isoline on " + isolineTableName)
        if "<VAL_ISOLINE_NAME>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<VAL_ISOLINE_NAME>",
                FormatSQL.validateLengthName(isolineTableName))
        if "<ISOLINE_TABLE_NAME>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<ISOLINE_TABLE_NAME>", isolineTableName)
        if "<ISOLINE_TABLE_KEYS>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<ISOLINE_TABLE_KEYS>",
                FormatSQL.columnsToString(isolineTableKeys))
        return sql

    @staticmethod
    def _processTINConstraint(sql, tinTableName, tinTableKeys):
        if "<COMMENT>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<COMMENT>",
                "-- Validate the TIN on " + tinTableName)
        if "<VAL_TIN_NAME>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<VAL_TIN_NAME>",
                FormatSQL.validateLengthName(tinTableName))
        if "<TIN_TABLE_NAME>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<TIN_TABLE_NAME>", tinTableName)
        if "<TIN_TABLE_KEYS>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<TIN_TABLE_KEYS>",
                FormatSQL.columnsToString(tinTableKeys))
        return sql

    @staticmethod
    def _processNetworkConstraint(sql, arcTableName, arcTableKeys,
                                  nodeTableName, nodeTableKeys):
        if "<COMMENT>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<COMMENT>",
                "-- Validate the network between the " +
                arcTableName + " and " + nodeTableName)
        if "<VAL_NETWOK_NAME>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<VAL_NETWOK_NAME>",
                FormatSQL.validateLengthName(arcTableName) + "_" +
                FormatSQL.validateLengthName(nodeTableName))
        if "<ARC_TABLE_NAME>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<ARC_TABLE_NAME>", arcTableName)
        if "<NODE_TABLE_NAME>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<NODE_TABLE_NAME>", nodeTableName)
        if "<ARC_TABLE_KEYS>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<ARC_TABLE_KEYS>",
                FormatSQL.columnsToString(arcTableKeys))
        if "<NODE_TABLE_KEYS>" in sql:
            sql = FormatSQL.replaceAll(
                sql, "<NODE_TABLE_KEYS>",
                FormatSQL.columnsToString(nodeTableKeys))
        return sql

    # ---- public methods ----

    def appendSpatialAggregationConstraint(self, wholeTableName,
                                           wholeTableKeys,
                                           partTableName, partTableKeys):
        for line in self._readTemplateLines(
                "validate_spatial_aggregation_template.sql"):
            sql = self._processSpatialAggregationConstraint(
                line, wholeTableName, wholeTableKeys,
                partTableName, partTableKeys)
            self.appendSQL(sql)

    def appendPlanarSubdivisionConstraint(self, planarSubTableName,
                                          planarSubTableKeys):
        for line in self._readTemplateLines(
                "validate_planar_subdivision_template.sql"):
            sql = self._processPlanarSubdivisionConstraint(
                line, planarSubTableName, planarSubTableKeys)
            self.appendSQL(sql)

    def appendIsolineConstraint(self, isolineTableName, isolineTableKeys):
        for line in self._readTemplateLines("validate_isoline_template.sql"):
            sql = self._processIsolineConstraint(
                line, isolineTableName, isolineTableKeys)
            self.appendSQL(sql)

    def appendTINConstraint(self, tinTableName, tinTableKeys):
        for line in self._readTemplateLines("validate_tin_template.sql"):
            sql = self._processTINConstraint(line, tinTableName, tinTableKeys)
            self.appendSQL(sql)

    def appendNetworkConstraint(self, arcTableName, arcTableKeys,
                                nodeTableName, nodeTableKeys):
        for line in self._readTemplateLines(
                "validate_arc_node_network_template.sql"):
            sql = self._processNetworkConstraint(
                line, arcTableName, arcTableKeys,
                nodeTableName, nodeTableKeys)
            self.appendSQL(sql)

    def appendGetPointFunction(self):
        if self._create_aux_get_point_function:
            for line in self._readTemplateLines("aux_get_point.sql"):
                self.appendSQL(line)
            self._create_aux_get_point_function = False

    def appendJoinGeometryFunction(self):
        if self._create_aux_join_geometry_function:
            for line in self._readTemplateLines("aux_join_geometry.sql"):
                self.appendSQL(line)
            self._create_aux_join_geometry_function = False


# ---------------------------------------------------------------------------
# OracleSQLGenerator
# ---------------------------------------------------------------------------

class OracleSQLGenerator:

    def __init__(self, ddl_output, offline_output, online_output):
        self.ddl = OracleDDLWriter(ddl_output)
        self.offLineConstraints = OracleOffLineConstraintsWriter(offline_output)
        self.onLineConstraints = OracleOnLineConstraintsWriter(online_output)

    # ---- internal helpers ----

    def _createForeignKeyColumns(self, rel, omtgClassSec, omtgClassMain):
        self.ddl.appendAlterTableAddColumn(
            rel.getName(), omtgClassMain.getName(),
            omtgClassSec.getName(), omtgClassSec.getKeysName(),
            omtgClassSec.getKeysType(), omtgClassSec.getKeysLength(),
            omtgClassSec.getKeysScale())

    def _createForeignKeyConstraints(self, rel, omtgClassSec, omtgClassMain):
        self.ddl.appendAlterTableAddForeignKeyConstraints(
            rel.getName(), omtgClassMain.getName(),
            omtgClassSec.getName(), omtgClassSec.getKeysName())

    def _createForeignKeyConstraintsNN(self, rel, omtgClassM, omtgClassN):
        self.ddl.appendAlterTableAddForeignKeyConstraintsMN(
            rel.getName(),
            omtgClassM.getName() + "_" + omtgClassN.getName(),
            omtgClassM.getName(), omtgClassM.getKeysName(),
            omtgClassN.getName(), omtgClassN.getKeysName())

    def _createInsertIntoUserSdoGeomMetadata(self, omtgClass):
        self.ddl.appendInsertIntoUserSdoGeomMetadata(
            omtgClass.getName(), None)

    def _createSpatialIndex(self, omtgClass):
        self.ddl.appendCreateSpatialIndex(
            omtgClass.getName(),
            OMTG2OracleSQLMapper.map_class_type(omtgClass.getType()))

    def _createSpatialClassConstraint(self, omtgClass):
        if omtgClass.isIsoline():
            self.ddl.createSpatialErrorTable()
            self.offLineConstraints.appendIsolineConstraint(
                omtgClass.getName(), omtgClass.getKeysName())
        elif omtgClass.isPlanarSubdivision():
            self.ddl.createSpatialErrorTable()
            self.offLineConstraints.appendPlanarSubdivisionConstraint(
                omtgClass.getName(), omtgClass.getKeysName())
        elif omtgClass.isTIN():
            self.ddl.createSpatialErrorTable()
            self.offLineConstraints.appendTINConstraint(
                omtgClass.getName(), omtgClass.getKeysName())

    def _createTopologicalRelationshipConstraint(self, rel, omtgClassA,
                                                 omtgClassB):
        if (len(rel.getSpatialRelation()) == 1 and
                rel.getSpatialRelation()[0].lower() == "near"):
            self.onLineConstraints.appendTopologicalRelationshipNearConstraint(
                omtgClassA.getName(), omtgClassB.getName(),
                omtgClassB.getKeysName(),
                rel.getDistance(), rel.getUnit())
        else:
            self.onLineConstraints.appendTopologicalRelationshipConstraint(
                omtgClassA.getName(), omtgClassB.getName(),
                omtgClassB.getKeysName(), rel.getSpatialRelation())

    def _createUserRestrictionConstraint(self, rel, omtgClassA, omtgClassB):
        if (len(rel.getSpatialRelation()) == 1 and
                rel.getSpatialRelation()[0].lower() == "near"):
            self.onLineConstraints.appendUserRestrictionNearConstraint(
                omtgClassA.getName(), omtgClassB.getName(),
                omtgClassB.getKeysName(),
                rel.getDistance(), rel.getUnit(),
                rel.isSpatialRelationCanOccur())
        else:
            self.onLineConstraints.appendUserRestrictionConstraint(
                omtgClassA.getName(), omtgClassB.getName(),
                omtgClassB.getKeysName(), rel.getSpatialRelation(),
                rel.isSpatialRelationCanOccur())

    def _createSpatialAggregationConstraint(self, omtgRel,
                                            omtgClassWhole, omtgClassPart):
        self.ddl.createSpatialErrorTable()
        self.ddl.createSaAuxTable()
        self.ddl.appendInsertIntoUserSdoGeomMetadata("Sa_aux", None, "p_geom")
        self.ddl.appendCreateSpatialIndex(
            "Sa_aux",
            OMTG2OracleSQLMapper.map_class_type("polygon"),
            "p_geom")
        self.offLineConstraints.appendJoinGeometryFunction()
        self.offLineConstraints.appendSpatialAggregationConstraint(
            omtgClassWhole.getName(), omtgClassWhole.getKeysName(),
            omtgClassPart.getName(), omtgClassPart.getKeysName())

    def _createNetworkConstraint(self, omtgRel, omtgArc, omtgNode):
        self.ddl.createSpatialErrorTable()
        self.offLineConstraints.appendGetPointFunction()
        self.offLineConstraints.appendNetworkConstraint(
            omtgArc.getName(), omtgArc.getKeysName(),
            omtgNode.getName(), omtgNode.getKeysName())

    # ---- public API: table creation ----

    def mapClass(self, omtgClass):
        self.createTable(omtgClass)

    def createTable(self, omtgClass):
        self.ddl.appendCreateTable(
            omtgClass.getName(),
            omtgClass.getAttributesName(), omtgClass.getAttributesType(),
            omtgClass.getAttributeLength(), omtgClass.getAttributeScale(),
            omtgClass.getKeysName(), omtgClass.getAttributeNotNulls(),
            omtgClass.getAttributeDefault(), omtgClass.getType(),
            omtgClass.getAttributeDomain(), omtgClass.getAttributeSize(),
            omtgClass.hasAttributeWithDomain())
        self.ddl.createMultivaluedTables(
            omtgClass.getName(),
            omtgClass.getAttributesName(), omtgClass.getAttributesType(),
            omtgClass.getAttributeLength(), omtgClass.getAttributeScale(),
            omtgClass.getKeysName(), omtgClass.getKeysType(),
            omtgClass.getKeysLength(), omtgClass.getKeysScale(),
            omtgClass.getAttributeSize())
        if omtgClass.isSpatial() and not omtgClass.isTesselation():
            self._createSpatialClassConstraint(omtgClass)
            self._createInsertIntoUserSdoGeomMetadata(omtgClass)
            self._createSpatialIndex(omtgClass)

    def createTableFromRelationship(self, omtgClassM, omtgClassN):
        self.ddl.appendCreateTableMN(
            omtgClassM.getName() + "_" + omtgClassN.getName(),
            omtgClassM.getName(), omtgClassN.getName(),
            omtgClassM.getKeysName(), omtgClassM.getKeysType(),
            omtgClassM.getAttributeLength(), omtgClassM.getAttributeScale(),
            omtgClassN.getKeysName(), omtgClassN.getKeysType(),
            omtgClassN.getAttributeLength(), omtgClassN.getAttributeScale())

    # ---- public API: conventional relationships ----

    def mapRelationship(self, rel, omtgClass1a, omtgClass1b,
                        omtgClass1aList=None, omtgClass1bList=None):
        if omtgClass1aList is not None and omtgClass1bList is not None:
            for classA in omtgClass1aList:
                for classB in omtgClass1bList:
                    self._createForeignKeyColumns(rel, classA, classB)
                    self._createForeignKeyConstraints(rel, classA, classB)
        elif omtgClass1aList is not None:
            for cls in omtgClass1aList:
                self._createForeignKeyColumns(rel, cls, omtgClass1b)
                self._createForeignKeyConstraints(rel, cls, omtgClass1b)
        elif omtgClass1bList is not None:
            for cls in omtgClass1bList:
                self._createForeignKeyColumns(rel, omtgClass1a, cls)
                self._createForeignKeyConstraints(rel, omtgClass1a, cls)
        if omtgClass1aList is None and omtgClass1bList is None:
            self._createForeignKeyColumns(rel, omtgClass1a, omtgClass1b)
            self._createForeignKeyConstraints(rel, omtgClass1a, omtgClass1b)

    def mapConventionalRelationship11(self, rel, classA, classB,
                                      classAList=None, classBList=None):
        self.mapRelationship(rel, classA, classB, classAList, classBList)

    def mapConventionalRelationship1N(self, rel, class1, classN,
                                      class1List=None, classNList=None):
        self.mapRelationship(rel, class1, classN, class1List, classNList)

    def mapConventionalRelationshipN1(self, rel, classN, class1,
                                      classNList=None, class1List=None):
        self.mapRelationship(rel, class1, classN, class1List, classNList)

    def mapConventionalRelationshipMN(self, rel, classM, classN,
                                      classMList=None, classNList=None):
        if classMList is not None and classNList is not None:
            for cA in classMList:
                for cB in classNList:
                    self.createTableFromRelationship(cA, cB)
                    self._createForeignKeyConstraintsNN(rel, cA, cB)
        elif classMList is not None:
            for cls in classMList:
                self.createTableFromRelationship(cls, classN)
                self._createForeignKeyConstraintsNN(rel, cls, classN)
        elif classNList is not None:
            for cls in classNList:
                self.createTableFromRelationship(classM, cls)
                self._createForeignKeyConstraintsNN(rel, classM, cls)
        if classMList is None and classNList is None:
            self.createTableFromRelationship(classM, classN)
            self._createForeignKeyConstraintsNN(rel, classM, classN)

    # ---- public API: spatial relationships ----

    def mapTopologicalRelationship(self, rel, classA, classB,
                                   classAList=None, classBList=None):
        if classAList is not None and classBList is not None:
            for cA in classAList:
                for cB in classBList:
                    self._createTopologicalRelationshipConstraint(rel, cA, cB)
        elif classAList is not None:
            for c in classAList:
                self._createTopologicalRelationshipConstraint(rel, c, classB)
        elif classBList is not None:
            for c in classBList:
                self._createTopologicalRelationshipConstraint(rel, classA, c)
        if classAList is None and classBList is None:
            self._createTopologicalRelationshipConstraint(rel, classA, classB)

    def mapUserRestriction(self, rel, classA, classB,
                           classAList=None, classBList=None):
        if classAList is not None and classBList is not None:
            for cA in classAList:
                for cB in classBList:
                    self._createUserRestrictionConstraint(rel, cA, cB)
        elif classAList is not None:
            for c in classAList:
                self._createUserRestrictionConstraint(rel, c, classB)
        elif classBList is not None:
            for c in classBList:
                self._createUserRestrictionConstraint(rel, classA, c)
        if classAList is None and classBList is None:
            self._createUserRestrictionConstraint(rel, classA, classB)

    # ---- public API: aggregation / network ----

    def mapConventionalAggregation(self, rel, class1, classN,
                                   class1List=None, classNList=None):
        self.mapRelationship(rel, class1, classN, class1List, classNList)

    def mapSpatialAggregation(self, rel, classWhole, classPart,
                              classWholeList=None, classPartList=None):
        if classWholeList is not None and classPartList is not None:
            for cW in classWholeList:
                for cP in classPartList:
                    self._createSpatialAggregationConstraint(rel, cW, cP)
        elif classWholeList is not None:
            for c in classWholeList:
                self._createSpatialAggregationConstraint(rel, c, classPart)
        elif classPartList is not None:
            for c in classPartList:
                self._createSpatialAggregationConstraint(rel, classWhole, c)
        if classWholeList is None and classPartList is None:
            self._createSpatialAggregationConstraint(
                rel, classWhole, classPart)

    def mapNetwork(self, omtgRel, omtgArc, omtgNode,
                   omtgArcList=None, omtgNodeList=None):
        self._createNetworkConstraint(omtgRel, omtgArc, omtgNode)

    # ---- public API: generalization ----

    def mapGeneralizationTotal(self, omtgRel, superClass, subClasses):
        for subClass in subClasses:
            newAttributes = superClass.getAttributesWithPrefix(
                superClass.getName())
            newAttributes.extend(subClass.getAttributes())
            subClass.setAttributes(newAttributes)
            self.mapClass(subClass)

    def mapGeneralizationPartial(self, omtgRel, superClass, subClasses):
        self.mapClass(superClass)
        for subClass in subClasses:
            self.mapClass(subClass)
            self._createForeignKeyColumns(omtgRel, superClass, subClass)
            self._createForeignKeyConstraints(omtgRel, superClass, subClass)

    def _createDisjointConstraint(self, omtgRel, superClass, subClasses):
        for subClass in subClasses:
            self.onLineConstraints.appendDisjointConstraint(
                subClass.getName(),
                subClass.getKeysName(),
                omtgRel.getSubclasses())

    def _createDisjointConstraintWithPartial(self, omtgRel, superClass,
                                             subClasses):
        for subClass in subClasses:
            self.onLineConstraints.appendDisjointConstraintWithPartial(
                subClass.getName(),
                superClass.getKeysName(),
                omtgRel.getSubclasses(),
                superClass.getName())

    def mapConventionalGeneralizationTotalDisjoint(self, omtgRel, superClass,
                                                   subClasses):
        self.mapGeneralizationTotal(omtgRel, superClass, subClasses)
        self._createDisjointConstraint(omtgRel, superClass, subClasses)

    def mapConventionalGeneralizationTotalOverlap(self, omtgRel, superClass,
                                                  subClasses):
        self.mapGeneralizationTotal(omtgRel, superClass, subClasses)

    def mapConventionalGeneralizationPartialDisjoint(self, omtgRel,
                                                     superClass, subClasses):
        self.mapGeneralizationPartial(omtgRel, superClass, subClasses)
        self._createDisjointConstraintWithPartial(
            omtgRel, superClass, subClasses)

    def mapConventionalGeneralizationPartialOverlap(self, omtgRel, superClass,
                                                    subClasses):
        self.mapGeneralizationPartial(omtgRel, superClass, subClasses)

    def mapConceptualGeneralizationDisjoint(self, omtgRel, superClass,
                                            subClasses):
        self.mapGeneralizationTotal(omtgRel, superClass, subClasses)
        self._createDisjointConstraint(omtgRel, superClass, subClasses)

    def mapConceptualGeneralizationOverlap(self, omtgRel, superClass,
                                           subClasses):
        self.mapGeneralizationTotal(omtgRel, superClass, subClasses)

    # ---- lifecycle ----

    def close(self):
        self.ddl.close()
        self.offLineConstraints.close()
        self.onLineConstraints.close()


# ---------------------------------------------------------------------------
# OMTG2SQL  (the orchestrator)
# ---------------------------------------------------------------------------

class OMTG2SQL:

    def __init__(self, omtgSchema, ddl_output, offline_output, online_output):
        self.omtSchema = omtgSchema
        self.sqlGenerator = OracleSQLGenerator(
            ddl_output, offline_output, online_output)

    def mapOMTGSchemaToSQL(self):
        for omtgClass in self.omtSchema.getClassesNotInGeneralization():
            self.sqlGenerator.mapClass(omtgClass)

        for omtgRel in self.omtSchema.getRelationships():
            if omtgRel.typeEquals("conventional-generalization"):
                superClass = self.omtSchema.getClass(omtgRel.getClass1())
                subClasses = self.omtSchema.getSubClasses(omtgRel)
                if omtgRel.isTotal():
                    if omtgRel.isDisjoint():
                        self.sqlGenerator \
                            .mapConventionalGeneralizationTotalDisjoint(
                                omtgRel, superClass, subClasses)
                    else:
                        self.sqlGenerator \
                            .mapConventionalGeneralizationTotalOverlap(
                                omtgRel, superClass, subClasses)
                else:
                    if omtgRel.isDisjoint():
                        self.sqlGenerator \
                            .mapConventionalGeneralizationPartialDisjoint(
                                omtgRel, superClass, subClasses)
                    else:
                        self.sqlGenerator \
                            .mapConventionalGeneralizationPartialOverlap(
                                omtgRel, superClass, subClasses)

            elif omtgRel.typeEquals("conceptual-generalization"):
                superClass = self.omtSchema.getClass(omtgRel.getClass1())
                subClasses = self.omtSchema.getSubClasses(omtgRel)
                if omtgRel.isDisjoint():
                    self.sqlGenerator.mapConceptualGeneralizationDisjoint(
                        omtgRel, superClass, subClasses)
                else:
                    self.sqlGenerator.mapConceptualGeneralizationOverlap(
                        omtgRel, superClass, subClasses)

        omtgSuperClasses = \
            self.omtSchema.getSuperClassesOfTotalGeneralization()

        for omtgRel in self.omtSchema.getRelationshipsWithoutGeneralization():
            omtgClassA = self.omtSchema.getClass(omtgRel.getClass1())
            omtgClassB = self.omtSchema.getClass(omtgRel.getClass2())
            is_tesselation = (omtgClassA.isTesselation() or
                              omtgClassB.isTesselation())

            omtgClassAList = None
            if omtgClassA in omtgSuperClasses:
                omtgClassAList = self.omtSchema.getSubClasses(omtgClassA)
            omtgClassBList = None
            if omtgClassB in omtgSuperClasses:
                omtgClassBList = self.omtSchema.getSubClasses(omtgClassB)

            if omtgRel.typeEquals("conventional-relationship"):
                if omtgRel.cardinalityIsEqual(OMTGCardinality.ONE_TO_ONE):
                    self.sqlGenerator.mapConventionalRelationship11(
                        omtgRel, omtgClassA, omtgClassB,
                        omtgClassAList, omtgClassBList)
                elif omtgRel.cardinalityIsEqual(OMTGCardinality.ONE_TO_MANY):
                    self.sqlGenerator.mapConventionalRelationship1N(
                        omtgRel, omtgClassA, omtgClassB,
                        omtgClassAList, omtgClassBList)
                elif omtgRel.cardinalityIsEqual(OMTGCardinality.MANY_TO_ONE):
                    self.sqlGenerator.mapConventionalRelationshipN1(
                        omtgRel, omtgClassA, omtgClassB,
                        omtgClassAList, omtgClassBList)
                else:
                    self.sqlGenerator.mapConventionalRelationshipMN(
                        omtgRel, omtgClassA, omtgClassB,
                        omtgClassAList, omtgClassBList)

            elif (omtgRel.typeEquals("topological-relationship") and
                  not is_tesselation):
                self.sqlGenerator.mapTopologicalRelationship(
                    omtgRel, omtgClassA, omtgClassB,
                    omtgClassAList, omtgClassBList)

            elif omtgRel.typeEquals("conventional-aggregation"):
                self.sqlGenerator.mapConventionalAggregation(
                    omtgRel, omtgClassA, omtgClassB,
                    omtgClassAList, omtgClassBList)

            elif (omtgRel.typeEquals("spatial-aggregation") and
                  not is_tesselation):
                self.sqlGenerator.mapSpatialAggregation(
                    omtgRel, omtgClassA, omtgClassB,
                    omtgClassAList, omtgClassBList)

            elif omtgRel.typeEquals("network"):
                if omtgClassB.getType().lower() == "node":
                    self.sqlGenerator.mapNetwork(
                        omtgRel, omtgClassA, omtgClassB,
                        omtgClassAList, omtgClassBList)
                else:
                    self.sqlGenerator.mapNetwork(
                        omtgRel, omtgClassB, omtgClassA,
                        omtgClassBList, omtgClassAList)

            elif (omtgRel.typeEquals("user-restriction") and
                  not is_tesselation):
                self.sqlGenerator.mapUserRestriction(
                    omtgRel, omtgClassA, omtgClassB,
                    omtgClassAList, omtgClassBList)

        self.sqlGenerator.close()
