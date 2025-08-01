from flask import Blueprint, jsonify, request
from App.Middlewares.AutenticateResource import token_required
from Utils.ImportUtils.FlaskImports import Blueprint, request
from Utils.ValidationError import ValidationError
from Utils.bootstrap import app, db
from Utils.Functions.Crud import AdvancedCrud
from Utils.Functions.Generic import model_to_dict
from Utils.request_data import get_all_request_body
from App.Validators.ProjectRouteQuery import validate_project_route_query_create, validate_project_route_query_update
from App.Models.ProjectRouteQuery import ProjectRouteQuery

project_route_query_bp = Blueprint('project_route_query', __name__, url_prefix='/project_route_queries')
project_route_query_crud = AdvancedCrud(ProjectRouteQuery)

@project_route_query_bp.route('/', methods=['POST'])
@token_required
def create_project_route_query():
    try:
        data = get_all_request_body(request)
        with app.app_context():
            data = get_all_request_body(request)
            # registro de tabelas em massa
            if data.get("_mass")  and isinstance(data["_mass"],list):
                projects = []
                for currentData in data["_mass"]:
                    validate_project_route_query_create(currentData)
                project_route_query_crud.create_many(data["_mass"])
                return jsonify({"message":"Tables Successfully Registered","count":f"{len(projects)}"}), 201
            # registro singular
        validated_data = validate_project_route_query_create(data)
        query = project_route_query_crud.create(validated_data,False)
        db.session.add(query)
        db.session.commit()
        return jsonify({"message": "Project Route Query Created Successfully!", "data": model_to_dict(query)}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@project_route_query_bp.route('/<string:id>', methods=['PUT'])
@token_required
def update_project_route_query(id):
    try:
        with app.app_context():
            data = get_all_request_body(request)
            validated_data = validate_project_route_query_update(data, id)
            query = project_route_query_crud.update(id, validated_data)
            db.session.add(query)
            db.session.refresh(query)
            if query:
                return jsonify({"data": model_to_dict(query)}), 200
            return jsonify({"error": "Route Query not found"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@project_route_query_bp.route('/<string:id>', methods=['DELETE'])
@token_required
def delete_project_route_query(id):
    try:
        result = project_route_query_crud.delete(id)
        if result:
            return jsonify({"message": "Route Query deleted successfully"}), 200
        return jsonify({"error": "Route Query not found"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@project_route_query_bp.route('/<string:id>', methods=['GET'])
@token_required
def get_project_route_query(id):
    try:
        query = project_route_query_crud.get(id)
        if query:
            return jsonify({"data": model_to_dict(query)}), 200
        return jsonify({"error": "Route Query not found"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500
