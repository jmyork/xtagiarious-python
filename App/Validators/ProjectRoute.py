from App.Models.ProjectTable import ProjectTable
from Utils.Functions.Validations import (
    validate_string, validate_required, validate_foreign_key, ValidationError,validate_type, validate_in
)
from Utils.bootstrap import db
from App.Models.UserProject import UserProject
from App.Models.ProjectRoute import ProjectRoute


def validate_project_route_create(data):
    errors = []

    # Validar 'table'
    try:
        data["table"]=validate_foreign_key(data.get("table"),ProjectTable,"table")
    except ValidationError as e:
        errors.append(str(e))
    # Validar 'excluded_fields'
    try:
        if data.get("excluded_fields") and isinstance(data.get("excluded_fields"),list):
            if not data.get("excluded_fields") or isinstance(data.get("excluded_fields"),list):
                raise ValidationError(f"exclude_fields :{data.get("excluded_fields")}, need to be an array")
    except ValidationError as e:
        errors.append(str(e))

    # Validar 'prefix'
    try:
        data['prefix'] = validate_string(
            data.get('prefix'), 'prefix', min_length=3, max_length=100
        )
    except ValidationError as e:
        errors.append(str(e))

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

    # validar booleano
    try:
        data["protected"]=validate_type(data.get("protected"),bool,"protected")
    except ValidationError as e:
        errors.append(str(e))
    # Validar 'action' usando enum
    try:
        action_values = [action.value for action in ProjectRoute.ActionEnum]
        data['action'] = validate_in(
            data.get('action'), action_values, 'action', ProjectRoute.ActionEnum
        )
    except ValidationError as e:
        errors.append(str(e))

    if errors:
        raise ValidationError(errors)
    return data


def validate_project_route_update(data, route_id):
    errors = []
    # Validar 'table'
    try:
        data["table"]=validate_foreign_key(data.get("table"),ProjectTable,"table")
    except ValidationError as e:
        errors.append(str(e))

    # Validar 'excluded_fields'
    try:
        if not data.get("excluded_fields") or isinstance(data.get("excluded_fields"),list):
            raise ValidationError(f"exclude_fields :{data.get("excluded_fields")}, need to be an array")
    except ValidationError as e:
        errors.append(str(e))
    # Validar 'prefix'
    try:
        data['prefix'] = validate_string(
            data.get('prefix'), 'prefix', min_length=3, max_length=100
        )
    except ValidationError as e:
        errors.append(str(e))
    # Validar 'name'
    if 'name' in data:
        try:
            data['name'] = validate_string(
                data.get('name'), 'name', min_length=3, max_length=100
            )
        except ValidationError as e:
            errors.append(str(e))

    # Validar 'action' se presente
    if 'action' in data:
        try:
            action_values = [action.value for action in ProjectRoute.ActionEnum]
            data['action'] = validate_in(
                data.get('action'), action_values, 'action', ProjectRoute.ActionEnum
            )
        except ValidationError as e:
            errors.append(str(e))
    # validar booleano
    try:
        data["protected"]=validate_type(data.get("protected"),bool,"protected")
    except ValidationError as e:
        errors.append(str(e))

    if errors:
        raise ValidationError(errors)
    return data
