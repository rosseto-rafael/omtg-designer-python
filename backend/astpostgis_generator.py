"""AST-PostGIS SQL generator for OMTG schemas."""

import os

from omtg_model import (
    OMTGSchema,
    OMTGClass,
    OMTGRelationship,
    OMTGTopologicalRelationship,
    OMTGConventionalRelationship,
    OMTGConventionalGeneralization,
    OMTGConceptualGeneralization,
    OMTGCardinality,
)
from format_sql import FormatSQL
from sql_writer import SQLWriter

_TEMPLATES_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "templates", "astpostgis"
)

_SPATIAL_TYPE_MAP = {
    "polygon": "ast_polygon",
    "point": "ast_point",
    "node": "ast_node",
    "line": "ast_line",
    "sample": "ast_sample",
    "tesselation": "ast_tesselation",
    "un-line": "ast_uniline",
    "bi-line": "ast_biline",
    "isolines": "ast_isoline",
    "planar-subdivision": "ast_planarsubdivision",
    "TIN": "ast_tin",
}


def _read_template(filename):
    path = os.path.join(_TEMPLATES_DIR, filename)
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


# ---------------------------------------------------------------------------
# 1. Mapper
# ---------------------------------------------------------------------------

class OMTG2AstPostgisMapper:

    @staticmethod
    def map_attribute_type(attr_type, length, scale):
        if attr_type.lower() == "varchar":
            return f"VARCHAR({length or '50'})"
        return attr_type.upper()


# ---------------------------------------------------------------------------
# 2. DDL Writer
# ---------------------------------------------------------------------------

