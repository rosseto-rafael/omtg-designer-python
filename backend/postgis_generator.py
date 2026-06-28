"""
PostGIS SQL generator for OMTG schemas.

Translates OMTG conceptual schemas into PostgreSQL/PostGIS DDL statements,
spatial constraints (triggers and functions), and integrity checks.
"""

import os

from omtg_model import (
    OMTGClass,
    OMTGConceptualGeneralization,
    OMTGConventionalGeneralization,
    OMTGConventionalRelationship,
    OMTGGeneralization,
    OMTGRelationship,
    OMTGSchema,
    OMTGTopologicalRelationship,
    OMTGUserRestriction,
    OMTGCardinality,
)
from format_sql import (
    validate_length_name,
    to_string,
    to_string_with_prefix,
    to_string_with_token_separator,
    columns_to_string,
    columns_to_string2,
    columns_to_format_string,
    columns_to_args_list,
    keys_to_string_postgis,
    columns_to_string_with_fallback,
    replace_all,
    replace,
    table_to_string_single,
)
from sql_writer import SQLWriter


TEMPLATE_DIR = os.path.join(os.path.dirname(__file__), 'templates', 'postgis')


# ---------------------------------------------------------------------------
# Mapper
# ---------------------------------------------------------------------------

class OMTG2PostgisMapper:

    _ATTRIBUTE_TYPE_MAP = {
        'real': 'DOUBLE PRECISION',
        'time': 'TIMESTAMP',
        'text': 'TEXT',
        'integer': 'INTEGER',
        'boolean': 'BOOLEAN',
        'date': 'DATE',
    }

    _CLASS_TYPE_MAP = {
        'point': 'GEOMETRY(POINT, 4326)',
        'line': 'GEOMETRY(LINESTRING, 4326)',
        'polygon': 'GEOMETRY(POLYGON, 4326)',
        'un-line': 'GEOMETRY(LINESTRING, 4326)',
        'bi-line': 'GEOMETRY(LINESTRING, 4326)',
        'node': 'GEOMETRY(POINT, 4326)',
        'tin': 'GEOMETRY(POLYGON, 4326)',
        'isolines': 'GEOMETRY(LINESTRING, 4326)',
        'planar-subdivision': 'GEOMETRY(POLYGON, 4326)',
        'sample': 'GEOMETRY(POINT, 4326)',
        'tesselation': 'RASTER',
        'conventional': '',
    }

    _CLASS_TYPE_SIMPLE_MAP = {
        'point': 'POINT',
        'line': 'LINESTRING',
        'polygon': 'POLYGON',
        'un-line': 'LINESTRING',
        'bi-line': 'LINESTRING',
        'node': 'POINT',
        'tin': 'POLYGON',
        'isolines': 'LINESTRING',
        'planar-subdivision': 'POLYGON',
        'sample': 'POINT',
    }

    _SPATIAL_RELATION_MAP = {
        'contains': 'ST_Contains',
        'containsproperly': 'ST_ContainsProperly',
        'covers': 'ST_Covers',
        'coveredby': 'ST_CoveredBy',
        'crosses': 'ST_Crosses',
        'disjoint': 'ST_Disjoint',
        'intersects': 'ST_Intersects',
        'overlaps': 'ST_Overlaps',
        'touches': 'ST_Touches',
        'within': 'ST_Within',
        'equals': 'ST_Equals',
    }

    @staticmethod
    def map_attribute_type(attr_type, length, scale):
        low = attr_type.lower()
        if low == 'varchar':
            return f"VARCHAR({length or '50'})"
        mapped = OMTG2PostgisMapper._ATTRIBUTE_TYPE_MAP.get(low)
        if mapped:
            return mapped
        return attr_type.upper()

    @staticmethod
    def map_class_type(class_type):
        return OMTG2PostgisMapper._CLASS_TYPE_MAP.get(
            class_type.lower(), 'GEOMETRY'
        )

    @staticmethod
    def map_class_type_simple(class_type):
        return OMTG2PostgisMapper._CLASS_TYPE_SIMPLE_MAP.get(
            class_type.lower(), 'GEOMETRY'
        )

    @staticmethod
    def map_spatial_relation(spatial_relation):
        return OMTG2PostgisMapper._SPATIAL_RELATION_MAP.get(
            spatial_relation.lower(), 'ST_Intersects'
        )


# ---------------------------------------------------------------------------
# DDL Writer
# ---------------------------------------------------------------------------

