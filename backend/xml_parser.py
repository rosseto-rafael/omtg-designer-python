import xml.etree.ElementTree as ET

from omtg_model import (
    OMTGAttribute, OMTGCardinality, OMTGClass, OMTGSchema,
    OMTGConventionalRelationship, OMTGTopologicalRelationship,
    OMTGConventionalAggregation, OMTGSpatialAggregation,
    OMTGNetwork, OMTGUserRestriction,
    OMTGConventionalGeneralization, OMTGConceptualGeneralization,
)


def _get_child_text_trim(element, tag):
    child = element.find(tag)
    if child is not None and child.text is not None:
        return child.text.strip()
    return None


def _parse_attribute(attr_elem):
    name = _get_child_text_trim(attr_elem, "name")
    type_ = _get_child_text_trim(attr_elem, "type")
    attr = OMTGAttribute(name, type_)

    key = _get_child_text_trim(attr_elem, "key")
    if key is not None:
        attr.set_key(key.lower() == "true")

    length = _get_child_text_trim(attr_elem, "length")
    if length is not None:
        attr.set_length(length)

    scale = _get_child_text_trim(attr_elem, "scale")
    if scale is not None:
        attr.set_scale(scale)

    not_null = _get_child_text_trim(attr_elem, "not-null")
    if not_null is not None:
        attr.set_not_null(not_null.lower() == "true")

    default = _get_child_text_trim(attr_elem, "default")
    if default is not None:
        attr.set_default(default)

    size = _get_child_text_trim(attr_elem, "size")
    if size is not None:
        attr.set_size(size)

    domain_elem = attr_elem.find("domain")
    if domain_elem is not None:
        domain = []
        for value_elem in domain_elem.findall("value"):
            if value_elem.text is not None:
                domain.append(value_elem.text.strip())
        attr.set_domain(domain)

    return attr


def _parse_class(class_elem):
    name = _get_child_text_trim(class_elem, "name")
    type_ = _get_child_text_trim(class_elem, "type")

    attributes = []
    attrs_elem = class_elem.find("attributes")
    if attrs_elem is not None:
        for attr_elem in attrs_elem.findall("attribute"):
            attributes.append(_parse_attribute(attr_elem))

    return OMTGClass(name, type_, attributes)


def _parse_cardinality(card_elem):
    min_val = _get_child_text_trim(card_elem, "min")
    max_val = _get_child_text_trim(card_elem, "max")
    return OMTGCardinality(min_val, max_val)


def _parse_conventional(rel_elem):
    rel_name = _get_child_text_trim(rel_elem, "name")
    class1 = _get_child_text_trim(rel_elem, "class1")
    class2 = _get_child_text_trim(rel_elem, "class2")

    card1_elem = rel_elem.find("cardinality1")
    card2_elem = rel_elem.find("cardinality2")
    cardinality1 = _parse_cardinality(card1_elem)
    cardinality2 = _parse_cardinality(card2_elem)

    return OMTGConventionalRelationship(rel_name, class1, class2, cardinality1, cardinality2)


def _parse_topological(rel_elem):
    class1 = _get_child_text_trim(rel_elem, "class1")
    class2 = _get_child_text_trim(rel_elem, "class2")

    spatial_relation = []
    distance = None
    unit = None

    sr_container = rel_elem.find("spatial-relations")
    if sr_container is not None:
        for sr_elem in sr_container.findall("spatial-relation"):
            if sr_elem.text is not None:
                spatial_relation.append(sr_elem.text.strip())
        dist_text = _get_child_text_trim(sr_container, "distance")
        if dist_text is not None and dist_text != "":
            distance = dist_text
        unit_text = _get_child_text_trim(sr_container, "unit")
        if unit_text is not None and unit_text != "":
            unit = unit_text

    card1_elem = rel_elem.find("cardinality1")
    card2_elem = rel_elem.find("cardinality2")
    cardinality1 = _parse_cardinality(card1_elem) if card1_elem is not None else None
    cardinality2 = _parse_cardinality(card2_elem) if card2_elem is not None else None

    return OMTGTopologicalRelationship(spatial_relation, class1, class2, distance, unit,
                                       cardinality1, cardinality2)


def _parse_conventional_aggregation(rel_elem):
    class1 = _get_child_text_trim(rel_elem, "class1")
    class2 = _get_child_text_trim(rel_elem, "class2")
    return OMTGConventionalAggregation(class1, class2)


