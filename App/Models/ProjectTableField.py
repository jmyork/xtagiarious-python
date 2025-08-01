import enum
from Utils.UuidMixin import UUIDMixin
from Utils.EnablingMixin import EnablingMixin
from Utils.TimeStampMixins import TimestampMixin
from Utils.bootstrap import db
from Utils.ImportUtils.BaseDBImports import Column, DECIMAL, String, Float, ForeignKey,JSON,Text,Boolean,Integer,sqlEnum,UniqueConstraint,relationship


class AvailableTypes(enum.Enum):
        INTEGER = "integer"
        DECIMAL = "decimal"
        FLOAT = "float"
        STRING = "string"
        TEXT = "text"
        BOOLEAN = "boolean"
        UUID = "uuid"
        ENUM = "enum"
        EMAIL = "email"
        USERNAME = "username"
        PASSWORD = "password"
        DATE="date",
        DATETIME="datatime"


class ProjectTableField(db.Model, EnablingMixin, TimestampMixin, UUIDMixin):
    __tablename__ = "project_table_field"
    name=Column(String(250),nullable=False)
    is_required=Column(Boolean,default=True,nullable=False)
    is_unique=Column(Boolean,nullable=False,default=False)
    
    project_table_id=Column(String(36),ForeignKey("project_table.id_",ondelete="CASCADE"),nullable=False)
    # relationship
    # projecttable=relationship("ProjectTable",back_populates="projecttablefield")
    
    min=Column(Integer,nullable=True)
    max=Column(Integer,nullable=True)
    enum_allowed_values=Column(JSON,nullable=False,default=[])
    # tabela que a mesma referencia!
    foreign_table=Column(String(250),ForeignKey("project_table.id_",ondelete="CASCADE"),nullable=True)

    field_type=Column(sqlEnum(AvailableTypes),default=AvailableTypes.STRING)

    __table_args__ = (
        UniqueConstraint('name', 'project_table_id', name='uq_name_table_field'),
    )