class PostgisDDLWriter(SQLWriter):

    def __init__(self, target):
        super().__init__(target)
        self._create_spatial_error_table = True

    # -- public API ----------------------------------------------------------

    def append_create_table(self, table_name, columns_name, columns_type,
                            length, scale, keys_name, not_null_columns,
                            default_columns, spatial_type, domain_columns,
                            size_columns, has_domain):
        self.append_comment(f"Create table {table_name}")
        self.append_sql(f"CREATE TABLE {table_name} (")
        self._append_columns(columns_name, columns_type, length, scale,
                             not_null_columns, default_columns, spatial_type,
                             size_columns, len(keys_name), has_domain)
        self._append_check_constraints(domain_columns, columns_name,
                                       len(keys_name))
        if keys_name:
            self.append_sql(
                f"CONSTRAINT pk_{table_name} PRIMARY KEY "
                f"({to_string(keys_name)})", 2)
        self.append_sql(");")
        self.append_new_line()

    def append_create_table_mn(self, table_name, table_a, table_b,
                               columns_name_m, columns_type_m, length_m,
                               scale_m, columns_name_n, columns_type_n,
                               length_n, scale_n):
        self.append_comment(f"Create table {table_name}")
        self.append_sql(f"CREATE TABLE {table_name} (")
        self._append_columns_with_comma(columns_name_m, columns_type_m,
                                        length_m, scale_m, table_a)
        self._append_columns_with_comma(columns_name_n, columns_type_n,
                                        length_n, scale_n, table_b)
        self.append_sql(
            f"CONSTRAINT pk_{table_name} PRIMARY KEY "
            f"({to_string_with_prefix(columns_name_m, table_a)},"
            f"{to_string_with_prefix(columns_name_n, table_b)})", 2)
        self.append_sql(");")
        self.append_new_line()

    def append_alter_table_add_column(self, relationship_name,
                                      main_table_name, sec_table_name,
                                      keys_name, keys_type, length, scale):
        self.append_comment(
            f"Add new column (foreign key) on table {main_table_name} "
            f"due {relationship_name}")
        self.append_sql(f"ALTER TABLE {main_table_name}")

        for i in range(len(keys_name)):
            has_comma = i < len(keys_name) - 1
            self._append_column_with_add(
                "ADD COLUMN",
                keys_name[i],
                OMTG2PostgisMapper.map_attribute_type(
                    keys_type[i], length[i], scale[i]),
                None, False, sec_table_name, has_comma)

        self.append_new_line()

    def append_alter_table_add_foreign_key_constraints(
            self, relationship_name, main_table_name, sec_table_name,
            keys_name):
        self.append_comment(
            f"Add foreign key constraint on table {main_table_name} "
            f"due {relationship_name}")
        self.append_sql(f"ALTER TABLE {main_table_name} ADD")
        self.append_sql(
            f"CONSTRAINT fk_{validate_length_name(main_table_name)}_ref_"
            f"{validate_length_name(sec_table_name)}", 2)
        self.append_sql(
            f"FOREIGN KEY ({to_string_with_prefix(keys_name, sec_table_name)})", 2)
        self.append_sql(
            f"REFERENCES {sec_table_name}({to_string(keys_name)});", 2)
        self.append_new_line()

    def append_alter_table_add_foreign_key_constraints_mn(
            self, relationship_name, main_table_name, table_name_m,
            keys_name_table_m, table_name_n, keys_name_table_n):
        self.append_alter_table_add_foreign_key_constraints(
            relationship_name, main_table_name, table_name_m,
            keys_name_table_m)
        self.append_alter_table_add_foreign_key_constraints(
            relationship_name, main_table_name, table_name_n,
            keys_name_table_n)

    def append_create_spatial_index(self, table_name):
        self.append_comment(
            f"Create the spatial index on geom column of {table_name}")
        self.append_sql(f"CREATE INDEX sidx_{table_name.lower()}")
        self.append_sql(f"ON {table_name}", 2)
        self.append_sql("USING GIST (geom);", 2)
        self.append_new_line()

    def create_multivalued_tables(self, table_name, columns_name,
                                  columns_type, columns_length,
                                  columns_scale, keys_name, keys_type,
                                  keys_length, keys_scale, size_attribute):
        for i in range(len(size_attribute)):
            if size_attribute[i] is not None and size_attribute[i] != '1':
                self._create_multivalued_table(
                    f"{columns_name[i]}_{table_name}", table_name,
                    keys_name, keys_type, keys_length, keys_scale,
                    columns_name[i], columns_type[i],
                    columns_length[i], columns_scale[i])

    def create_spatial_error_table(self):
        if self._create_spatial_error_table:
            self.append_comment(
                "Create the spatial_error table to store spatial "
                "integrity constraint error messages")
            self.append_sql("CREATE TABLE IF NOT EXISTS spatial_error (")
            self._append_column("id", "SERIAL PRIMARY KEY", has_comma=True)
            self._append_column("error_type", "VARCHAR(100)", has_comma=True)
            self._append_column("error_message", "VARCHAR(500)",
                                has_comma=True)
            self._append_column("created_at",
                                "TIMESTAMP DEFAULT CURRENT_TIMESTAMP",
                                has_comma=False)
            self.append_sql(");")
            self.append_new_line()

        self._create_spatial_error_table = False

    # -- private helpers -----------------------------------------------------

    def _create_multivalued_table(self, table_name, base_table_name,
                                  keys_name, keys_type, keys_length,
                                  keys_scale, mv_col_name, mv_col_type,
                                  mv_col_length, mv_col_scale):
        self.append_comment(f"Create multivalued table {table_name}")
        self.append_sql(f"CREATE TABLE {table_name} (")
        self._append_columns_with_comma(keys_name, keys_type, keys_length,
                                        keys_scale, base_table_name)
        self._append_column(
            mv_col_name,
            OMTG2PostgisMapper.map_attribute_type(
                mv_col_type, mv_col_length, mv_col_scale),
            has_comma=True)
        self.append_sql(
            f"CONSTRAINT pk_{table_name} PRIMARY KEY "
            f"({to_string_with_prefix(keys_name, base_table_name)},"
            f"{mv_col_name}),", 2)
        self.append_sql(
            f"CONSTRAINT fk_{table_name}_ref_{base_table_name}", 2)
        self.append_sql(
            f"FOREIGN KEY ({to_string_with_prefix(keys_name, base_table_name)})", 4)
        self.append_sql(
            f"REFERENCES {base_table_name}({to_string(keys_name)})", 4)
        self.append_sql(");")
        self.append_new_line()

    def _append_column(self, column_name, column_type, default_value=None,
                       not_null=False, prefix=None, has_comma=True):
        sql = f"{column_name.strip()} {column_type.strip()}"
        if prefix:
            sql = f"{prefix}_{sql}"
        if default_value is not None:
            sql += f" DEFAULT '{default_value}'"
        if not_null:
            sql += " NOT NULL"
        if has_comma:
            sql += ","
        self.append_sql(sql, 2)

    def _append_column_with_add(self, add_keyword, column_name, column_type,
                                default_value, not_null, prefix, has_comma):
        sql = f"{column_name.strip()} {column_type.strip()}"
        if prefix:
            sql = f"{prefix}_{sql}"
        if default_value is not None:
            sql += f" DEFAULT '{default_value}'"
        if not_null:
            sql += " NOT NULL"
        if has_comma:
            sql += ","
        else:
            sql += ";"
        self.append_sql(f"{add_keyword} {sql}", 2)

    def _append_column_with_comma(self, column_name, column_type, prefix,
                                  has_comma):
        self._append_column(column_name, column_type, prefix=prefix,
                            has_comma=has_comma)

    def _append_columns_with_comma(self, columns, types, length, scale,
                                   prefix):
        for i in range(len(columns)):
            self._append_column_with_comma(
                columns[i],
                OMTG2PostgisMapper.map_attribute_type(
                    types[i], length[i], scale[i]),
                prefix, True)

    def _append_columns(self, columns_name, columns_type, length, scale,
                        not_null_columns, default_columns, spatial_type,
                        size_columns, number_primary_keys, has_domain):
        geom_type = OMTG2PostgisMapper.map_class_type(spatial_type)
        has_spatial_column = (
            not spatial_type.lower() == 'conventional' and bool(geom_type))
        has_following_content = (
            has_spatial_column or number_primary_keys > 0 or has_domain)

        last_column_index = -1
        for i in range(len(columns_name) - 1, -1, -1):
            if size_columns[i] is None or size_columns[i] == '1':
                last_column_index = i
                break

        for i in range(len(columns_name)):
            if size_columns[i] is None or size_columns[i] == '1':
                needs_comma = (i != last_column_index) or has_following_content
                self._append_column(
                    columns_name[i],
                    OMTG2PostgisMapper.map_attribute_type(
                        columns_type[i], length[i], scale[i]),
                    default_columns[i],
                    not_null_columns[i],
                    has_comma=needs_comma)

        if has_spatial_column:
            has_more = number_primary_keys > 0 or has_domain
            self._append_column("geom", geom_type, has_comma=has_more)

    def _append_check_constraints(self, domain_columns, columns_name,
                                  number_of_primary_keys):
        for i in range(len(domain_columns)):
            if domain_columns[i] is not None:
                check = (
                    f"CONSTRAINT check_{columns_name[i].lower()} CHECK "
                    f"({columns_name[i]} IN "
                    f"({to_string_with_token_separator(domain_columns[i])}))")
                if number_of_primary_keys > 0:
                    self.append_sql(check + ",", 2)
                else:
                    self.append_sql(check, 2)


# ---------------------------------------------------------------------------
# OnLine Constraints Writer (triggers)
# ---------------------------------------------------------------------------

