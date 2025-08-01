from  Utils.ImportUtils.BaseDBImports import Column,String
import uuid
class UUIDMixin:
    # Definimos o campo UUID como chave primária
    # Para SQLite armazenamos como string
    id_ = Column(
        String(36),  # Armazena UUID como string (36 caracteres)
        primary_key=True,
        default=lambda: str(uuid.uuid4()),  # Gera UUIDv4
        unique=True,
        nullable=False
    )