from enum import Enum
from passlib.hash import bcrypt
from Utils.ImportUtils.BaseDBImports import inspect
from werkzeug.security import check_password_hash,generate_password_hash
from datetime import datetime, timedelta
from dotenv import load_dotenv
import jwt
import os
import uuid
load_dotenv()
SECRET_KEY = os.getenv('APP_KEY', 'SECRET_KEY')


# Função para gerar hash de senha
def hash_password(password):
    return generate_password_hash(password)

def verify_password(plain_password, hashed_password):
    """Verifica se a senha fornecida coincide com a hash armazenada."""
    return check_password_hash(hashed_password, plain_password)

def generate_token(user_id, is_admin=False):
    """Gera um token JWT com base no ID do usuário e se é admin."""
    payload = {
        'user_id': user_id,
        'is_admin': is_admin,
        'exp': datetime.utcnow() + timedelta(days=7),
        'iat': datetime.utcnow(),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm='HS256')

def model_to_dict(obj, excludedProperties=[]):
    """
    Receive an object and properties desired to return
    Handles enum serialization automatically
    """
    result = {}
    for c in obj.__table__.columns:
        if c.name not in excludedProperties:
            value = getattr(obj, c.name)
            # Se for um enum, pega o valor
            if isinstance(value, Enum):
                result[c.name] = value.value
            # Se for datetime, converte para string
            elif isinstance(value, datetime):
                result[c.name] = value.isoformat()
            else:
                result[c.name] = value
    return result

def is_valid_uuid(uuid_to_test, version=4):
    """Verifica se `uuid_to_test` é um UUID válido."""
    try:
        uuid_obj = uuid.UUID(str(uuid_to_test), version=version)
    except (ValueError, AttributeError, TypeError):
        return False
    return str(uuid_obj) == uuid_to_test