class AstPostgisDDLWriter(SQLWriter):

    # -- CREATE TABLE (single class) --

    def append_create_table(self, table_name, columns_name, columns_type,
                            length, scale, keys_name, not_null_columns,
                            default_columns, spatial_type, domain_columns,
                            size_columns, has_domain):
        self.append_comment(f"Create table {table_name}")
        self.append_sql(f"CREATE TABLE {table_name} (")
        self._append_columns(
            columns_name, columns_type, length, scale,
            not_null_columns, default_columns, spatial_type,
            size_columns, len(keys_name), has_domain,
        )
        self._append_check_constraints(domain_columns, columns_name, len(keys_name))
        if keys_name:
            self.append_sql(
                f"CONSTRAINT pk_{table_name} PRIMARY KEY "
                f"({FormatSQL.to_string(keys_name)})", 2,
            )
        self.append_sql(");")
        self.append_sql("")

    # -- CREATE TABLE (M:N relationship) --

    def append_create_table_relationship(self, table_name, table_a, table_b,
                                         cols_m, types_m, len_m, scale_m,
                                         cols_n, types_n, len_n, scale_n):
        self.append_comment(f"Create table {table_name}")
        self.append_sql(f"CREATE TABLE {table_name} (")
        self._append_columns_with_comma(cols_m, types_m, len_m, scale_m, table_a)
        self._append_columns_with_comma(cols_n, types_n, len_n, scale_n, table_b)
        pk = (FormatSQL.to_string(cols_m, table_a) + ","
              + FormatSQL.to_string(cols_n, table_b))
        self.append_sql(
            f"CONSTRAINT pk_{table_name} PRIMARY KEY ({pk})", 2,
        )
        self.append_sql(");")
        self.append_sql("")

    # -- ALTER TABLE ADD COLUMN (foreign key) --

    def append_alter_table_add_column(self, rel_name, main_table, sec_table,
                                       keys_name, keys_type, length, scale):
        self.append_comment(
            f"Add new column (foreign key) on table {main_table} due {rel_name}")
        self.append_sql(f"ALTER TABLE {main_table}")
        for i, key in enumerate(keys_name):
            mapped = OMTG2AstPostgisMapper.map_attribute_type(
                keys_type[i], length[i], scale[i])
            is_last = i == len(keys_name) - 1
            self._append_column_add(
                "ADD COLUMN", key, mapped, None, False, sec_table, not is_last)
        self.append_sql("")

    # -- ALTER TABLE ADD FK constraints --

    def append_alter_table_add_fk_constraints(self, rel_name, main_table,
                                               sec_table, keys_name):
        self.append_comment(
            f"Add foreign key constraint on table {main_table} due {rel_name}")
        self.append_sql(f"ALTER TABLE {main_table} ADD")
        self.append_sql(
            f"CONSTRAINT fk_{FormatSQL.validate_length_name(main_table)}"
            f"_ref_{FormatSQL.validate_length_name(sec_table)}", 2,
        )
        self.append_sql(
            f"FOREIGN KEY ({FormatSQL.to_string(keys_name, sec_table)})", 2)
        self.append_sql(
            f"REFERENCES {sec_table}({FormatSQL.to_string(keys_name)});", 2)
        self.append_sql("")

    def append_alter_table_add_fk_constraints_mn(self, rel_name, main_table,
                                                  table_m, keys_m,
                                                  table_n, keys_n):
        self.append_alter_table_add_fk_constraints(
            rel_name, main_table, table_m, keys_m)
        self.append_alter_table_add_fk_constraints(
            rel_name, main_table, table_n, keys_n)

    # -- Spatial index (keeps original case) --

    def append_create_spatial_index(self, table_name):
        self.append_comment(
            f"Create the spatial index on geom column of {table_name}")
        self.append_sql(f"CREATE INDEX SIDX_{table_name}")
        self.append_sql(f"ON {table_name}", 2)
        self.append_sql("USING GIST (geom);", 2)
        self.append_sql("")

    # -- Multivalued tables --

    def create_multivalued_tables(self, table_name, columns_name, columns_type,
                                   columns_length, columns_scale,
                                   keys_name, keys_type, keys_length, keys_scale,
                                   size_attribute):
        for i, size in enumerate(size_attribute):
            if size is not None and str(size) != "1":
                self._create_multivalued_table(
                    f"{columns_name[i]}_{table_name}", table_name,
                    keys_name, keys_type, keys_length, keys_scale,
                    columns_name[i], columns_type[i],
                    columns_length[i], columns_scale[i],
                )

    # ------------------------------------------------------------------ #
    # Private helpers                                                      #
    # ------------------------------------------------------------------ #

    def _append_column(self, name, col_type, default_val, not_null,
                       has_comma=True):
        """Regular column definition – comma is caller-controlled."""
        self._append_column_core(name, col_type, default_val, not_null, None,
                                 has_comma)

    def _append_column_simple(self, name, col_type, has_comma):
        """Column with no default / not-null; comma is caller-controlled."""
        self._append_column_core(name, col_type, None, False, None, has_comma)

    def _append_column_prefixed(self, name, col_type, prefix, has_comma):
        """Column with a prefix (foreign-key naming convention)."""
        self._append_column_core(name, col_type, None, False, prefix, has_comma)

    def _append_column_core(self, name, col_type, default_val, not_null,
                             prefix, has_comma):
        sql = f"{name.strip()} {col_type.strip()}"
        if prefix is not None:
            sql = f"{prefix}_{sql}"
        if default_val is not None:
            sql += f" DEFAULT '{default_val}'"
        if not_null:
            sql += " NOT NULL"
        if has_comma:
            sql += ","
        self.append_sql(sql, 2)

    def _append_column_add(self, keyword, name, col_type, default_val,
                            not_null, prefix, has_comma):
        """Column inside ALTER TABLE … ADD COLUMN (last column ends with ';')."""
        sql = f"{name.strip()} {col_type.strip()}"
        if prefix is not None:
            sql = f"{prefix}_{sql}"
        if default_val is not None:
            sql += f" DEFAULT '{default_val}'"
        if not_null:
            sql += " NOT NULL"
        sql += "," if has_comma else ";"
        self.append_sql(f"{keyword} {sql}", 2)

    def _append_columns_with_comma(self, columns, types, length, scale, prefix):
        for i in range(len(columns)):
            mapped = OMTG2AstPostgisMapper.map_attribute_type(
                types[i], length[i], scale[i])
            self._append_column_prefixed(columns[i], mapped, prefix, True)

    def _append_columns(self, columns_name, columns_type, length, scale,
                         not_null_columns, default_columns, spatial_type,
                         size_columns, num_pks, has_domain):
        ast_type = _SPATIAL_TYPE_MAP.get(spatial_type, "")
        has_spatial_column = (
            spatial_type.lower() != "conventional" and ast_type != "")
        has_following_content = (
            has_spatial_column or num_pks > 0 or has_domain)

        last_column_index = -1
        for i in range(len(columns_name) - 1, -1, -1):
            if size_columns[i] is None or str(size_columns[i]) == "1":
                last_column_index = i
                break

        for i in range(len(columns_name)):
            if size_columns[i] is None or str(size_columns[i]) == "1":
                mapped = OMTG2AstPostgisMapper.map_attribute_type(
                    columns_type[i], length[i], scale[i])
                needs_comma = (i != last_column_index) or has_following_content
                self._append_column(
                    columns_name[i], mapped,
                    default_columns[i], not_null_columns[i], needs_comma)

        if has_spatial_column:
            self._append_column_simple(
                "geom", ast_type, num_pks > 0 or has_domain)

    def _append_check_constraints(self, domain_columns, columns_name, num_pks):
        for i, domain in enumerate(domain_columns):
            if domain is not None:
                vals = FormatSQL.to_string_with_token_separator(domain)
                check = (f"CONSTRAINT CHECK_{columns_name[i]} CHECK "
                         f"({columns_name[i]} IN ({vals}))")
                if num_pks > 0:
                    self.append_sql(f"{check},", 2)
                else:
                    self.append_sql(check, 2)

    def _create_multivalued_table(self, table_name, base_table,
                                    keys_name, keys_type, keys_length, keys_scale,
                                    mv_name, mv_type, mv_length, mv_scale):
        self.append_comment(f"Create multivalued table {table_name}")
        self.append_sql(f"CREATE TABLE {table_name} (")
        self._append_columns_with_comma(
            keys_name, keys_type, keys_length, keys_scale, base_table)
        mapped = OMTG2AstPostgisMapper.map_attribute_type(
            mv_type, mv_length, mv_scale)
        self._append_column_simple(mv_name, mapped, True)
        pk = FormatSQL.to_string(keys_name, base_table) + "," + mv_name
        self.append_sql(f"CONSTRAINT pk_{table_name} PRIMARY KEY ({pk}),", 2)
        self.append_sql(f"CONSTRAINT fk_{table_name}_ref_{base_table}", 2)
        self.append_sql(
            f"FOREIGN KEY ({FormatSQL.to_string(keys_name, base_table)})", 4)
        self.append_sql(
            f"REFERENCES {base_table}({FormatSQL.to_string(keys_name)})", 4)
        self.append_sql(");")
        self.append_sql("")


