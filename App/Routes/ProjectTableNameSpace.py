from flask import Blueprint, jsonify, request
from App.Middlewares.AutenticateResource import token_required
from Utils.ImportUtils.FlaskImports import Blueprint, request
from Utils.ValidationError import ValidationError
from Utils.bootstrap import app, db
from Utils.Functions.Crud import AdvancedCrud
from Utils.Functions.Generic import model_to_dict
from App.Validators.ProjectTableNameSpace import validate_project_table_namespace_create,validate_project_table_namespace_update
from Utils.request_data import get_all_request_body
from App.Models.ProjectTableNameSpace import ProjectTableNameSpace

project_table_namespace_bp = Blueprint('project_table_namespace', __name__, url_prefix='/project_table_namespaces')
project_table_namespace_crud = AdvancedCrud(ProjectTableNameSpace)

@project_table_namespace_bp.route('/', methods=['POST'])
@token_required
def create_project_table_namespace():
    try:
        data = get_all_request_body(request)
        with app.app_context():
            data = get_all_request_body(request)
            # registro de tabelas em massa
            if data.get("_mass")  and isinstance(data["_mass"],list):
                projects = []
                for currentData in data["_mass"]:
                    validate_project_table_namespace_create(currentData)
                projects = project_table_namespace_crud.create_many(data["_mass"])
                return jsonify({"message":"TableNameSpace Successfully Registered","count":f"{len(projects)}"}), 201
            # registro singular
            validated_data = validate_project_table_namespace_create(data)
            namespace = project_table_namespace_crud.create(validated_data,False)
            db.session.add(namespace)
            db.session.commit()
            return jsonify({"message": "Project Table Namespace Created Successfully!", "data": model_to_dict(namespace)}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@project_table_namespace_bp.route('/<string:id>', methods=['PUT'])
@token_required
def update_project_table_namespace(id):
    try:
        with app.app_context():
            data = get_all_request_body(request)
            validated_data = validate_project_table_namespace_update(data, id)
            namespace = project_table_namespace_crud.update(id, validated_data)
            db.session.add(namespace)
            db.session.refresh(namespace)
            if namespace:
                return jsonify({"data": model_to_dict(namespace)}), 200
            return jsonify({"error": "Namespace not found"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@project_table_namespace_bp.route('/<string:id>', methods=['DELETE'])
@token_required
def delete_project_table_namespace(id):
    try:
        result = project_table_namespace_crud.delete(id)
        if result:
            return jsonify({"message": "Namespace deleted successfully"}), 200
        return jsonify({"error": "Namespace not found"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@project_table_namespace_bp.route('/<string:id>', methods=['GET'])
@token_required
def get_project_table_namespace(id):
    try:
        namespace = project_table_namespace_crud.get(id)
        if namespace:
            return jsonify({"data": model_to_dict(namespace)}), 200
        return jsonify({"error": "Namespace not found"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500
