class OMTGAttribute:
    """
    Represents an attribute in an OMT-G class.
    """
    
    def __init__(self, name, attr_type):
        self.name = name
        self.type = attr_type
        self.is_key = False
        self.is_not_null = False
        self.length = None
        self.scale = None
        self.default = None
        self.size = None
        self.domain = None
        
    def set_is_key(self, is_key=True):
        self.is_key = is_key
        
    def set_is_not_null(self, is_not_null=True):
        self.is_not_null = is_not_null
        
    def set_length(self, length):
        self.length = length
        
    def set_scale(self, scale):
        self.scale = scale
        
    def set_default(self, default):
        self.default = default
        
    def set_size(self, size):
        self.size = size
        
    def set_domain(self, domain):
        self.domain = domain
        
    def has_domain(self):
        return self.domain is not None
        
    def clone(self):
        """Create a copy of this attribute"""
        attr = OMTGAttribute(self.name, self.type)
        attr.is_key = self.is_key
        attr.is_not_null = self.is_not_null
        attr.length = self.length
        attr.scale = self.scale
        attr.default = self.default
        attr.size = self.size
        attr.domain = self.domain.copy() if self.domain else None
        return attr 