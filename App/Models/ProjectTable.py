from Utils.UuidMixin import UUIDMixin
from Utils.EnablingMixin import EnablingMixin
from Utils.TimeStampMixins import TimestampMixin
from Utils.bootstrap import db
from Utils.ImportUtils.BaseDBImports import Column, DECIMAL, String, Float, ForeignKey,JSON,Text,UniqueConstraint,relationship

class ProjectTable(db.Model, EnablingMixin, TimestampMixin, UUIDMixin):
    __tablename__ = "project_table"
    name=Column(String(250),nullable=False)
    description = Column(Text,nullable=True)
    user_project_id = Column(String(250), ForeignKey('user_project.id_',ondelete="CASCADE"), nullable=False)
    
    uniComposes=Column(JSON)
    __table_args__ = (
        UniqueConstraint('name', 'user_project_id', name='uq_name_user_project'),
    )