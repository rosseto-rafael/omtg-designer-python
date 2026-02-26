import copy
from abc import ABC
from hashmap import hashmap_values


class OMTGAttribute:

    def __init__(self, name, type):
        self.name = name
        self.type = type
        self.length = None
        self.scale = None
        self.defaultt = None
        self.size = None
        self.isKey = False
        self.isNotNull = False
        self.domain = None

    def get_name(self):
        return self.name

    def set_name(self, name):
        self.name = name

    def get_type(self):
        return self.type

    def set_type(self, type):
        self.type = type

    def get_length(self):
        return self.length

    def set_length(self, length):
        self.length = length

    def get_scale(self):
        return self.scale

    def set_scale(self, scale):
        self.scale = scale

    def get_default(self):
        return self.defaultt

    def set_default(self, defaultt):
        self.defaultt = defaultt

    def get_size(self):
        return self.size

    def set_size(self, size):
        self.size = size

    def is_key(self):
        return self.isKey

    def set_key(self, isKey):
        self.isKey = isKey

    def is_not_null(self):
        return self.isNotNull

    def set_not_null(self, isNotNull):
        self.isNotNull = isNotNull

    def get_domain(self):
        return self.domain

    def set_domain(self, domain):
        self.domain = domain

    def clone(self):
        return copy.deepcopy(self)


class OMTGCardinality:

    ONE_TO_ONE = "(1,1)"
    ONE_TO_MANY = "(1,*)"
    MANY_TO_ONE = "(*,1)"
    MANY_TO_MANY = "(*,*)"
    PARTIAL = 0
    TOTAL = 1

    def __init__(self, min, max):
        self.min = min
        self.max = max
        self.participation = OMTGCardinality.PARTIAL if min == "0" else OMTGCardinality.TOTAL

    def get_min(self):
        return self.min

    def get_max(self):
        return self.max

    def get_participation(self):
        return self.participation

    def is_equal(self, card):
        return self.min == card.get_min() and self.max == card.get_max()

    def __str__(self):
        return "(" + self.min + "," + self.max + ")"