# ---------------------------------------------------------------------------
# 3. OnLine Constraints Writer
# ---------------------------------------------------------------------------

class AstPostgisOnLineConstraintsWriter(SQLWriter):
    """Writes trigger-based (dynamic / online) spatial constraints.

    Table names keep their original case (NOT lowercased).
    """

    # -- template processors --

    def _process_table_names(self, sql, a_table, b_table, b_keys):
        val_name = (FormatSQL.validate_length_name(a_table) + "_"
                    + FormatSQL.validate_length_name(b_table))
        sql = sql.replace("<VAL_TOP_REL_NAME>", val_name)
        sql = sql.replace("<B_TABLE_NAME>", b_table)
        sql = sql.replace("<A_TABLE_NAME>", a_table)
        sql = sql.replace(
            "<B_TABLE_KEYS>",
            FormatSQL.columns_to_string2(b_keys, ":NEW.", ""))
        return sql

    def _process_spatial_relation(self, sql, a_table, b_table, b_keys,
                                   spatial_relations):
        sql = self._process_table_names(sql, a_table, b_table, b_keys)
        sql = sql.replace(
            "<COMMENT>",
            f"-- Validate the topological relationship "
            f"between {a_table} and {b_table}")
        sql = sql.replace(
            "<SPATIAL_RELATION_MASK>",
            FormatSQL.to_string_mask(spatial_relations))
        sql = sql.replace(
            "<SPATIAL_RELATION>",
            FormatSQL.to_string(spatial_relations).lower())
        return sql

    def _process_near(self, sql, a_table, b_table, b_keys, distance, unit):
        sql = self._process_table_names(sql, a_table, b_table, b_keys)
        sql = sql.replace(
            "<COMMENT>",
            f"-- Validate the topological relationship NEAR "
            f"between {a_table} and {b_table}")
        sql = sql.replace("<DISTANCE>", distance)
        if "<UNIT>" in sql:
            sql = sql.replace("<UNIT>", unit)
        return sql

    def _process_distant(self, sql, a_table, b_table, b_keys, distance, unit):
        sql = self._process_table_names(sql, a_table, b_table, b_keys)
        sql = sql.replace(
            "<COMMENT>",
            f"-- Validate the topological relationship DISTANT "
            f"between {a_table} and {b_table}")
        sql = sql.replace("<DISTANCE>", distance)
        if "<UNIT>" in sql:
            sql = sql.replace("<UNIT>", unit)
        return sql

    # -- public API --

    def append_topological_relationship_constraint(self, a_table, b_table,
                                                    b_keys, spatial_relations):
        template = _read_template(
            "validate_topological_relationship_template.sql")
        for line in template.splitlines():
            line = self._process_spatial_relation(
                line, a_table, b_table, b_keys, spatial_relations)
            self.append_sql(line)

    def append_topological_relationship_near_constraint(
            self, a_table, b_table, b_keys, distance, unit):
        template = _read_template(
            "validate_topological_relationship_near_template.sql")
        for line in template.splitlines():
            line = self._process_near(
                line, a_table, b_table, b_keys, distance, unit)
            self.append_sql(line)

    def append_topological_relationship_distant_constraint(
            self, a_table, b_table, b_keys, distance, unit):
        template = _read_template(
            "validate_topological_relationship_distant_template.sql")
        for line in template.splitlines():
            line = self._process_distant(
                line, a_table, b_table, b_keys, distance, unit)
            self.append_sql(line)