class PostgisOnLineConstraintsWriter(SQLWriter):

    _B_TABLE_NAME = "<B_TABLE_NAME>"
    _A_TABLE_NAME = "<A_TABLE_NAME>"
    _B_TABLE_KEYS_FORMAT = "<B_TABLE_KEYS_FORMAT>"
    _B_TABLE_KEYS_ARGS = "<B_TABLE_KEYS_ARGS>"
    _SPATIAL_RELATION = "<SPATIAL_RELATION>"
    _SPATIAL_RELATION_FUNCTION = "<SPATIAL_RELATION_FUNCTION>"
    _VAL_TOP_REL_NAME = "<VAL_TOP_REL_NAME>"

    _OPERATOR = "<OPERATOR>"
    _NOT_OPERATOR = "<NOT_OPERATOR>"

    _DISTANCE = "<DISTANCE>"
    _UNIT = "<UNIT>"

    _SUPERCLASS_TABLE_NAME = "<SUPERCLASS_TABLE_NAME>"
    _SUBCLASS_TABLE_NAME = "<SUBCLASS_TABLE_NAME>"
    _SUBCLASS_TABLE_KEYS = "<SUBCLASS_TABLE_KEYS>"
    _SUBCLASSES_TABLE_NAMES = "<SUBCLASSES_TABLE_NAMES>"

    _SELECTS = "<SELECTS>"
    _DISJOINT_CONDITION = "<DISJOINT_CONDITION>"
    _VAL_DISJOINT_GEN_NAME = "<VAL_DISJOINT_GEN_NAME>"

    _COMMENT = "<COMMENT>"

    _TPL_TOP_REL = "validate_topological_relationship_template.sql"
    _TPL_TOP_REL_NEAR = "validate_topological_relationship_near_template.sql"
    _TPL_TOP_REL_DISTANT = "validate_topological_relationship_distant_template.sql"
    _TPL_DISJOINT_GEN = "validate_disjoint_generalization_template.sql"
    _TPL_USER_REST = "validate_user_restriction_template.sql"
    _TPL_USER_REST_NEAR = "validate_user_restriction_near_template.sql"
    _TPL_USER_REST_DISTANT = "validate_user_restriction_distant_template.sql"

    def __init__(self, target):
        super().__init__(target)

    # -- template reading ----------------------------------------------------

    @staticmethod
    def _read_template(filename):
        path = os.path.join(TEMPLATE_DIR, filename)
        with open(path, 'r', encoding='utf-8') as f:
            return f.readlines()

    # -- spatial relation function builder -----------------------------------

    @staticmethod
    def _build_spatial_relation_function(spatial_relations):
        if len(spatial_relations) == 1:
            func = OMTG2PostgisMapper.map_spatial_relation(
                spatial_relations[0])
            return f"{func}(a.geom, NEW.geom)"

        parts = []
        for sr in spatial_relations:
            func = OMTG2PostgisMapper.map_spatial_relation(sr)
            parts.append(f"{func}(a.geom, NEW.geom)")
        return "(" + " OR ".join(parts) + ")"

    # -- process helpers -----------------------------------------------------

    def _process_table_names(self, sql, a_table_name, b_table_name,
                             b_table_keys):
        if self._VAL_TOP_REL_NAME in sql:
            val_name = (validate_length_name(a_table_name) + "_"
                        + validate_length_name(b_table_name)).lower()
            sql = replace_all(sql, self._VAL_TOP_REL_NAME, val_name)

        if self._B_TABLE_NAME in sql:
            sql = replace_all(sql, self._B_TABLE_NAME,
                              b_table_name.lower())

        if self._A_TABLE_NAME in sql:
            sql = replace_all(sql, self._A_TABLE_NAME,
                              a_table_name.lower())

        if self._B_TABLE_KEYS_FORMAT in sql:
            sql = replace_all(sql, self._B_TABLE_KEYS_FORMAT,
                              columns_to_format_string(b_table_keys))

        if self._B_TABLE_KEYS_ARGS in sql:
            args = columns_to_args_list(b_table_keys, "NEW.", "")
            if args:
                sql = replace_all(sql, self._B_TABLE_KEYS_ARGS,
                                  ", " + args)
            else:
                sql = replace_all(sql, self._B_TABLE_KEYS_ARGS, "")

        return sql

    def _process_spatial_relation(self, sql, a_table_name, b_table_name,
                                  b_table_keys, spatial_relation):
        sql = self._process_table_names(sql, a_table_name, b_table_name,
                                        b_table_keys)

        if self._COMMENT in sql:
            sql = replace_all(
                sql, self._COMMENT,
                f"-- Validate the topological relationship "
                f"between {a_table_name} and {b_table_name}")

        if self._SPATIAL_RELATION_FUNCTION in sql:
            spatial_func = self._build_spatial_relation_function(
                spatial_relation)
            sql = replace_all(sql, self._SPATIAL_RELATION_FUNCTION,
                              spatial_func)

        if self._SPATIAL_RELATION in sql:
            sql = replace_all(sql, self._SPATIAL_RELATION,
                              to_string(spatial_relation).lower())

        return sql

    def _process_spatial_relation_near(self, sql, a_table_name,
                                       b_table_name, b_table_keys,
                                       distance, unit):
        sql = self._process_table_names(sql, a_table_name, b_table_name,
                                        b_table_keys)

        if self._COMMENT in sql:
            sql = replace_all(
                sql, self._COMMENT,
                f"-- Validate the topological relationship NEAR "
                f"between {a_table_name} and {b_table_name}")

        if self._DISTANCE in sql:
            sql = replace(sql, self._DISTANCE, distance)

        if self._UNIT in sql:
            sql = replace(sql, self._UNIT, unit if unit else "meters")

        return sql

    def _process_spatial_relation_distant(self, sql, a_table_name,
                                          b_table_name, b_table_keys,
                                          distance, unit):
        sql = self._process_table_names(sql, a_table_name, b_table_name,
                                        b_table_keys)

        if self._COMMENT in sql:
            sql = replace_all(
                sql, self._COMMENT,
                f"-- Validate the topological relationship DISTANT "
                f"between {a_table_name} and {b_table_name}")

        if self._DISTANCE in sql:
            sql = replace(sql, self._DISTANCE, distance)

        if self._UNIT in sql:
            sql = replace(sql, self._UNIT, unit if unit else "meters")

        return sql

    def _process_user_restriction(self, sql, a_table_name, b_table_name,
                                  b_table_keys, spatial_relation,
                                  can_occur):
        sql = self._process_table_names(sql, a_table_name, b_table_name,
                                        b_table_keys)

        if self._COMMENT in sql:
            sql = replace_all(
                sql, self._COMMENT,
                f"-- Validate the user-defined restriction "
                f"between {a_table_name} and {b_table_name}")

        if self._SPATIAL_RELATION_FUNCTION in sql:
            spatial_func = self._build_spatial_relation_function(
                spatial_relation)
            sql = replace_all(sql, self._SPATIAL_RELATION_FUNCTION,
                              spatial_func)

        if self._SPATIAL_RELATION in sql:
            sql = replace_all(sql, self._SPATIAL_RELATION,
                              to_string(spatial_relation).lower())

        if self._OPERATOR in sql:
            sql = replace_all(sql, self._OPERATOR,
                              "" if can_occur else "NOT")

        if self._NOT_OPERATOR in sql:
            sql = replace_all(sql, self._NOT_OPERATOR,
                              "NOT" if can_occur else "")

        return sql

    def _process_user_restriction_near(self, sql, a_table_name,
                                       b_table_name, b_table_keys,
                                       distance, unit, can_occur):
        sql = self._process_table_names(sql, a_table_name, b_table_name,
                                        b_table_keys)

        if self._COMMENT in sql:
            sql = replace_all(
                sql, self._COMMENT,
                f"-- Validate the user-defined restriction NEAR "
                f"between {a_table_name} and {b_table_name}")

        if self._DISTANCE in sql:
            sql = replace(sql, self._DISTANCE, distance)

        if self._UNIT in sql:
            sql = replace(sql, self._UNIT, unit if unit else "meters")

        if self._OPERATOR in sql:
            sql = replace_all(sql, self._OPERATOR,
                              "" if can_occur else "NOT")

        if self._NOT_OPERATOR in sql:
            sql = replace_all(sql, self._NOT_OPERATOR,
                              "NOT" if can_occur else "")

        return sql

    def _process_user_restriction_distant(self, sql, a_table_name,
                                          b_table_name, b_table_keys,
                                          distance, unit, can_occur):
        sql = self._process_table_names(sql, a_table_name, b_table_name,
                                        b_table_keys)

        if self._COMMENT in sql:
            sql = replace_all(
                sql, self._COMMENT,
                f"-- Validate the user-defined restriction DISTANT "
                f"between {a_table_name} and {b_table_name}")

        if self._DISTANCE in sql:
            sql = replace(sql, self._DISTANCE, distance)

        if self._UNIT in sql:
            sql = replace(sql, self._UNIT, unit if unit else "meters")

        if self._OPERATOR in sql:
            sql = replace_all(sql, self._OPERATOR,
                              "" if can_occur else "NOT")

        if self._NOT_OPERATOR in sql:
            sql = replace_all(sql, self._NOT_OPERATOR,
                              "NOT" if can_occur else "")

        return sql

    def _generate_selects_disjoint_constraint(self, subclasses_table_names,
                                              subclass_table_keys,
                                              superclass_table_name,
                                              subclass_table_name):
        output = ""
        for i in range(len(subclasses_table_names)):
            if subclasses_table_names[i].lower() != subclass_table_name.lower():
                select = (
                    "    SELECT EXISTS (\n"
                    "        SELECT 1\n"
                    "        FROM <SUBCLASSES_TABLE_NAMES>\n"
                    "        WHERE <DISJOINT_CONDITION>\n"
                    "    ) INTO n;\n"
                )
                select = replace(
                    select, self._SUBCLASSES_TABLE_NAMES,
                    table_to_string_single(subclasses_table_names[i]))
                select = replace(
                    select, self._DISJOINT_CONDITION,
                    keys_to_string_postgis(subclass_table_keys,
                                           superclass_table_name))

                keys_format = columns_to_format_string(subclass_table_keys)
                keys_args = columns_to_args_list(
                    subclass_table_keys, "NEW.", superclass_table_name)
                args_clause = (", " + keys_args) if keys_args else ""

                raise_block = (
                    "    IF n THEN\n"
                    f"      RAISE EXCEPTION 'Disjoint constraint of "
                    f"generalization on table {subclass_table_name} "
                    f"{keys_format}is violated'"
                    f"{args_clause};\n"
                    "    END IF;\n"
                )
                output += select + "\n" + raise_block + "\n"

        return output

    def _process_disjoint_constraint(self, sql, subclass_table_name,
                                     subclass_table_keys,
                                     subclasses_table_names,
                                     superclass_table_name):
        if self._COMMENT in sql:
            sql = replace(
                sql, self._COMMENT,
                f"-- Validate the disjoint constraint on subclass "
                f"{subclass_table_name}")

        if self._VAL_DISJOINT_GEN_NAME in sql:
            sql = replace(
                sql, self._VAL_DISJOINT_GEN_NAME,
                validate_length_name(subclass_table_name).lower())

        if self._SUBCLASS_TABLE_NAME in sql:
            sql = replace(sql, self._SUBCLASS_TABLE_NAME,
                          subclass_table_name.lower())

        if self._SELECTS in sql:
            sql = replace(
                sql, self._SELECTS,
                self._generate_selects_disjoint_constraint(
                    subclasses_table_names, subclass_table_keys,
                    superclass_table_name, subclass_table_name))

        return sql

    # -- public constraint append methods ------------------------------------

    def append_topological_relationship_constraint(self, a_table_name,
                                                   b_table_name,
                                                   b_table_keys,
                                                   spatial_relations):
        for line in self._read_template(self._TPL_TOP_REL):
            sql = line.rstrip('\n')
            sql = self._process_spatial_relation(
                sql, a_table_name, b_table_name, b_table_keys,
                spatial_relations)
            self.append_sql(sql)

    def append_topological_relationship_near_constraint(
            self, a_table_name, b_table_name, b_table_keys, distance, unit):
        for line in self._read_template(self._TPL_TOP_REL_NEAR):
            sql = line.rstrip('\n')
            sql = self._process_spatial_relation_near(
                sql, a_table_name, b_table_name, b_table_keys, distance,
                unit)
            self.append_sql(sql)

    def append_topological_relationship_distant_constraint(
            self, a_table_name, b_table_name, b_table_keys, distance, unit):
        for line in self._read_template(self._TPL_TOP_REL_DISTANT):
            sql = line.rstrip('\n')
            sql = self._process_spatial_relation_distant(
                sql, a_table_name, b_table_name, b_table_keys, distance,
                unit)
            self.append_sql(sql)

    def append_user_restriction_constraint(self, a_table_name, b_table_name,
                                           b_table_keys, spatial_relations,
                                           can_occur):
        for line in self._read_template(self._TPL_USER_REST):
            sql = line.rstrip('\n')
            sql = self._process_user_restriction(
                sql, a_table_name, b_table_name, b_table_keys,
                spatial_relations, can_occur)
            self.append_sql(sql)

    def append_user_restriction_near_constraint(self, a_table_name,
                                                b_table_name, b_table_keys,
                                                distance, unit, can_occur):
        for line in self._read_template(self._TPL_USER_REST_NEAR):
            sql = line.rstrip('\n')
            sql = self._process_user_restriction_near(
                sql, a_table_name, b_table_name, b_table_keys, distance,
                unit, can_occur)
            self.append_sql(sql)

    def append_user_restriction_distant_constraint(self, a_table_name,
                                                   b_table_name,
                                                   b_table_keys, distance,
                                                   unit, can_occur):
        for line in self._read_template(self._TPL_USER_REST_DISTANT):
            sql = line.rstrip('\n')
            sql = self._process_user_restriction_distant(
                sql, a_table_name, b_table_name, b_table_keys, distance,
                unit, can_occur)
            self.append_sql(sql)

    def append_disjoint_constraint(self, subclass_table_name,
                                   subclass_table_keys,
                                   subclasses_table_names):
        for line in self._read_template(self._TPL_DISJOINT_GEN):
            sql = line.rstrip('\n')
            sql = self._process_disjoint_constraint(
                sql, subclass_table_name, subclass_table_keys,
                subclasses_table_names, "")
            self.append_sql(sql)

    def append_disjoint_constraint_with_partial(self, subclass_table_name,
                                                subclass_table_keys,
                                                subclasses_table_names,
                                                superclass_table_name):
        for line in self._read_template(self._TPL_DISJOINT_GEN):
            sql = line.rstrip('\n')
            sql = self._process_disjoint_constraint(
                sql, subclass_table_name, subclass_table_keys,
                subclasses_table_names, superclass_table_name)
            self.append_sql(sql)