class OMTGClass:

    PLANAR_SUBDIVISION = "planar-subdivision"
    ISOLINES = "isolines"
    TESSELATION = "tesselation"
    TIN = "TIN"

    def __init__(self, name, type, attributes):
        self.name = name
        self.type = type
        self.attributes = attributes if attributes is not None else []
        self.relationships = []
        self.generalization = None
        self.is_super_class = False

    def get_name(self):
        return self.name

    getName = get_name

    def get_type(self):
        return self.type

    getType = get_type

    def get_attributes(self):
        return self.attributes

    getAttributes = get_attributes

    def set_attributes(self, attributes):
        self.attributes = attributes

    setAttributes = set_attributes

    def get_attributes_name(self):
        return [attr.get_name() for attr in self.attributes]

    getAttributesName = get_attributes_name

    @property
    def attributes_name(self):
        return self.get_attributes_name()

    def get_attributes_type(self):
        return [attr.get_type() for attr in self.attributes]

    getAttributesType = get_attributes_type

    @property
    def attributes_type(self):
        return self.get_attributes_type()

    def get_keys_name(self):
        return [attr.get_name() for attr in self.attributes if attr.is_key()]

    getKeysName = get_keys_name

    @property
    def keys_name(self):
        return self.get_keys_name()

    def get_keys_type(self):
        return [attr.get_type() for attr in self.attributes if attr.is_key()]

    getKeysType = get_keys_type

    @property
    def keys_type(self):
        return self.get_keys_type()

    def get_keys_length(self):
        return [attr.get_length() for attr in self.attributes if attr.is_key()]

    getKeysLength = get_keys_length

    @property
    def keys_length(self):
        return self.get_keys_length()

    def get_keys_scale(self):
        return [attr.get_scale() for attr in self.attributes if attr.is_key()]

    getKeysScale = get_keys_scale

    @property
    def keys_scale(self):
        return self.get_keys_scale()

    def get_attribute_length(self):
        return [attr.get_length() for attr in self.attributes]

    getAttributeLength = get_attribute_length

    @property
    def attribute_length(self):
        return self.get_attribute_length()

    def get_attribute_scale(self):
        return [attr.get_scale() for attr in self.attributes]

    getAttributeScale = get_attribute_scale

    @property
    def attribute_scale(self):
        return self.get_attribute_scale()

    def get_attribute_not_nulls(self):
        return [attr.is_not_null() for attr in self.attributes]

    getAttributeNotNulls = get_attribute_not_nulls

    @property
    def attribute_not_nulls(self):
        return self.get_attribute_not_nulls()

    def get_attribute_default(self):
        return [attr.get_default() for attr in self.attributes]

    getAttributeDefault = get_attribute_default

    @property
    def attribute_default(self):
        return self.get_attribute_default()

    def get_attribute_size(self):
        return [attr.get_size() for attr in self.attributes]

    getAttributeSize = get_attribute_size

    @property
    def attribute_size(self):
        return self.get_attribute_size()

    def get_attribute_domain(self):
        return [attr.get_domain() for attr in self.attributes]

    getAttributeDomain = get_attribute_domain

    @property
    def attribute_domain(self):
        return self.get_attribute_domain()

    def has_attribute_with_domain(self):
        for attr in self.attributes:
            if attr.get_domain() is not None:
                return True
        return False

    hasAttributeWithDomain = has_attribute_with_domain

    def get_attributes_with_prefix(self, prefix):
        prefixed = []
        for attr in self.attributes:
            cloned = attr.clone()
            cloned.set_name(prefix + "_" + attr.get_name())
            prefixed.append(cloned)
        return prefixed

    getAttributesWithPrefix = get_attributes_with_prefix

    def is_spatial(self):
        return self.type != "conventional"

    isSpatial = is_spatial

    def is_planar_subdivision(self):
        return self.type == OMTGClass.PLANAR_SUBDIVISION

    isPlanarSubdivision = is_planar_subdivision

    def is_isoline(self):
        return self.type == OMTGClass.ISOLINES

    isIsoline = is_isoline

    def is_tesselation(self):
        return self.type == OMTGClass.TESSELATION

    isTesselation = is_tesselation

    def is_tin(self):
        return self.type == OMTGClass.TIN

    isTIN = is_tin

    def type_equals(self, type):
        return self.type == type

    def get_relationships(self):
        return self.relationships

    def set_relationships(self, relationships):
        self.relationships = relationships

    def get_generalization(self):
        return self.generalization

    def set_generalization(self, generalization):
        self.generalization = generalization

    def get_is_super_class(self):
        return self.is_super_class

    def set_is_super_class(self, is_super_class):
        self.is_super_class = is_super_class


class OMTGRelationship(ABC):

    def __init__(self, name, type, class1, class2):
        self.name = name
        self.type = type
        self.class1 = class1
        self.class2 = class2

    def get_name(self):
        return self.name

    getName = get_name

    def get_type(self):
        return self.type

    def get_class1(self):
        return self.class1

    getClass1 = get_class1

    def get_class2(self):
        return self.class2

    getClass2 = get_class2

    def type_equals(self, type):
        return self.type == type

    typeEquals = type_equals


class OMTGConventionalRelationship(OMTGRelationship):

    def __init__(self, rel_name, class1, class2, cardinality1, cardinality2):
        name = "conventional-relationship-" + class1 + "-" + rel_name + "-" + class2
        super().__init__(name, "conventional-relationship", class1, class2)
        self.cardinality1 = cardinality1
        self.cardinality2 = cardinality2

    def get_cardinality1(self):
        return self.cardinality1

    def get_cardinality2(self):
        return self.cardinality2

    def get_cardinality(self):
        return "(" + self.cardinality1.get_max() + "," + self.cardinality2.get_max() + ")"

    def cardinality_is_equal(self, card_str):
        return self.get_cardinality() == card_str

    cardinalityIsEqual = cardinality_is_equal
    cardinality_equals = cardinality_is_equal