# ---------------------------------------------------------------------------
# 4. OffLine Constraints Writer
# ---------------------------------------------------------------------------

class AstPostgisOffLineConstraintsWriter(SQLWriter):
    """Writes static / offline spatial constraints.

    Network constraint templates use lowercased table names and keys.
    """

    # -- template processors --

    def _process_spatial_aggregation(self, sql, whole_table, whole_keys,
                                      part_table, part_keys):
        sql = sql.replace(
            "<COMMENT>",
            f"-- Validate the spatial aggregation between the whole "
            f"{whole_table} and the part {part_table}")
        val_name = (FormatSQL.validate_length_name(whole_table) + "_"
                    + FormatSQL.validate_length_name(part_table))
        sql = sql.replace("<VAL_SPA_AGR_NAME>", val_name)
        sql = sql.replace("<WHOLE_TABLE_NAME>", whole_table)
        sql = sql.replace("<PART_TABLE_NAME>", part_table)
        sql = sql.replace(
            "<WHOLE_TABLE_KEYS>", FormatSQL.columns_to_string(whole_keys))
        sql = sql.replace(
            "<PART_TABLE_KEYS>", FormatSQL.columns_to_string(part_keys))
        return sql

    def _process_network_arc_node(self, sql, arc_table, arc_keys,
                                   node_table, node_keys):
        sql = sql.replace(
            "<COMMENT>",
            f"-- Validate the network between the {arc_table} and {node_table}")
        val_name = (FormatSQL.validate_length_name(arc_table) + "_"
                    + FormatSQL.validate_length_name(node_table)).lower()
        sql = sql.replace("<VAL_NETWOK_NAME>", val_name)
        sql = sql.replace("<ARC_TABLE_NAME>", arc_table.lower())
        sql = sql.replace("<NODE_TABLE_NAME>", node_table.lower())
        sql = sql.replace(
            "<ARC_TABLE_KEYS>", FormatSQL.columns_to_string(arc_keys))
        sql = sql.replace(
            "<NODE_TABLE_KEYS>", FormatSQL.columns_to_string(node_keys))
        return sql

    def _process_network_arc_arc(self, sql, arc_table, arc_keys):
        sql = sql.replace(
            "<COMMENT>",
            f"-- Validate the arc-arc network on {arc_table}")
        val_name = FormatSQL.validate_length_name(arc_table).lower()
        sql = sql.replace("<VAL_NETWOK_NAME>", val_name)
        sql = sql.replace("<ARC_TABLE_NAME>", arc_table.lower())
        sql = sql.replace(
            "<ARC_TABLE_KEYS>", FormatSQL.columns_to_string(arc_keys))
        return sql

    # -- public API --

    def append_spatial_aggregation_constraint(self, whole_table, whole_keys,
                                               part_table, part_keys):
        template = _read_template(
            "validate_spatial_aggregation_template.sql")
        for line in template.splitlines():
            line = self._process_spatial_aggregation(
                line, whole_table, whole_keys, part_table, part_keys)
            self.append_sql(line)

    def append_network_constraint(self, arc_table, arc_keys,
                                   node_table=None, node_keys=None):
        """Arc-node network when *node_table* is given, arc-arc otherwise."""
        if node_table is not None:
            template = _read_template(
                "validate_arc_node_network_template.sql")
            for line in template.splitlines():
                line = self._process_network_arc_node(
                    line, arc_table, arc_keys, node_table, node_keys)
                self.append_sql(line)
        else:
            template = _read_template(
                "validate_arc_arc_network_template.sql")
            for line in template.splitlines():
                line = self._process_network_arc_arc(
                    line, arc_table, arc_keys)
                self.append_sql(line)