# ---------------------------------------------------------------------------
# OffLine Constraints Writer (functions / procedures)
# ---------------------------------------------------------------------------

class PostgisOffLineConstraintsWriter(SQLWriter):

    _WHOLE_TABLE_NAME = "<WHOLE_TABLE_NAME>"
    _PART_TABLE_NAME = "<PART_TABLE_NAME>"
    _WHOLE_TABLE_KEYS = "<WHOLE_TABLE_KEYS>"
    _PART_TABLE_KEYS = "<PART_TABLE_KEYS>"
    _VAL_SPA_AGR_NAME = "<VAL_SPA_AGR_NAME>"

    _PLANAR_SUB_TABLE_NAME = "<PLANAR_SUB_TABLE_NAME>"
    _PLANAR_SUB_TABLE_KEYS = "<PLANAR_SUB_TABLE_KEYS>"
    _VAL_PLA_SUB_NAME = "<VAL_PLA_SUB_NAME>"

    _ISOLINE_TABLE_NAME = "<ISOLINE_TABLE_NAME>"
    _ISOLINE_TABLE_KEYS = "<ISOLINE_TABLE_KEYS>"
    _VAL_ISOLINE_NAME = "<VAL_ISOLINE_NAME>"

    _TIN_TABLE_NAME = "<TIN_TABLE_NAME>"
    _TIN_TABLE_KEYS = "<TIN_TABLE_KEYS>"
    _VAL_TIN_NAME = "<VAL_TIN_NAME>"

    _ARC_TABLE_NAME = "<ARC_TABLE_NAME>"
    _NODE_TABLE_NAME = "<NODE_TABLE_NAME>"
    _ARC_TABLE_KEYS = "<ARC_TABLE_KEYS>"
    _NODE_TABLE_KEYS = "<NODE_TABLE_KEYS>"
    _VAL_NETWOK_NAME = "<VAL_NETWOK_NAME>"

    _COMMENT = "<COMMENT>"

    _TPL_SPATIAL_AGG = "validate_spatial_aggregation_template.sql"
    _TPL_PLANAR_SUB = "validate_planar_subdivision_template.sql"
    _TPL_ISOLINE = "validate_isoline_template.sql"
    _TPL_NETWORK = "validate_arc_node_network_template.sql"
    _TPL_ARC_ARC_NETWORK = "validate_arc_arc_network_template.sql"
    _TPL_TIN = "validate_tin_template.sql"

    def __init__(self, target):
        super().__init__(target)

    @staticmethod
    def _read_template(filename):
        path = os.path.join(TEMPLATE_DIR, filename)
        with open(path, 'r', encoding='utf-8') as f:
            return f.readlines()

    # -- process helpers -----------------------------------------------------

    def _process_spatial_aggregation_constraint(self, sql, whole_table_name,
                                                whole_table_keys,
                                                part_table_name,
                                                part_table_keys):
        if self._COMMENT in sql:
            sql = replace_all(
                sql, self._COMMENT,
                f"-- Validate the spatial aggregation between the whole "
                f"{whole_table_name} and the part {part_table_name}")

        if self._VAL_SPA_AGR_NAME in sql:
            sql = replace_all(
                sql, self._VAL_SPA_AGR_NAME,
                (validate_length_name(whole_table_name) + "_"
                 + validate_length_name(part_table_name)).lower())

        if self._WHOLE_TABLE_NAME in sql:
            sql = replace_all(sql, self._WHOLE_TABLE_NAME,
                              whole_table_name.lower())

        if self._PART_TABLE_NAME in sql:
            sql = replace_all(sql, self._PART_TABLE_NAME,
                              part_table_name.lower())

        if self._WHOLE_TABLE_KEYS in sql:
            sql = replace_all(sql, self._WHOLE_TABLE_KEYS,
                              columns_to_string_with_fallback(
                                  whole_table_keys))

        if self._PART_TABLE_KEYS in sql:
            sql = replace_all(sql, self._PART_TABLE_KEYS,
                              columns_to_string_with_fallback(
                                  part_table_keys))

        return sql

    def _process_planar_subdivision_constraint(self, sql,
                                               planar_sub_table_name,
                                               planar_sub_table_keys):
        if self._COMMENT in sql:
            sql = replace_all(
                sql, self._COMMENT,
                f"-- Validate the planar subdivision on "
                f"{planar_sub_table_name}")

        if self._VAL_PLA_SUB_NAME in sql:
            sql = replace_all(
                sql, self._VAL_PLA_SUB_NAME,
                validate_length_name(planar_sub_table_name).lower())

        if self._PLANAR_SUB_TABLE_NAME in sql:
            sql = replace_all(sql, self._PLANAR_SUB_TABLE_NAME,
                              planar_sub_table_name.lower())

        if self._PLANAR_SUB_TABLE_KEYS in sql:
            sql = replace_all(sql, self._PLANAR_SUB_TABLE_KEYS,
                              columns_to_string_with_fallback(
                                  planar_sub_table_keys))

        return sql

    def _process_network_constraint(self, sql, arc_table_name,
                                    arc_table_keys, node_table_name=None,
                                    node_table_keys=None):
        if node_table_name is not None:
            if self._COMMENT in sql:
                sql = replace_all(
                    sql, self._COMMENT,
                    f"-- Validate the network between the "
                    f"{arc_table_name} and {node_table_name}")

            if self._VAL_NETWOK_NAME in sql:
                sql = replace_all(
                    sql, self._VAL_NETWOK_NAME,
                    (validate_length_name(arc_table_name) + "_"
                     + validate_length_name(node_table_name)).lower())

            if self._NODE_TABLE_NAME in sql:
                sql = replace_all(sql, self._NODE_TABLE_NAME,
                                  node_table_name.lower())

            if self._NODE_TABLE_KEYS in sql:
                sql = replace_all(sql, self._NODE_TABLE_KEYS,
                                  columns_to_string_with_fallback(
                                      node_table_keys))
        else:
            if self._COMMENT in sql:
                sql = replace_all(
                    sql, self._COMMENT,
                    f"-- Validate the arc-arc network on "
                    f"{arc_table_name}")

            if self._VAL_NETWOK_NAME in sql:
                sql = replace_all(
                    sql, self._VAL_NETWOK_NAME,
                    validate_length_name(arc_table_name).lower())

        if self._ARC_TABLE_NAME in sql:
            sql = replace_all(sql, self._ARC_TABLE_NAME,
                              arc_table_name.lower())

        if self._ARC_TABLE_KEYS in sql:
            sql = replace_all(sql, self._ARC_TABLE_KEYS,
                              columns_to_string_with_fallback(
                                  arc_table_keys))

        return sql

    def _process_isoline_constraint(self, sql, isoline_table_name,
                                    isoline_table_keys):
        if self._COMMENT in sql:
            sql = replace_all(
                sql, self._COMMENT,
                f"-- Validate the isoline on {isoline_table_name}")

        if self._VAL_ISOLINE_NAME in sql:
            sql = replace_all(
                sql, self._VAL_ISOLINE_NAME,
                validate_length_name(isoline_table_name).lower())

        if self._ISOLINE_TABLE_NAME in sql:
            sql = replace_all(sql, self._ISOLINE_TABLE_NAME,
                              isoline_table_name.lower())

        if self._ISOLINE_TABLE_KEYS in sql:
            sql = replace_all(sql, self._ISOLINE_TABLE_KEYS,
                              columns_to_string_with_fallback(
                                  isoline_table_keys))

        return sql

    def _process_tin_constraint(self, sql, tin_table_name, tin_table_keys):
        if self._COMMENT in sql:
            sql = replace_all(
                sql, self._COMMENT,
                f"-- Validate the TIN on {tin_table_name}")

        if self._VAL_TIN_NAME in sql:
            sql = replace_all(
                sql, self._VAL_TIN_NAME,
                validate_length_name(tin_table_name).lower())

        if self._TIN_TABLE_NAME in sql:
            sql = replace_all(sql, self._TIN_TABLE_NAME,
                              tin_table_name.lower())

        if self._TIN_TABLE_KEYS in sql:
            sql = replace_all(sql, self._TIN_TABLE_KEYS,
                              columns_to_string_with_fallback(
                                  tin_table_keys))

        return sql

    # -- public constraint append methods ------------------------------------

    def append_isoline_constraint(self, isoline_table_name,
                                  isoline_table_keys):
        for line in self._read_template(self._TPL_ISOLINE):
            sql = line.rstrip('\n')
            sql = self._process_isoline_constraint(
                sql, isoline_table_name, isoline_table_keys)
            self.append_sql(sql)

    def append_planar_subdivision_constraint(self, planar_sub_table_name,
                                             planar_sub_table_keys):
        for line in self._read_template(self._TPL_PLANAR_SUB):
            sql = line.rstrip('\n')
            sql = self._process_planar_subdivision_constraint(
                sql, planar_sub_table_name, planar_sub_table_keys)
            self.append_sql(sql)

    def append_tin_constraint(self, tin_table_name, tin_table_keys):
        for line in self._read_template(self._TPL_TIN):
            sql = line.rstrip('\n')
            sql = self._process_tin_constraint(
                sql, tin_table_name, tin_table_keys)
            self.append_sql(sql)

    def append_spatial_aggregation_constraint(self, whole_table_name,
                                              whole_table_keys,
                                              part_table_name,
                                              part_table_keys):
        for line in self._read_template(self._TPL_SPATIAL_AGG):
            sql = line.rstrip('\n')
            sql = self._process_spatial_aggregation_constraint(
                sql, whole_table_name, whole_table_keys,
                part_table_name, part_table_keys)
            self.append_sql(sql)

    def append_network_constraint(self, arc_table_name, arc_table_keys,
                                  node_table_name=None,
                                  node_table_keys=None):
        if node_table_name is not None:
            template = self._TPL_NETWORK
        else:
            template = self._TPL_ARC_ARC_NETWORK

        for line in self._read_template(template):
            sql = line.rstrip('\n')
            sql = self._process_network_constraint(
                sql, arc_table_name, arc_table_keys,
                node_table_name, node_table_keys)
            self.append_sql(sql)


