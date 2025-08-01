from Utils.UuidMixin import UUIDMixin
from Utils.EnablingMixin import EnablingMixin
from Utils.TimeStampMixins import TimestampMixin
from Utils.bootstrap import db
from Utils.ImportUtils.BaseDBImports import Column, String, Boolean,relationship

class User(db.Model, EnablingMixin, TimestampMixin, UUIDMixin):
    __tablename__ = "user"
    username = Column(String(250), unique=True, nullable=False)
    email = Column(String(250), unique=True, nullable=False)
    verified = Column(Boolean, nullable=False, default=False)