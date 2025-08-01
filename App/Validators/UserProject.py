from Utils.Functions.Validations import (
    validate_string, validate_required, validate_foreign_key, ValidationError
)
from Utils.bootstrap import db
from App.Models.User import User

def validate_user_project_create(data):
    errors = []

    # Validar project_name
    try:
        data['project_name'] = validate_string(
            data.get('project_name'), 'project_name', min_length=3, max_length=100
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

def validate_user_project_update(data, project_id):
    errors = []

    # Validar project_name
    try:
        if 'project_name' in data:
            data['project_name'] = validate_string(
                data.get('project_name'), 'project_name', min_length=3, max_length=100
            )
    except ValidationError as e:
        errors.append(str(e))

    if errors:
        raise ValidationError(errors)

    return data
