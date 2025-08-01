from Utils.Functions.Validations import (validate_required, validate_foreign_key, ValidationError)
from Utils.bootstrap import db
from  App.Models.ProjectRoute import ProjectRoute
from App.Models.ProjectRouteMiddleWare import ProjectRouteMiddleWare

def validate_project_route_middleware_create(data):
    errors = []
    try:
        validate_required(data.get("project_route_id"),"project_route_id")
        data['project_route_id'] = validate_foreign_key(data.get("project_route_id"),ProjectRoute,"project_route_id",db.session)

    except ValidationError as e:
        errors.append(str(e))

    try:
        validate_required(data.get("project_middleware_id"),"project_middleware_id")
        data['project_route_id'] = validate_foreign_key(data.get("project_middleware_id"),ProjectRouteMiddleWare,"project_middleware_id",db.session)
        
    except ValidationError as e:
        errors.append(str(e))

    if errors:
        raise ValidationError(errors)
    return data
