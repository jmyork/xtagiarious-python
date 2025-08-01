from Utils.Functions.Validations import (
    validate_password_strength, validate_required, validate_foreign_key, ValidationError
)
from Utils.bootstrap import db
from App.Models.User import User

def validate_user_password_create(data):
    errors = []

    # Validar password_hash
    try:
        data['password_hash'] = validate_password_strength(
            data.get('password_hash'), 'password_hash'
        )
    except ValidationError as e:
        errors.append(str(e))

    # Validar user_id
    try:
        data['user_id'] = validate_foreign_key(
            data.get('user_id'), User, 'user_id', session=db.session
        )
    except ValidationError as e:
        errors.append(str(e))

    if errors:
        raise ValidationError(errors)

    return data

def validate_user_password_update(data, password_id):
    errors = []

    # Validar password_hash
    try:
        if 'password_hash' in data:
            data['password_hash'] = validate_password_strength(
                data.get('password_hash'), 'password_hash'
            )
    except ValidationError as e:
        errors.append(str(e))

    if errors:
        raise ValidationError(errors)

    return data
