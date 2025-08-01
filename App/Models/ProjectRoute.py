import enum
from Utils.UuidMixin import UUIDMixin
from Utils.EnablingMixin import EnablingMixin
from Utils.TimeStampMixins import TimestampMixin
from Utils.bootstrap import db
from Utils.ImportUtils.BaseDBImports import Column, String, ForeignKey,JSON,sqlEnum,Boolean

class ProjectRoute(db.Model, EnablingMixin, TimestampMixin, UUIDMixin):
    __tablename__ = "project_route"
    name=Column(String(250),nullable=False)
    description = Column(String(250),nullable=True)

    # somente para casos de inserts
    table=Column(String(32),ForeignKey("project_table.id_",ondelete="CASCADE"),nullable=True,default=None)
    # table excluded fields
    excluded_fields=Column(JSON,nullable=True,default=None) 
    prefix=Column(String(255),nullable=False)
    protected=Column(Boolean,nullable=False,default=False)
    
    #action enum 
    class ActionEnum(enum.Enum):
        POST="POST"
        GET="GET"
        UPDATE="PUT" 
        DELETE="DELETE"
        
    action=Column(sqlEnum(ActionEnum),default=ActionEnum.GET)

    user_project_id = Column(String(250), ForeignKey('user_project.id_',ondelete="CASCADE"), nullable=False)
    