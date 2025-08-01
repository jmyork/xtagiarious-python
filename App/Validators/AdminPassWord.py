from Utils.Functions.Validations import (
    validate_password_strength, validate_required, validate_foreign_key, ValidationError
)
from Utils.bootstrap import db
from App.Models.Admin import Admin

def validate_admin_password_create(data):
    errors = []

    # Validar password_hash
    try:
        data['password_hash'] = validate_password_strength(
            data.get('password_hash'), 'password_hash'
        )
    except ValidationError as e:
        errors.append(str(e))

    # Validar admin_id
    try:
        data['admin_id'] = validate_foreign_key(
            data.get('admin_id'), Admin, 'admin_id', session=db.session
        )
    except ValidationError as e:
        errors.append(str(e))

    if errors:
        raise ValidationError(errors)

    return data

def validate_admin_password_update(data, password_id):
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
