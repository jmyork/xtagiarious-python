from flask.cli import with_appcontext
from Utils.Functions.Crud import AdvancedCrud
from Utils.Functions.Generic import model_to_dict
from App.Middlewares.AutenticateResource import token_required

from App.Models.User import User
from App.Models.ProjectTable import ProjectTable
from App.Models.UserProject import UserProject
from Utils.ImportUtils.FlaskImports import jsonify,Blueprint,request,g
from Utils.ValidationError import ValidationError
from App.Models.ProjectTableField import ProjectTableField
from App.Validators.ProjectTableField import validate_project_table_field_create,validate_project_table_field_update
from Utils.bootstrap import app,db
from Utils.request_data import get_all_request_body
from App.Validators.ProjectTableField import validate_project_table_field_create, validate_project_table_field_update
from App.Models.ProjectTableField import ProjectTableField

project_table_field_bp = Blueprint('project_table_field', __name__, url_prefix='/project_table_fields')
project_table_field_crud = AdvancedCrud(ProjectTableField)

@project_table_field_bp.route('/', methods=['POST'])
@token_required
def create_project_table_field():
    try:
        with app.app_context():
            data = get_all_request_body(request)
            # registro de tabelas em massa
            if data.get("_mass")  and isinstance(data["_mass"],list):
                projects = []
                for currentData in data["_mass"]:
                    if isinstance(currentData,object) or isinstance(currentData,dict):
                        validate_project_table_field_create(currentData)
                projects = project_table_field_crud.create_many(data["_mass"])
                return jsonify({"message":"Fields Successfully Registered","count":f"{len(projects)}"}), 201
            # registro singular
            validated_data = validate_project_table_field_create(data)
            field = project_table_field_crud.create(validated_data,False)
            db.session.add(field)
            return jsonify({"message": "Project Table Field Created Successfully!", "data": model_to_dict(field)}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@project_table_field_bp.route('/<string:id>', methods=['PUT'])
@token_required
def update_project_table_field(id):
    try:
        with app.app_context():
            data = get_all_request_body(request)
            validated_data = validate_project_table_field_update(data, id)
            field = project_table_field_crud.update(id, validated_data)
            db.session.add(field)
            db.session.refresh(field)
            if field:
                return jsonify({"data": model_to_dict(field)}), 200
            return jsonify({"error": "Field not found"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@project_table_field_bp.route('/<string:id>', methods=['DELETE'])
@token_required
def delete_project_table_field(id):
    try:
        result = project_table_field_crud.delete(id)
        if result:
            return jsonify({"message": "Field deleted successfully"}), 200
        return jsonify({"error": "Field not found"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@project_table_field_bp.route('/<string:id>', methods=['GET'])
@token_required
def get_project_table_field(id):
    try:
        field = project_table_field_crud.get(id)
        if field:
            return jsonify({"data": model_to_dict(field)}), 200
        return jsonify({"error": "Field not found"}), 404

    except Exception as e:
        return jsonify({"error": str(e)}), 500