def _parse_spatial_aggregation(rel_elem):
    class1 = _get_child_text_trim(rel_elem, "class1")
    class2 = _get_child_text_trim(rel_elem, "class2")
    return OMTGSpatialAggregation(class1, class2)


def _parse_network(rel_elem):
    net_name = _get_child_text_trim(rel_elem, "name")
    class1 = _get_child_text_trim(rel_elem, "class1")
    class2 = _get_child_text_trim(rel_elem, "class2")
    return OMTGNetwork(net_name, class1, class2)


def _parse_subclasses(rel_elem):
    subclasses = []
    sub_elem = rel_elem.find("subclasses")
    if sub_elem is not None:
        for cls_elem in sub_elem.findall("subclass"):
            if cls_elem.text is not None:
                subclasses.append(cls_elem.text.strip())
    return subclasses


def _parse_generalization(rel_elem):
    completeness = _get_child_text_trim(rel_elem, "participation")
    disjointness = _get_child_text_trim(rel_elem, "disjointness")
    super_class = _get_child_text_trim(rel_elem, "superclass")
    subclasses = _parse_subclasses(rel_elem)
    return OMTGConventionalGeneralization(completeness, disjointness, super_class, subclasses)


def _parse_conceptual_generalization(rel_elem):
    scale_shape = _get_child_text_trim(rel_elem, "scale-shape")
    disjointness = _get_child_text_trim(rel_elem, "disjointness")
    super_class = _get_child_text_trim(rel_elem, "superclass")
    subclasses = _parse_subclasses(rel_elem)
    return OMTGConceptualGeneralization(scale_shape, disjointness, super_class, subclasses)


def _parse_user_restriction(rel_elem):
    class1 = _get_child_text_trim(rel_elem, "class1")
    class2 = _get_child_text_trim(rel_elem, "class2")

    spatial_relation = []
    distance = None
    unit = None

    sr_container = rel_elem.find("spatial-relations")
    if sr_container is not None:
        for sr_elem in sr_container.findall("spatial-relation"):
            if sr_elem.text is not None:
                spatial_relation.append(sr_elem.text.strip())
        dist_text = _get_child_text_trim(sr_container, "distance")
        if dist_text is not None and dist_text != "":
            distance = dist_text
        unit_text = _get_child_text_trim(sr_container, "unit")
        if unit_text is not None and unit_text != "":
            unit = unit_text

    can_occur_text = _get_child_text_trim(rel_elem, "can-occur")
    spatial_relation_can_occur = True
    if can_occur_text is not None:
        spatial_relation_can_occur = can_occur_text.lower() == "true"

    return OMTGUserRestriction(spatial_relation, class1, class2, distance, unit,
                               spatial_relation_can_occur)


_RELATIONSHIP_PARSERS = {
    "conventional": _parse_conventional,
    "topological": _parse_topological,
    "conventional-aggregation": _parse_conventional_aggregation,
    "spatial-aggregation": _parse_spatial_aggregation,
    "network": _parse_network,
    "generalization": _parse_generalization,
    "conceptual-generalization": _parse_conceptual_generalization,
    "user-restriction": _parse_user_restriction,
}


def parse_xml(xml_string):
    root = ET.fromstring(xml_string)
    schema = OMTGSchema()

    classes_elem = root.find("classes")
    if classes_elem is not None:
        for class_elem in classes_elem.findall("class"):
            omtg_class = _parse_class(class_elem)
            schema.get_classes()[omtg_class.get_name()] = omtg_class

    rels_elem = root.find("relationships")
    if rels_elem is not None:
        for rel_elem in rels_elem:
            parser = _RELATIONSHIP_PARSERS.get(rel_elem.tag)
            if parser is not None:
                rel = parser(rel_elem)
                schema.get_relationships_dict()[rel.get_name()] = rel

    return schema


def validate_xml(xsd_path, xml_string):
    from lxml import etree

    with open(xsd_path, "rb") as f:
        schema_doc = etree.parse(f)
    xml_schema = etree.XMLSchema(schema_doc)

    if isinstance(xml_string, str):
        xml_string = xml_string.encode("utf-8")
    xml_doc = etree.fromstring(xml_string)
    return xml_schema.validate(xml_doc)
