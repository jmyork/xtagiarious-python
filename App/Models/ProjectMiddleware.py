from Utils.UuidMixin import UUIDMixin
from Utils.EnablingMixin import EnablingMixin
from Utils.TimeStampMixins import TimestampMixin
from  Utils.bootstrap import db
from Utils.ImportUtils.BaseDBImports import Column,DECIMAL,String,Float,JSON

class ProjectMiddleware(db.Model,EnablingMixin,TimestampMixin,UUIDMixin):
    __tablename__ = "project_middleware"
    name=Column(String(250),nullable=False,unique=True)
    script=Column(JSON,nullable=False,default=[])