# ---------------------------------------------------------------------------
# 5. SQL Generator
# ---------------------------------------------------------------------------

class AstPostgisSQLGenerator:
    """Coordinates DDL and constraint writers to produce SQL from OMTG classes
    and relationships.

    Key differences from Oracle / PostGIS generators:
      - createTable calls createSpatialIndex but NOT createSpatialClassConstraint
      - No createSpatialErrorTable, no createSaAuxTable
      - No mapUserRestriction
      - Generalization disjoint variants do NOT create disjoint constraints
    """

    def __init__(self, ddl, offline, online):
        self._ddl = ddl
        self._offline = offline
        self._online = online

    # ------------------------------------------------------------------ #
    # Private helpers                                                      #
    # ------------------------------------------------------------------ #

    def _create_fk_columns(self, rel, class_sec, class_main):
        self._ddl.append_alter_table_add_column(
            rel.name, class_main.name, class_sec.name,
            class_sec.keys_name, class_sec.keys_type,
            class_sec.keys_length, class_sec.keys_scale)

    def _create_fk_constraints(self, rel, class_sec, class_main):
        self._ddl.append_alter_table_add_fk_constraints(
            rel.name, class_main.name, class_sec.name,
            class_sec.keys_name)

    def _create_fk_constraints_nn(self, rel, class_m, class_n):
        self._ddl.append_alter_table_add_fk_constraints_mn(
            rel.name,
            f"{class_m.name}_{class_n.name}",
            class_m.name, class_m.keys_name,
            class_n.name, class_n.keys_name)

    def _create_spatial_index(self, omtg_class):
        self._ddl.append_create_spatial_index(omtg_class.name)

    def _create_topological_relationship_constraint(self, rel, class_a, class_b):
        if (len(rel.spatial_relation) == 1
                and rel.spatial_relation[0].lower() == "near"):
            self._online.append_topological_relationship_near_constraint(
                class_a.name, class_b.name, class_b.keys_name,
                rel.distance, rel.unit)
        elif (len(rel.spatial_relation) == 1
              and rel.spatial_relation[0].lower() == "distant"):
            self._online.append_topological_relationship_distant_constraint(
                class_a.name, class_b.name, class_b.keys_name,
                rel.distance, rel.unit)
        else:
            self._online.append_topological_relationship_constraint(
                class_a.name, class_b.name, class_b.keys_name,
                rel.spatial_relation)

    def _create_spatial_aggregation_constraint(self, rel, class_whole, class_part):
        self._offline.append_spatial_aggregation_constraint(
            class_whole.name, class_whole.keys_name,
            class_part.name, class_part.keys_name)

    def _create_network_constraint_arc_node(self, rel, arc, node):
        self._offline.append_network_constraint(
            arc.name, arc.keys_name, node.name, node.keys_name)

    def _create_network_constraint_arc_arc(self, rel, arc):
        self._offline.append_network_constraint(arc.name, arc.keys_name)

    # ------------------------------------------------------------------ #
    # Public API                                                           #
    # ------------------------------------------------------------------ #

    def create_table(self, omtg_class):
        self._ddl.append_create_table(
            omtg_class.name,
            omtg_class.attributes_name, omtg_class.attributes_type,
            omtg_class.attribute_length, omtg_class.attribute_scale,
            omtg_class.keys_name, omtg_class.attribute_not_nulls,
            omtg_class.attribute_default, omtg_class.type,
            omtg_class.attribute_domain, omtg_class.attribute_size,
            omtg_class.has_attribute_with_domain())

        self._ddl.create_multivalued_tables(
            omtg_class.name,
            omtg_class.attributes_name, omtg_class.attributes_type,
            omtg_class.attribute_length, omtg_class.attribute_scale,
            omtg_class.keys_name, omtg_class.keys_type,
            omtg_class.keys_length, omtg_class.keys_scale,
            omtg_class.attribute_size)

        if omtg_class.is_spatial() and not omtg_class.is_tesselation():
            self._create_spatial_index(omtg_class)

    def create_table_from_relationship(self, class_m, class_n):
        self._ddl.append_create_table_relationship(
            f"{class_m.name}_{class_n.name}",
            class_m.name, class_n.name,
            class_m.keys_name, class_m.keys_type,
            class_m.attribute_length, class_m.attribute_scale,
            class_n.keys_name, class_n.keys_type,
            class_n.attribute_length, class_n.attribute_scale)

    def map_class(self, omtg_class):
        self.create_table(omtg_class)

    # -- Conventional relationships --

    def map_relationship(self, rel, class_1a, class_1b,
                          class_1a_list, class_1b_list):
        if class_1a_list is not None and class_1b_list is not None:
            for ca in class_1a_list:
                for cb in class_1b_list:
                    self._create_fk_columns(rel, ca, cb)
                    self._create_fk_constraints(rel, ca, cb)
        elif class_1a_list is not None:
            for ca in class_1a_list:
                self._create_fk_columns(rel, ca, class_1b)
                self._create_fk_constraints(rel, ca, class_1b)
        elif class_1b_list is not None:
            for cb in class_1b_list:
                self._create_fk_columns(rel, class_1a, cb)
                self._create_fk_constraints(rel, class_1a, cb)

        if class_1a_list is None and class_1b_list is None:
            self._create_fk_columns(rel, class_1a, class_1b)
            self._create_fk_constraints(rel, class_1a, class_1b)

    def map_conventional_relationship_11(self, rel, class_1a, class_1b,
                                          list_1a, list_1b):
        self.map_relationship(rel, class_1a, class_1b, list_1a, list_1b)

    def map_conventional_relationship_1n(self, rel, class_1, class_n,
                                          list_1, list_n):
        self.map_relationship(rel, class_1, class_n, list_1, list_n)

    def map_conventional_relationship_n1(self, rel, class_n, class_1,
                                          list_n, list_1):
        self.map_relationship(rel, class_1, class_n, list_1, list_n)

    def map_conventional_relationship_mn(self, rel, class_m, class_n,
                                          list_m, list_n):
        if list_m is not None and list_n is not None:
            for ca in list_m:
                for cb in list_n:
                    self.create_table_from_relationship(ca, cb)
                    self._create_fk_constraints_nn(rel, ca, cb)
        elif list_m is not None:
            for ca in list_m:
                self.create_table_from_relationship(ca, class_n)
                self._create_fk_constraints_nn(rel, ca, class_n)
        elif list_n is not None:
            for cb in list_n:
                self.create_table_from_relationship(class_m, cb)
                self._create_fk_constraints_nn(rel, class_m, cb)

        if list_m is None and list_n is None:
            self.create_table_from_relationship(class_m, class_n)
            self._create_fk_constraints_nn(rel, class_m, class_n)

    # -- Topological relationships --

    def map_topological_relationship(self, rel, class_a, class_b,
                                      list_a, list_b):
        if list_a is not None and list_b is not None:
            for ca in list_a:
                for cb in list_b:
                    self._create_topological_relationship_constraint(
                        rel, ca, cb)
        elif list_a is not None:
            for ca in list_a:
                self._create_topological_relationship_constraint(
                    rel, ca, class_b)
        elif list_b is not None:
            for cb in list_b:
                self._create_topological_relationship_constraint(
                    rel, class_a, cb)

        if list_a is None and list_b is None:
            self._create_topological_relationship_constraint(
                rel, class_a, class_b)

    # -- Aggregation --

    def map_conventional_aggregation(self, rel, class_1, class_n,
                                      list_1, list_n):
        self.map_relationship(rel, class_1, class_n, list_1, list_n)

    def map_spatial_aggregation(self, rel, class_whole, class_part,
                                 list_whole, list_part):
        if list_whole is not None and list_part is not None:
            for cw in list_whole:
                for cp in list_part:
                    self._create_spatial_aggregation_constraint(rel, cw, cp)
        elif list_whole is not None:
            for cw in list_whole:
                self._create_spatial_aggregation_constraint(
                    rel, cw, class_part)
        elif list_part is not None:
            for cp in list_part:
                self._create_spatial_aggregation_constraint(
                    rel, class_whole, cp)

        if list_whole is None and list_part is None:
            self._create_spatial_aggregation_constraint(
                rel, class_whole, class_part)

    # -- Network --

    def map_network(self, rel, arc_class, node_class=None,
                     arc_list=None, node_list=None):
        if node_class is not None:
            self._create_network_constraint_arc_node(rel, arc_class, node_class)
        else:
            self._create_network_constraint_arc_arc(rel, arc_class)

    # -- Generalization --

    def map_generalization_total(self, rel, super_class, sub_classes):
        for sub in sub_classes:
            new_attrs = super_class.get_attributes_with_prefix(super_class.name)
            new_attrs.extend(sub.attributes)
            sub.attributes = new_attrs
            self.map_class(sub)

    def map_generalization_partial(self, rel, super_class, sub_classes):
        self.map_class(super_class)
        for sub in sub_classes:
            self.map_class(sub)
            self._create_fk_columns(rel, super_class, sub)
            self._create_fk_constraints(rel, super_class, sub)

    def map_conventional_generalization_total_disjoint(self, rel, super_class,
                                                        sub_classes):
        self.map_generalization_total(rel, super_class, sub_classes)

    def map_conventional_generalization_total_overlap(self, rel, super_class,
                                                       sub_classes):
        self.map_generalization_total(rel, super_class, sub_classes)

    def map_conventional_generalization_partial_disjoint(self, rel, super_class,
                                                          sub_classes):
        self.map_generalization_partial(rel, super_class, sub_classes)

    def map_conventional_generalization_partial_overlap(self, rel, super_class,
                                                         sub_classes):
        self.map_generalization_partial(rel, super_class, sub_classes)

    def map_conceptual_generalization_disjoint(self, rel, super_class,
                                                sub_classes):
        self.map_generalization_total(rel, super_class, sub_classes)

    def map_conceptual_generalization_overlap(self, rel, super_class,
                                               sub_classes):
        self.map_generalization_total(rel, super_class, sub_classes)

    def close(self):
        self._ddl.close()
        self._offline.close()
        self._online.close()


