import enum
from Utils.UuidMixin import UUIDMixin
from Utils.EnablingMixin import EnablingMixin
from Utils.TimeStampMixins import TimestampMixin
from Utils.bootstrap import db
from Utils.ImportUtils.BaseDBImports import Column,String,ForeignKey,Boolean,UniqueConstraint

class ProjectRouteParam(db.Model, EnablingMixin, TimestampMixin, UUIDMixin):
    __tablename__ = "project_route_param"
    name=Column(String(250),nullable=False)
    refered_table=Column(String(36),ForeignKey('project_table.id_',ondelete="CASCADE"),nullable=False)
    optional=Column(Boolean,default=False,nullable=False)

    __table_args__ = (
        UniqueConstraint('name', 'refered_table', name='uq_param_name_ref_table'),
    )