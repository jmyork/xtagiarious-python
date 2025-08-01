from Utils.UuidMixin import UUIDMixin
from Utils.EnablingMixin import EnablingMixin
from Utils.TimeStampMixins import TimestampMixin
from  Utils.bootstrap import db
from Utils.ImportUtils.BaseDBImports import Column,String,Text,ForeignKey,UniqueConstraint

class ProjectNameSpace(db.Model,EnablingMixin,TimestampMixin,UUIDMixin):
    __tablename__ = "project_name_space"
    name=Column(String(250),nullable=False)
    description=Column(Text,nullable=True)
    user_project_id = Column(String(250), ForeignKey('user_project.id_',ondelete="CASCADE"), nullable=False)

    __table_args__ = (
        UniqueConstraint('name', 'user_project_id', name='uq_name_space_'),
    )