# ---------------------------------------------------------------------------
# 6. Orchestrator
# ---------------------------------------------------------------------------

class OMTG2AstPostgis:
    """Maps an OMTG schema to AST-PostGIS SQL.

    Usage from a route handler::

        ddl_sw   = StringIO()
        static_sw  = StringIO()   # offline / static constraints
        dynamic_sw = StringIO()   # online  / dynamic constraints

        mapper = OMTG2AstPostgis(omtg_schema, ddl_sw, static_sw, dynamic_sw)
        mapper.map_omtg_schema()

        # AstPostGIS ZIP: static content is appended to dynamic, then zipped
        # as two files (ddl + combined constraints named
        # "omtg-dynamic-constraints.sql").
        combined_constraints = dynamic_sw.getvalue() + static_sw.getvalue()
    """

    def __init__(self, omtg_schema, ddl_writer, static_writer, dynamic_writer):
        self._schema = omtg_schema
        self._generator = AstPostgisSQLGenerator(
            AstPostgisDDLWriter(ddl_writer),
            AstPostgisOffLineConstraintsWriter(static_writer),
            AstPostgisOnLineConstraintsWriter(dynamic_writer),
        )

    def map_omtg_schema(self):
        schema = self._schema
        gen = self._generator

        # 1. Map all classes that are NOT part of a generalization
        for omtg_class in schema.get_classes_not_in_generalization():
            gen.map_class(omtg_class)

        # 2. Map generalization relationships
        for rel in schema.get_relationships():
            if rel.type_equals("conventional-generalization"):
                super_class = schema.get_class(rel.get_class1())
                sub_classes = schema.get_sub_classes(rel)

                if rel.is_total():
                    if rel.is_disjoint():
                        gen.map_conventional_generalization_total_disjoint(
                            rel, super_class, sub_classes)
                    else:
                        gen.map_conventional_generalization_total_overlap(
                            rel, super_class, sub_classes)
                else:
                    if rel.is_disjoint():
                        gen.map_conventional_generalization_partial_disjoint(
                            rel, super_class, sub_classes)
                    else:
                        gen.map_conventional_generalization_partial_overlap(
                            rel, super_class, sub_classes)

            elif rel.type_equals("conceptual-generalization"):
                super_class = schema.get_class(rel.get_class1())
                sub_classes = schema.get_sub_classes(rel)

                if rel.is_disjoint():
                    gen.map_conceptual_generalization_disjoint(
                        rel, super_class, sub_classes)
                else:
                    gen.map_conceptual_generalization_overlap(
                        rel, super_class, sub_classes)

        # 3. Map all other relationships
        super_classes = schema.get_super_classes_of_total_generalization()

        for rel in schema.get_relationships_without_generalization():
            class_a = schema.get_class(rel.get_class1())
            class_b = schema.get_class(rel.get_class2())
            is_tess = (class_a.is_tesselation() or class_b.is_tesselation())

            list_a = (schema.get_sub_classes(class_a)
                      if class_a in super_classes else None)
            list_b = (schema.get_sub_classes(class_b)
                      if class_b in super_classes else None)

            if rel.type_equals("conventional-relationship"):
                if rel.cardinality_is_equal(OMTGCardinality.ONE_TO_ONE):
                    gen.map_conventional_relationship_11(
                        rel, class_a, class_b, list_a, list_b)
                elif rel.cardinality_is_equal(OMTGCardinality.ONE_TO_MANY):
                    gen.map_conventional_relationship_1n(
                        rel, class_a, class_b, list_a, list_b)
                elif rel.cardinality_is_equal(OMTGCardinality.MANY_TO_ONE):
                    gen.map_conventional_relationship_n1(
                        rel, class_a, class_b, list_a, list_b)
                else:
                    gen.map_conventional_relationship_mn(
                        rel, class_a, class_b, list_a, list_b)

            elif rel.type_equals("topological-relationship") and not is_tess:
                gen.map_topological_relationship(
                    rel, class_a, class_b, list_a, list_b)

            elif rel.type_equals("conventional-aggregation"):
                gen.map_conventional_aggregation(
                    rel, class_a, class_b, list_a, list_b)

            elif rel.type_equals("spatial-aggregation") and not is_tess:
                gen.map_spatial_aggregation(
                    rel, class_a, class_b, list_a, list_b)

            elif rel.type_equals("network"):
                if class_a.type == class_b.type:
                    gen.map_network(rel, class_a, arc_list=list_a)
                elif class_b.type.lower() == "node":
                    gen.map_network(
                        rel, class_a, class_b, list_a, list_b)
                else:
                    gen.map_network(
                        rel, class_b, class_a, list_b, list_a)

        gen.close()
