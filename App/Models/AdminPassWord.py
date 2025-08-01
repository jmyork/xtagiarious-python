from Utils.UuidMixin import UUIDMixin
from Utils.EnablingMixin import EnablingMixin
from Utils.TimeStampMixins import TimestampMixin
from Utils.bootstrap import db
from Utils.ImportUtils.BaseDBImports import Column, String, ForeignKey

class AdminPassWord(db.Model, EnablingMixin, TimestampMixin, UUIDMixin):
    __tablename__ = "admin_password"
    password_hash = Column(String(250), nullable=False)
    admin_id = Column(String(250), ForeignKey('admin.id_', ondelete='CASCADE'), nullable=False)