def _list_to_string(lst):
    return "[" + ", ".join(lst) + "]"


class OMTGTopologicalRelationship(OMTGRelationship):

    def __init__(self, spatial_relation, class1, class2, distance=None, unit=None,
                 cardinality1=None, cardinality2=None):
        name = "topological-relationship-" + _list_to_string(spatial_relation) + "-" + class1 + "-" + class2
        super().__init__(name, "topological-relationship", class1, class2)
        self.spatial_relation = spatial_relation
        self.distance = distance
        self.unit = unit
        self.cardinality1 = cardinality1
        self.cardinality2 = cardinality2

    def get_spatial_relation(self):
        return self.spatial_relation

    getSpatialRelation = get_spatial_relation

    def get_distance(self):
        return self.distance

    getDistance = get_distance

    def get_unit(self):
        return self.unit

    getUnit = get_unit

    def get_cardinality1(self):
        return self.cardinality1

    def get_cardinality2(self):
        return self.cardinality2


class OMTGConventionalAggregation(OMTGRelationship):

    def __init__(self, class1, class2):
        name = "conventional-aggregation-" + class1 + "-" + class2
        super().__init__(name, "conventional-aggregation", class1, class2)
        self.cardinality1 = OMTGCardinality("1", "1")
        self.cardinality2 = OMTGCardinality("n", "n")

    def get_cardinality1(self):
        return self.cardinality1

    def get_cardinality2(self):
        return self.cardinality2


class OMTGSpatialAggregation(OMTGRelationship):

    def __init__(self, class1, class2):
        name = "spatial-aggregation-" + class1 + "-" + class2
        super().__init__(name, "spatial-aggregation", class1, class2)
        self.cardinality1 = OMTGCardinality("1", "1")
        self.cardinality2 = OMTGCardinality("n", "n")

    def get_cardinality1(self):
        return self.cardinality1

    def get_cardinality2(self):
        return self.cardinality2


class OMTGNetwork(OMTGRelationship):

    def __init__(self, net_name, class1, class2):
        name = "network-" + net_name + "-" + class1 + "-" + class2
        super().__init__(name, "network", class1, class2)


class OMTGUserRestriction(OMTGRelationship):

    def __init__(self, spatial_relation, class1, class2, distance=None, unit=None,
                 spatial_relation_can_occur=True):
        name = class1 + "-" + _list_to_string(spatial_relation) + "-" + class2
        super().__init__(name, "user-restriction", class1, class2)
        self.spatial_relation = spatial_relation
        self.distance = distance
        self.unit = unit
        self.spatial_relation_can_occur = spatial_relation_can_occur

    def get_spatial_relation(self):
        return self.spatial_relation

    getSpatialRelation = get_spatial_relation

    def get_distance(self):
        return self.distance

    getDistance = get_distance

    def get_unit(self):
        return self.unit

    getUnit = get_unit

    def get_spatial_relation_can_occur(self):
        return self.spatial_relation_can_occur

    isSpatialRelationCanOccur = get_spatial_relation_can_occur


class OMTGGeneralization(OMTGRelationship):

    def __init__(self, disjointness, type, super_class, subclasses):
        name = "generalization-" + super_class
        super().__init__(name, type, super_class, None)
        self.super_class = super_class
        self.disjointness = disjointness
        self.subclasses = subclasses

    def get_super_class(self):
        return self.super_class

    getSuperClass = get_super_class

    def get_disjointness(self):
        return self.disjointness

    def get_subclasses(self):
        return self.subclasses

    getSubclasses = get_subclasses

    def is_disjoint(self):
        return self.disjointness == "disjoint"

    isDisjoint = is_disjoint


