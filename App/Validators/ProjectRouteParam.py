from Utils.Functions.Validations import (
    validate_string, validate_required, validate_foreign_key, ValidationError,
    validate_composite_unique, validate_type, validate_in, validate_number_range
)
from App.Models.ProjectRouteParam import ProjectRouteParam
from Utils.bootstrap import db
from App.Models.UserProject import UserProject

from App.Models.ProjectTable import ProjectTable

def validate_project_route_param_create(data):
    errors = []
    # Validar 'name'
    try:
        data['name'] = validate_string(
            data.get('name'), 'name', min_length=3, max_length=100
        )
    except ValidationError as e:
        errors.append(str(e))

    # Validar 'refered_table'
    try:
        validate_required(data.get("refered_table"),"refered_table")
        
        data['refered_table'] = validate_foreign_key(
            data.get('refered_table'), ProjectTable, 'refered_table', session=db.session
        )
    except ValidationError as e:
        errors.append(str(e))

    # Validar 'optional' se presente
    if 'optional' in data:
        try:
            data['optional'] = validate_type(
                data.get('optional'), bool, 'optional'
            )
        except ValidationError as e:
            errors.append(str(e))

    # Validar composite unique constraint
    try:
        validate_composite_unique(
            ProjectRouteParam,
            {'name': data.get('name'), 'refered_table': data.get('refered_table')},
            session=db.session
        )
    except ValidationError as e:
        errors.append(str(e))

    if errors:
        raise ValidationError(errors)
    return data

def validate_project_route_param_update(data, param_id):
    errors = []
    # Validar 'name'
    if 'name' in data:
        try:
            data['name'] = validate_string(
                data.get('name'), 'name', min_length=3, max_length=100
            )
        except ValidationError as e:
            errors.append(str(e))

    # Validar composite unique constraint se alterar 'name' ou 'refered_table'
    if ('name' in data or 'refered_table' in data):
        try:
            validate_composite_unique(
                ProjectRouteParam,
                {
                    'name': data.get('name', None),
                    'refered_table': data.get('refered_table', None)
                },
                exclude_id=param_id,
                session=db.session
            )
        except ValidationError as e:
            errors.append(str(e))

    if errors:
        raise ValidationError(errors)
    return data
