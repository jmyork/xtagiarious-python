from App.Models.ProjectMiddleware import ProjectMiddleware
from App.Models.ProjectTable import ProjectTable
from Utils.Functions.Validations import (
    validate_string, validate_required, validate_foreign_key, ValidationError,validate_type, validate_in, validate_unique
)
from Utils.bootstrap import db
from App.Models.UserProject import UserProject
from App.Models.ProjectRoute import ProjectRoute
#    name=Column(String(250),nullable=False)
#     script=Column(JSON,nullable=False,default=[])

def validate_project_middleware_create(data):
    errors = []

    # Validar 'name'
    try:
        validate_required(data.get("name"),"name")
        data["name"]=validate_unique(data.get("name"),ProjectMiddleware,"name",db.session)
    except ValidationError as e:
        errors.append(str(e))
    # Validar 'script'
    try:
        if not data.get("script") or isinstance(data.get("script"),list):
            raise ValidationError(f"script :{data.get("script")}, need to be an array")
    except ValidationError as e:
        errors.append(str(e))

   
    if errors:
        raise ValidationError(errors)
    return data


def validate_project_middleware_update(data, route_id):
    errors = []
    # Validar 'name'
    try:
        validate_required(data.get("name"),"name")
        data["name"]=validate_unique(data.get("name"),ProjectMiddleware,"name",db.session)
    except ValidationError as e:
        errors.append(str(e))
    # Validar 'script'
    try:
        if not data.get("script") or isinstance(data.get("script"),list):
            raise ValidationError(f"script :{data.get("script")}, need to be an array")
    except ValidationError as e:
        errors.append(str(e))

   
    if errors:
        raise ValidationError(errors)
    return data
