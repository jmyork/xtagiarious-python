import enum
from Utils.UuidMixin import UUIDMixin
from Utils.EnablingMixin import EnablingMixin
from Utils.TimeStampMixins import TimestampMixin
from Utils.bootstrap import db
from Utils.ImportUtils.BaseDBImports import Column, String, ForeignKey

class ProjectRouteMiddleWare(db.Model, EnablingMixin, TimestampMixin, UUIDMixin):
    __tablename__ = "project_route_middleware"
    
    project_route_id = Column(String(250), ForeignKey('project_route.id_',ondelete="CASCADE"), nullable=False)
    project_middleware_id=Column(String(250),ForeignKey("project_middleware.id_",ondelete="CASCADE"),nullable=False)
    
    