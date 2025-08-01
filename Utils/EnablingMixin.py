from datetime import datetime
from Utils.ImportUtils.BaseDBImports import Column,DateTime,Boolean
class EnablingMixin:
    enabled = Column(Boolean, default=True,nullable=False)