# ---------------------------------------------------------------------------
# PostGIS SQL Generator (façade)
# ---------------------------------------------------------------------------

class PostgisSQLGenerator:

    def __init__(self, ddl_target, offline_target, online_target):
        self._ddl = PostgisDDLWriter(ddl_target)
        self._offline = PostgisOffLineConstraintsWriter(offline_target)
        self._online = PostgisOnLineConstraintsWriter(online_target)

    # -- private helpers -----------------------------------------------------

    def _create_foreign_key_columns(self, rel, omtg_class_sec,
                                    omtg_class_main):
        self._ddl.append_alter_table_add_column(
            rel.name, omtg_class_main.name, omtg_class_sec.name,
            omtg_class_sec.keys_name, omtg_class_sec.keys_type,
            omtg_class_sec.keys_length, omtg_class_sec.keys_scale)

    def _create_foreign_key_constraints(self, rel, omtg_class_sec,
                                        omtg_class_main):
        self._ddl.append_alter_table_add_foreign_key_constraints(
            rel.name, omtg_class_main.name, omtg_class_sec.name,
            omtg_class_sec.keys_name)

    def _create_foreign_key_constraints_nn(self, rel, omtg_class_m,
                                           omtg_class_n):
        self._ddl.append_alter_table_add_foreign_key_constraints_mn(
            rel.name,
            f"{omtg_class_m.name}_{omtg_class_n.name}",
            omtg_class_m.name, omtg_class_m.keys_name,
            omtg_class_n.name, omtg_class_n.keys_name)

    def _create_spatial_index(self, omtg_class):
        self._ddl.append_create_spatial_index(omtg_class.name)

    def _create_spatial_class_constraint(self, omtg_class):
        if omtg_class.is_isoline():
            self._ddl.create_spatial_error_table()
            self._offline.append_isoline_constraint(
                omtg_class.name, omtg_class.keys_name)
        elif omtg_class.is_planar_subdivision():
            self._ddl.create_spatial_error_table()
            self._offline.append_planar_subdivision_constraint(
                omtg_class.name, omtg_class.keys_name)
        elif omtg_class.is_tin():
            self._ddl.create_spatial_error_table()
            self._offline.append_tin_constraint(
                omtg_class.name, omtg_class.keys_name)

    def _create_topological_relationship_constraint(self, rel,
                                                    omtg_class_a,
                                                    omtg_class_b):
        sr = rel.spatial_relation
        if (len(sr) == 1
                and sr[0].lower() == 'near'):
            self._online.append_topological_relationship_near_constraint(
                omtg_class_a.name, omtg_class_b.name,
                omtg_class_b.keys_name, rel.distance, rel.unit)
        elif (len(sr) == 1
              and sr[0].lower() == 'distant'):
            self._online.append_topological_relationship_distant_constraint(
                omtg_class_a.name, omtg_class_b.name,
                omtg_class_b.keys_name, rel.distance, rel.unit)
        else:
            self._online.append_topological_relationship_constraint(
                omtg_class_a.name, omtg_class_b.name,
                omtg_class_b.keys_name, sr)

    def _create_user_restriction_constraint(self, rel, omtg_class_a,
                                            omtg_class_b):
        sr = rel.spatial_relation
        if (len(sr) == 1
                and sr[0].lower() == 'near'):
            self._online.append_user_restriction_near_constraint(
                omtg_class_a.name, omtg_class_b.name,
                omtg_class_b.keys_name, rel.distance, rel.unit,
                rel.spatial_relation_can_occur)
        elif (len(sr) == 1
              and sr[0].lower() == 'distant'):
            self._online.append_user_restriction_distant_constraint(
                omtg_class_a.name, omtg_class_b.name,
                omtg_class_b.keys_name, rel.distance, rel.unit,
                rel.spatial_relation_can_occur)
        else:
            self._online.append_user_restriction_constraint(
                omtg_class_a.name, omtg_class_b.name,
                omtg_class_b.keys_name, sr,
                rel.spatial_relation_can_occur)

    def _create_spatial_aggregation_constraint(self, omtg_rel,
                                               omtg_class_whole,
                                               omtg_class_part):
        self._ddl.create_spatial_error_table()
        self._offline.append_spatial_aggregation_constraint(
            omtg_class_whole.name, omtg_class_whole.keys_name,
            omtg_class_part.name, omtg_class_part.keys_name)

    def _create_network_constraint_arc_node(self, omtg_rel, omtg_arc,
                                            omtg_node):
        self._ddl.create_spatial_error_table()
        self._offline.append_network_constraint(
            omtg_arc.name, omtg_arc.keys_name,
            omtg_node.name, omtg_node.keys_name)

    def _create_network_constraint_arc_arc(self, omtg_rel, omtg_arc):
        self._ddl.create_spatial_error_table()
        self._offline.append_network_constraint(
            omtg_arc.name, omtg_arc.keys_name)

    def _create_disjoint_constraint(self, omtg_rel, super_class,
                                    sub_classes):
        for sub_class in sub_classes:
            self._online.append_disjoint_constraint(
                sub_class.name, sub_class.keys_name,
                omtg_rel.subclasses)

    def _create_disjoint_constraint_with_partial(self, omtg_rel,
                                                 super_class, sub_classes):
        for sub_class in sub_classes:
            self._online.append_disjoint_constraint_with_partial(
                sub_class.name, super_class.keys_name,
                omtg_rel.subclasses, super_class.name)

    # -- public mapping API --------------------------------------------------

    def create_table(self, omtg_class):
        self._ddl.append_create_table(
            omtg_class.name,
            omtg_class.attributes_name,
            omtg_class.attributes_type,
            omtg_class.attribute_length,
            omtg_class.attribute_scale,
            omtg_class.keys_name,
            omtg_class.attribute_not_nulls,
            omtg_class.attribute_default,
            omtg_class.type,
            omtg_class.attribute_domain,
            omtg_class.attribute_size,
            omtg_class.has_attribute_with_domain())

        self._ddl.create_multivalued_tables(
            omtg_class.name,
            omtg_class.attributes_name,
            omtg_class.attributes_type,
            omtg_class.attribute_length,
            omtg_class.attribute_scale,
            omtg_class.keys_name,
            omtg_class.keys_type,
            omtg_class.keys_length,
            omtg_class.keys_scale,
            omtg_class.attribute_size)

        if omtg_class.is_spatial() and not omtg_class.is_tesselation():
            self._create_spatial_class_constraint(omtg_class)
            self._create_spatial_index(omtg_class)

    def create_table_from_relationship(self, omtg_class_m, omtg_class_n):
        self._ddl.append_create_table_mn(
            f"{omtg_class_m.name}_{omtg_class_n.name}",
            omtg_class_m.name, omtg_class_n.name,
            omtg_class_m.keys_name, omtg_class_m.keys_type,
            omtg_class_m.attribute_length, omtg_class_m.attribute_scale,
            omtg_class_n.keys_name, omtg_class_n.keys_type,
            omtg_class_n.attribute_length, omtg_class_n.attribute_scale)

    def map_class(self, omtg_class):
        self.create_table(omtg_class)

    def map_relationship(self, rel, omtg_class_1a, omtg_class_1b,
                         omtg_class_1a_list, omtg_class_1b_list):
        if omtg_class_1a_list is not None and omtg_class_1b_list is not None:
            for class_a in omtg_class_1a_list:
                for class_b in omtg_class_1b_list:
                    self._create_foreign_key_columns(rel, class_a, class_b)
                    self._create_foreign_key_constraints(rel, class_a,
                                                         class_b)
        elif omtg_class_1a_list is not None:
            for cls in omtg_class_1a_list:
                self._create_foreign_key_columns(rel, cls, omtg_class_1b)
                self._create_foreign_key_constraints(rel, cls,
                                                      omtg_class_1b)
        elif omtg_class_1b_list is not None:
            for cls in omtg_class_1b_list:
                self._create_foreign_key_columns(rel, omtg_class_1a, cls)
                self._create_foreign_key_constraints(rel, omtg_class_1a,
                                                      cls)

        if omtg_class_1a_list is None and omtg_class_1b_list is None:
            self._create_foreign_key_columns(rel, omtg_class_1a,
                                             omtg_class_1b)
            self._create_foreign_key_constraints(rel, omtg_class_1a,
                                                  omtg_class_1b)

    def map_conventional_relationship_11(self, rel, omtg_class_a,
                                         omtg_class_b, class_a_list,
                                         class_b_list):
        self.map_relationship(rel, omtg_class_a, omtg_class_b,
                              class_a_list, class_b_list)

    def map_conventional_relationship_1n(self, rel, omtg_class_1,
                                         omtg_class_n, class_1_list,
                                         class_n_list):
        self.map_relationship(rel, omtg_class_1, omtg_class_n,
                              class_1_list, class_n_list)

    def map_conventional_relationship_n1(self, rel, omtg_class_n,
                                         omtg_class_1, class_n_list,
                                         class_1_list):
        self.map_relationship(rel, omtg_class_1, omtg_class_n,
                              class_1_list, class_n_list)

    def map_conventional_relationship_mn(self, rel, omtg_class_m,
                                         omtg_class_n, class_m_list,
                                         class_n_list):
        if class_m_list is not None and class_n_list is not None:
            for class_a in class_m_list:
                for class_b in class_n_list:
                    self.create_table_from_relationship(class_a, class_b)
                    self._create_foreign_key_constraints_nn(rel, class_a,
                                                            class_b)
        elif class_m_list is not None:
            for cls in class_m_list:
                self.create_table_from_relationship(cls, omtg_class_n)
                self._create_foreign_key_constraints_nn(rel, cls,
                                                        omtg_class_n)
        elif class_n_list is not None:
            for cls in class_n_list:
                self.create_table_from_relationship(omtg_class_m, cls)
                self._create_foreign_key_constraints_nn(rel, omtg_class_m,
                                                        cls)

        if class_m_list is None and class_n_list is None:
            self.create_table_from_relationship(omtg_class_m, omtg_class_n)
            self._create_foreign_key_constraints_nn(rel, omtg_class_m,
                                                    omtg_class_n)

    def map_topological_relationship(self, rel, omtg_class_a, omtg_class_b,
                                     class_a_list, class_b_list):
        if class_a_list is not None and class_b_list is not None:
            for ca in class_a_list:
                for cb in class_b_list:
                    self._create_topological_relationship_constraint(
                        rel, ca, cb)
        elif class_a_list is not None:
            for cls in class_a_list:
                self._create_topological_relationship_constraint(
                    rel, cls, omtg_class_b)
        elif class_b_list is not None:
            for cls in class_b_list:
                self._create_topological_relationship_constraint(
                    rel, omtg_class_a, cls)

        if class_a_list is None and class_b_list is None:
            self._create_topological_relationship_constraint(
                rel, omtg_class_a, omtg_class_b)

    def map_user_restriction(self, rel, omtg_class_a, omtg_class_b,
                             class_a_list, class_b_list):
        if class_a_list is not None and class_b_list is not None:
            for ca in class_a_list:
                for cb in class_b_list:
                    self._create_user_restriction_constraint(rel, ca, cb)
        elif class_a_list is not None:
            for cls in class_a_list:
                self._create_user_restriction_constraint(
                    rel, cls, omtg_class_b)
        elif class_b_list is not None:
            for cls in class_b_list:
                self._create_user_restriction_constraint(
                    rel, omtg_class_a, cls)

        if class_a_list is None and class_b_list is None:
            self._create_user_restriction_constraint(
                rel, omtg_class_a, omtg_class_b)

    def map_conventional_aggregation(self, rel, omtg_class_1, omtg_class_n,
                                     class_1_list, class_n_list):
        self.map_relationship(rel, omtg_class_1, omtg_class_n,
                              class_1_list, class_n_list)

    def map_spatial_aggregation(self, rel, omtg_class_whole,
                                omtg_class_part, class_whole_list,
                                class_part_list):
        if class_whole_list is not None and class_part_list is not None:
            for ca in class_whole_list:
                for cb in class_part_list:
                    self._create_spatial_aggregation_constraint(rel, ca, cb)
        elif class_whole_list is not None:
            for cls in class_whole_list:
                self._create_spatial_aggregation_constraint(
                    rel, cls, omtg_class_part)
        elif class_part_list is not None:
            for cls in class_part_list:
                self._create_spatial_aggregation_constraint(
                    rel, omtg_class_whole, cls)

        if class_whole_list is None and class_part_list is None:
            self._create_spatial_aggregation_constraint(
                rel, omtg_class_whole, omtg_class_part)

    def map_network(self, omtg_rel, omtg_arc, omtg_node=None,
                    arc_list=None, node_list=None):
        if omtg_node is not None:
            self._create_network_constraint_arc_node(
                omtg_rel, omtg_arc, omtg_node)
        else:
            self._create_network_constraint_arc_arc(omtg_rel, omtg_arc)

    # -- generalization mapping ----------------------------------------------

    def map_generalization_total(self, omtg_rel, super_class, sub_classes):
        for sub_class in sub_classes:
            new_attributes = super_class.get_attributes_with_prefix(
                super_class.name)
            new_attributes.extend(sub_class.attributes)
            sub_class.attributes = new_attributes
            self.map_class(sub_class)

    def map_generalization_partial(self, omtg_rel, super_class, sub_classes):
        self.map_class(super_class)
        for sub_class in sub_classes:
            self.map_class(sub_class)
            self._create_foreign_key_columns(omtg_rel, super_class,
                                             sub_class)
            self._create_foreign_key_constraints(omtg_rel, super_class,
                                                  sub_class)

    def map_conventional_generalization_total_disjoint(
            self, omtg_rel, super_class, sub_classes):
        self.map_generalization_total(omtg_rel, super_class, sub_classes)
        self._create_disjoint_constraint(omtg_rel, super_class, sub_classes)

    def map_conventional_generalization_total_overlap(
            self, omtg_rel, super_class, sub_classes):
        self.map_generalization_total(omtg_rel, super_class, sub_classes)

    def map_conventional_generalization_partial_disjoint(
            self, omtg_rel, super_class, sub_classes):
        self.map_generalization_partial(omtg_rel, super_class, sub_classes)
        self._create_disjoint_constraint_with_partial(
            omtg_rel, super_class, sub_classes)

    def map_conventional_generalization_partial_overlap(
            self, omtg_rel, super_class, sub_classes):
        self.map_generalization_partial(omtg_rel, super_class, sub_classes)

    def map_conceptual_generalization_disjoint(self, omtg_rel, super_class,
                                               sub_classes):
        self.map_generalization_total(omtg_rel, super_class, sub_classes)
        self._create_disjoint_constraint(omtg_rel, super_class, sub_classes)

    def map_conceptual_generalization_overlap(self, omtg_rel, super_class,
                                              sub_classes):
        self.map_generalization_total(omtg_rel, super_class, sub_classes)

    # -- lifecycle -----------------------------------------------------------

    def close(self):
        self._ddl.close()
        self._offline.close()
        self._online.close()


