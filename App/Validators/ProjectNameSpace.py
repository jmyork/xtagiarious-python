from Utils.Functions.Validations import (
    validate_string, validate_required, validate_foreign_key, ValidationError,
    validate_composite_unique, validate_type, validate_in, validate_number_range
)
from App.Models.ProjectNameSpace import ProjectNameSpace
from Utils.bootstrap import db
from App.Models.UserProject import UserProject
def validate_project_namespace_create(data):
    errors = []
    # Validar 'name'
    try:
        data['name'] = validate_string(
            data.get('name'), 'name', min_length=3, max_length=100
        )
    except ValidationError as e:
        errors.append(str(e))

    # Validar 'user_project_id'
    try:
        validate_required(data.get("user_project_id"),"user_project_id")
        
        data['user_project_id'] = validate_foreign_key(
            data.get('user_project_id'), UserProject, 'user_project_id', session=db.session
        )
    except ValidationError as e:
        errors.append(str(e))

    # Validar composite unique constraint
    try:
        validate_composite_unique(
            ProjectNameSpace,
            {'name': data.get('name'), 'user_project_id': data.get('user_project_id')},
            session=db.session
        )
    except ValidationError as e:
        errors.append(str(e))

    if errors:
        raise ValidationError(errors)
    return data

def validate_project_namespace_update(data, namespace_id):
    errors = []
    # Validar 'name'
    if 'name' in data:
        try:
            data['name'] = validate_string(
                data.get('name'), 'name', min_length=3, max_length=100
            )
        except ValidationError as e:
            errors.append(str(e))

    # Validar composite unique constraint
    if 'name' in data or 'user_project_id' in data:
        try:
            validate_composite_unique(
                ProjectNameSpace,
                {
                    'name': data.get('name', None),
                    'user_project_id': data.get('user_project_id', None)
                },
                exclude_id=namespace_id,
                session=db.session
            )
        except ValidationError as e:
            errors.append(str(e))

    if errors:
        raise ValidationError(errors)
    return data
