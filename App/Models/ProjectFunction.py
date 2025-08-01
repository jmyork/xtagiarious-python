from Utils.UuidMixin import UUIDMixin
from Utils.EnablingMixin import EnablingMixin
from Utils.TimeStampMixins import TimestampMixin
from  Utils.bootstrap import db
from Utils.ImportUtils.BaseDBImports import Column,DECIMAL,String,Float

class ProjectFunction(db.Model,EnablingMixin,TimestampMixin,UUIDMixin):
    __tablename__ = "project_function"