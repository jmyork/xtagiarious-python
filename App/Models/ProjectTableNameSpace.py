from Utils.UuidMixin import UUIDMixin
from Utils.EnablingMixin import EnablingMixin
from Utils.TimeStampMixins import TimestampMixin
from  Utils.bootstrap import db
from Utils.ImportUtils.BaseDBImports import Column,DECIMAL,String,Float,ForeignKey,Boolean,UniqueConstraint

class ProjectTableNameSpace(db.Model,EnablingMixin,TimestampMixin,UUIDMixin):
    __tablename__ = "project_table_name_space"

    project_name_space=Column(String(250),ForeignKey("project_name_space.id_",ondelete="CASCADE"))
    refered_table=Column(String(250),ForeignKey('project_table.id_',ondelete="CASCADE"),nullable=False)

    __table_args__ = (
        UniqueConstraint('project_name_space', 'refered_table', name='uq_name_refered_table'),
    )