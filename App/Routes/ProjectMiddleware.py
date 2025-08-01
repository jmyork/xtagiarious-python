from flask import Blueprint, jsonify, request
from App.Middlewares.AutenticateResource import token_required
from Utils.ImportUtils.FlaskImports import Blueprint, request
from Utils.ValidationError import ValidationError
from Utils.bootstrap import app, db
from Utils.Functions.Crud import AdvancedCrud
from Utils.Functions.Generic import model_to_dict
from Utils.request_data import get_all_request_body
from App.Validators.ProjectMiddleWare import validate_project_middleware_create,validate_project_middleware_update
from App.Models.ProjectMiddleware import ProjectMiddleware

project_middleware_bp = Blueprint('project_middleware', __name__, url_prefix='/project_routes')
project_middleware_crud = AdvancedCrud(ProjectMiddleware)

@project_middleware_bp.route('/', methods=['POST'])
@token_required
def create_project_route():
    try:
        data = get_all_request_body(request)
        with app.app_context():
            data = get_all_request_body(request)
            # registro de tabelas em massa
            if data.get("_mass")  and isinstance(data["_mass"],list):
                projects = []
                registers_info=[]
                for currentData in data["_mass"]:
                    validated_data = validate_project_middleware_create(currentData)
                    project = project_middleware_crud.create(validated_data,False)
                    db.session.add(project)
                    projects.append(project)
                    db.session.refresh(project)
                    registers_info.append({"id":project.id_,"register":project.name}) 
                return jsonify({"message":"Tables Successfully Registered","data":registers_info,"count":f"{len(projects)}"}), 201
            # registro singular
        validated_data = validate_project_middleware_create(data)
        route = project_middleware_crud.create(validated_data,False)
        db.session.add(route)
        db.session.commit()
        return jsonify({"message": "Project Route Created Successfully!", "data": model_to_dict(route)}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@project_middleware_bp.route('/<string:id>', methods=['PUT'])
@token_required
def update_project_route(id):
    try:
        with  app.app_context():
            data = get_all_request_body(request)
            validated_data = validate_project_middleware_update(data, id)
            route = project_middleware_crud.update(id, validated_data)
            db.session.add(route)
            db.session.refresh(route)
            if route:
                return jsonify({"data": model_to_dict(route)}), 200
            return jsonify({"error": "Route not found"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@project_middleware_bp.route('/<string:id>', methods=['DELETE'])
@token_required
def delete_project_route(id):
    try:
        result = project_middleware_crud.delete(id)
        if result:
            return jsonify({"message": "Route deleted successfully"}), 200
        return jsonify({"error": "Route not found"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@project_middleware_bp.route('/<string:id>', methods=['GET'])
@token_required
def get_project_route(id):
    try:
        route = project_middleware_crud.get(id)
        if route:
            return jsonify({"data": model_to_dict(route)}), 200
        return jsonify({"error": "Route not found"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500
