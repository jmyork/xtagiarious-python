from Utils.Functions.Validations import (
    validate_string, validate_email_format, validate_required, validate_unique, ValidationError
)
from Utils.bootstrap import db
from App.Models.Admin import Admin


def validate_admin_create(data):
    errors = []

    # Validar username
    try:
        data['username'] = validate_string(
            data.get('username'), 'username', min_length=3, max_length=50
        )
        data['username'] = validate_unique(
            data['username'], Admin, 'username', session=db.session
        )
    except ValidationError as e:
        errors.append(str(e))

    # Validar email
    try:
        data['email'] = validate_email_format(data.get('email'), 'email')
        data['email'] = validate_unique(
            data['email'], Admin, 'email', session=db.session
        )
    except ValidationError as e:
        errors.append(str(e))

    if errors:
        raise ValidationError(errors)

    return data

def validate_admin_update(data, admin_id):
    errors = []

    # Validar username
    try:
        if 'username' in data:
            data['username'] = validate_string(
                data.get('username'), 'username', min_length=3, max_length=50
            )
            data['username'] = validate_unique(
                data['username'], Admin, 'username', session=db.session, current_id=admin_id
            )
    except ValidationError as e:
        errors.append(str(e))

    # Validar email
    try:
        if 'email' in data:
            data['email'] = validate_email_format(data.get('email'), 'email')
            data['email'] = validate_unique(
                data['email'], Admin, 'email', session=db.session, current_id=admin_id
            )
    except ValidationError as e:
        errors.append(str(e))

    if errors:
        raise ValidationError(errors)

    return data
