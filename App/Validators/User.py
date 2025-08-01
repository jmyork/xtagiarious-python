from Utils.Functions.Validations import (
    validate_string, validate_email_format, validate_required, validate_unique, ValidationError
)
from Utils.bootstrap import db
from App.Models.User import User

def validate_user_create(data):
    errors = []

    # Validar username
    try:
        data['username'] = validate_string(
            data.get('username'), 'username', min_length=3, max_length=50
        )
        data['username'] = validate_unique(
            data['username'], User, 'username', session=db.session
        )
    except ValidationError as e:
        errors.append(str(e))

    # Validar email
    try:
        data['email'] = validate_email_format(data.get('email'), 'email')
        data['email'] = validate_unique(
            data['email'], User, 'email',session=db.session
        )
    except ValidationError as e:
        errors.append(str(e))

    if errors:
        raise ValidationError(errors)

    return data

def validate_user_update(data, user_id):
    errors = []

    # Validar username
    try:
        if 'username' in data:
            data['username'] = validate_string(
                data.get('username'), 'username', min_length=3, max_length=50
            )
            data['username'] = validate_unique(
                data['username'], User, 'username', session=db.session, current_id=user_id
            )
    except ValidationError as e:
        errors.append(str(e))

    if errors:
        raise ValidationError(errors)

    return data