class OMTGConventionalGeneralization(OMTGGeneralization):

    def __init__(self, completeness, disjointness, super_class, subclasses):
        super().__init__(disjointness, "conventional-generalization", super_class, subclasses)
        self.completeness = completeness

    def get_completeness(self):
        return self.completeness

    def is_total(self):
        return self.completeness == "total"

    isTotal = is_total

    def is_partial(self):
        return self.completeness == "partial"

    isPartial = is_partial


class OMTGConceptualGeneralization(OMTGGeneralization):

    def __init__(self, scale_shape, disjointness, super_class, subclasses):
        super().__init__(disjointness, "conceptual-generalization", super_class, subclasses)
        self.scale_shape = scale_shape

    def get_scale_shape(self):
        return self.scale_shape


class OMTGSchema:

    def __init__(self):
        self.classes = {}
        self.relationships = {}

    def get_classes(self):
        return self.classes

    def set_classes(self, classes):
        self.classes = classes

    def get_class(self, name):
        return self.classes.get(name)

    getClass = get_class

    def get_relationships_dict(self):
        return self.relationships

    def set_relationships(self, relationships):
        self.relationships = relationships

    def get_classes_not_in_generalization(self):
        in_gen = set()
        for rel in self.relationships.values():
            if isinstance(rel, OMTGGeneralization):
                in_gen.add(rel.get_super_class())
                for sub in rel.get_subclasses():
                    in_gen.add(sub)
        result = []
        for cls in hashmap_values(self.classes):
            if cls.get_name() not in in_gen:
                result.append(cls)
        return result

    getClassesNotInGeneralization = get_classes_not_in_generalization

    def get_classes_in_generalization(self):
        in_gen = set()
        for rel in self.relationships.values():
            if isinstance(rel, OMTGGeneralization):
                in_gen.add(rel.get_super_class())
                for sub in rel.get_subclasses():
                    in_gen.add(sub)
        result = []
        for cls in hashmap_values(self.classes):
            if cls.get_name() in in_gen:
                result.append(cls)
        return result

    def get_super_classes(self):
        result = []
        for rel in hashmap_values(self.relationships):
            if isinstance(rel, OMTGGeneralization):
                super_name = rel.get_super_class()
                if super_name in self.classes:
                    result.append(self.classes[super_name])
        return result

    def get_super_classes_of_total_generalization(self):
        result = []
        for rel in hashmap_values(self.relationships):
            if rel.type_equals("conventional-generalization"):
                if rel.is_total():
                    super_name = rel.get_super_class()
                    if super_name in self.classes:
                        result.append(self.classes[super_name])
                if rel.type_equals("conceptual-generalization"):
                    super_name = rel.get_super_class()
                    if super_name in self.classes:
                        result.append(self.classes[super_name])
        return result

    getSuperClassesOfTotalGeneralization = get_super_classes_of_total_generalization

    def get_sub_classes(self, arg):
        if isinstance(arg, OMTGGeneralization):
            result = []
            for sub_name in arg.get_subclasses():
                if sub_name in self.classes:
                    result.append(self.classes[sub_name])
            return result
        elif isinstance(arg, OMTGClass):
            for rel in hashmap_values(self.relationships):
                if isinstance(rel, OMTGGeneralization):
                    if rel.get_super_class() == arg.get_name():
                        return self.get_sub_classes(rel)
            return []
        elif isinstance(arg, str):
            for rel in hashmap_values(self.relationships):
                if isinstance(rel, OMTGGeneralization):
                    if rel.get_super_class() == arg:
                        return self.get_sub_classes(rel)
            return []
        return []

    getSubClasses = get_sub_classes
    get_sub_classes_from_generalization = get_sub_classes

    def get_relationships(self):
        return hashmap_values(self.relationships)

    getRelationships = get_relationships

    def get_relationships_without_generalization(self):
        result = []
        for rel in hashmap_values(self.relationships):
            if (not rel.type_equals("conventional-generalization")
                    and not rel.type_equals("conceptual-generalization")):
                result.append(rel)
        return result

    getRelationshipsWithoutGeneralization = get_relationships_without_generalization
