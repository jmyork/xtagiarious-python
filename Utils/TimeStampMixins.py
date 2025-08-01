from Utils.ImportUtils.BaseDBImports import Column,DateTime,event
from datetime import datetime

class TimestampMixin:
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def mark_created(self):
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    def mark_updated(self):
        self.updated_at = datetime.utcnow()


@event.listens_for(TimestampMixin, "before_insert", propagate=True)
def receive_before_insert(mapper, connection, target):
        target.mark_created()

@event.listens_for(TimestampMixin, "before_update", propagate=True)
def receive_before_update(mapper, connection, target):
        target.mark_updated()
