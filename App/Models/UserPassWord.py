from Utils.UuidMixin import UUIDMixin
from Utils.EnablingMixin import EnablingMixin
from Utils.TimeStampMixins import TimestampMixin
from Utils.bootstrap import db
from Utils.ImportUtils.BaseDBImports import Column, String, ForeignKey,relationship

class UserPassWord(db.Model, EnablingMixin, TimestampMixin, UUIDMixin):
    __tablename__ = "user_password"
    password_hash = Column(String(250), nullable=False)
    user_id = Column(String(250), ForeignKey('user.id_',ondelete="CASCADE"), nullable=False)