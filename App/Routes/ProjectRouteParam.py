from flask import Blueprint, jsonify, request
from App.Middlewares.AutenticateResource import token_required
from Utils.ImportUtils.FlaskImports import Blueprint, request
from Utils.ValidationError import ValidationError
from Utils.bootstrap import app, db
from Utils.Functions.Crud import AdvancedCrud
from Utils.Functions.Generic import model_to_dict
from Utils.request_data import get_all_request_body
from App.Validators.ProjectRouteParam import validate_project_route_param_create, validate_project_route_param_update
from App.Models.ProjectRouteParam import ProjectRouteParam

project_route_param_bp = Blueprint('project_route_param', __name__, url_prefix='/project_route_params')
project_route_param_crud = AdvancedCrud(ProjectRouteParam)

@project_route_param_bp.route('/', methods=['POST'])
@token_required
def create_project_route_param():
    try:
        data = get_all_request_body(request)
        with app.app_context():
            data = get_all_request_body(request)
            # registro de tabelas em massa
            if data.get("_mass")  and isinstance(data["_mass"],list):
                projects = []
                for currentData in data["_mass"]:
                    validate_project_route_param_create(currentData)
                project_route_param_crud.create_many(data["_mass"])
                return jsonify({"message":"Tables Successfully Registered","count":f"{len(projects)}"}), 201
            # registro singular
        validated_data = validate_project_route_param_create(data)
        param = project_route_param_crud.create(validated_data,False)
        db.session.add(param)
        db.session.commit()
        return jsonify({"message": "Project Route Param Created Successfully!", "data": model_to_dict(param)}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@project_route_param_bp.route('/<string:id>', methods=['PUT'])
@token_required
def update_project_route_param(id):
    try:
        with  app.app_context():
            data = get_all_request_body(request)
            validated_data = validate_project_route_param_update(data, id)
            param = project_route_param_crud.update(id, validated_data)
            db.session.add(param)
            db.session.refresh(param)       
            if param:
                return jsonify({"data": model_to_dict(param)}), 200
            return jsonify({"error": "Route Param not found"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@project_route_param_bp.route('/<string:id>', methods=['DELETE'])
@token_required
def delete_project_route_param(id):
    try:
        result = project_route_param_crud.delete(id)
        if result:
            return jsonify({"message": "Route Param deleted successfully"}), 200
        return jsonify({"error": "Route Param not found"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@project_route_param_bp.route('/<string:id>', methods=['GET'])
@token_required
def get_project_route_param(id):
    try:
        param = project_route_param_crud.get(id)
        if param:
            return jsonify({"data": model_to_dict(param)}), 200
        return jsonify({"error": "Route Param not found"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500