# ---------------------------------------------------------------------------
# OMTG2Postgis  (orchestrator)
# ---------------------------------------------------------------------------

class OMTG2Postgis:

    def __init__(self, omtg_schema, ddl_target, offline_target,
                 online_target):
        self._schema = omtg_schema
        self._generator = PostgisSQLGenerator(
            ddl_target, offline_target, online_target)

    def map_schema(self):
        gen = self._generator
        schema = self._schema

        for omtg_class in schema.get_classes_not_in_generalization():
            gen.map_class(omtg_class)

        for omtg_rel in schema.get_relationships():
            if omtg_rel.type_equals("conventional-generalization"):
                super_class = schema.get_class(omtg_rel.get_class1())
                sub_classes = schema.get_sub_classes(omtg_rel)
                if omtg_rel.is_total():
                    if omtg_rel.is_disjoint():
                        gen.map_conventional_generalization_total_disjoint(
                            omtg_rel, super_class, sub_classes)
                    else:
                        gen.map_conventional_generalization_total_overlap(
                            omtg_rel, super_class, sub_classes)
                else:
                    if omtg_rel.is_disjoint():
                        gen.map_conventional_generalization_partial_disjoint(
                            omtg_rel, super_class, sub_classes)
                    else:
                        gen.map_conventional_generalization_partial_overlap(
                            omtg_rel, super_class, sub_classes)

            elif omtg_rel.type_equals("conceptual-generalization"):
                super_class = schema.get_class(omtg_rel.get_class1())
                sub_classes = schema.get_sub_classes(omtg_rel)
                if omtg_rel.is_disjoint():
                    gen.map_conceptual_generalization_disjoint(
                        omtg_rel, super_class, sub_classes)
                else:
                    gen.map_conceptual_generalization_overlap(
                        omtg_rel, super_class, sub_classes)

        super_classes_total = schema.get_super_classes_of_total_generalization()

        for omtg_rel in schema.get_relationships_without_generalization():
            omtg_class_a = schema.get_class(omtg_rel.get_class1())
            omtg_class_b = schema.get_class(omtg_rel.get_class2())
            is_tesselation = (omtg_class_a.is_tesselation()
                              or omtg_class_b.is_tesselation())

            class_a_list = None
            if omtg_class_a in super_classes_total:
                class_a_list = schema.get_sub_classes(omtg_class_a)
            class_b_list = None
            if omtg_class_b in super_classes_total:
                class_b_list = schema.get_sub_classes(omtg_class_b)

            if omtg_rel.type_equals("conventional-relationship"):
                cardinality = omtg_rel.get_cardinality()
                if cardinality == OMTGCardinality.ONE_TO_ONE:
                    gen.map_conventional_relationship_11(
                        omtg_rel, omtg_class_a, omtg_class_b,
                        class_a_list, class_b_list)
                elif cardinality == OMTGCardinality.ONE_TO_MANY:
                    gen.map_conventional_relationship_1n(
                        omtg_rel, omtg_class_a, omtg_class_b,
                        class_a_list, class_b_list)
                elif cardinality == OMTGCardinality.MANY_TO_ONE:
                    gen.map_conventional_relationship_n1(
                        omtg_rel, omtg_class_a, omtg_class_b,
                        class_a_list, class_b_list)
                else:
                    gen.map_conventional_relationship_mn(
                        omtg_rel, omtg_class_a, omtg_class_b,
                        class_a_list, class_b_list)

            elif (omtg_rel.type_equals("topological-relationship")
                  and not is_tesselation):
                gen.map_topological_relationship(
                    omtg_rel, omtg_class_a, omtg_class_b,
                    class_a_list, class_b_list)

            elif omtg_rel.type_equals("conventional-aggregation"):
                gen.map_conventional_aggregation(
                    omtg_rel, omtg_class_a, omtg_class_b,
                    class_a_list, class_b_list)

            elif (omtg_rel.type_equals("spatial-aggregation")
                  and not is_tesselation):
                gen.map_spatial_aggregation(
                    omtg_rel, omtg_class_a, omtg_class_b,
                    class_a_list, class_b_list)

            elif omtg_rel.type_equals("network"):
                if omtg_class_a.type == omtg_class_b.type:
                    gen.map_network(omtg_rel, omtg_class_a,
                                    arc_list=class_a_list)
                elif omtg_class_b.type.lower() == "node":
                    gen.map_network(omtg_rel, omtg_class_a, omtg_class_b,
                                    class_a_list, class_b_list)
                else:
                    gen.map_network(omtg_rel, omtg_class_b, omtg_class_a,
                                    class_b_list, class_a_list)

            elif (omtg_rel.type_equals("user-restriction")
                  and not is_tesselation):
                gen.map_user_restriction(
                    omtg_rel, omtg_class_a, omtg_class_b,
                    class_a_list, class_b_list)

        gen.close()
