from app.models.omtg.attribute import OMTGAttribute
from app.models.omtg.cardinality import OMTGCardinality
from app.models.omtg.class_model import OMTGClass
from app.models.omtg.schema import OMTGSchema
from app.models.omtg.relationship import OMTGRelationship
from app.models.omtg.conventional_relationship import OMTGConventionalRelationship
from app.models.omtg.generalization import (
    OMTGGeneralization, 
    OMTGConventionalGeneralization,
    OMTGConceptualGeneralization
)
from app.models.omtg.topological_relationship import OMTGTopologicalRelationship
from app.models.omtg.aggregation import OMTGConventionalAggregation, OMTGSpatialAggregation
from app.models.omtg.network import OMTGNetwork
from app.models.omtg.user_restriction import OMTGUserRestriction

__all__ = [
    'OMTGAttribute',
    'OMTGCardinality',
    'OMTGClass',
    'OMTGSchema',
    'OMTGRelationship',
    'OMTGConventionalRelationship',
    'OMTGGeneralization',
    'OMTGConventionalGeneralization',
    'OMTGConceptualGeneralization',
    'OMTGTopologicalRelationship',
    'OMTGConventionalAggregation',
    'OMTGSpatialAggregation',
    'OMTGNetwork',
    'OMTGUserRestriction',
] 