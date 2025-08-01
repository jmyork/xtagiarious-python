from Utils.Functions.Crud import AdvancedCrud
from Utils.Functions.Generic import model_to_dict
from App.Middlewares.AutenticateResource import token_required

from Utils.ImportUtils.FlaskImports import jsonify,Blueprint,request,g
from Utils.ValidationError import ValidationError
from App.Models.UserProject import UserProject
from App.Validators.UserProject import validate_user_project_create, validate_user_project_update
from Utils.bootstrap import app,db
from Utils.request_data import get_all_request_body
user_project_bp = Blueprint('user_project', __name__, url_prefix='/user_projects')
user_project_crud = AdvancedCrud(UserProject)

# Rotas para UserProject
@user_project_bp.post('/')
@token_required
def create_user_project():
    try:
        with app.app_context():
            data = get_all_request_body(request)
            print(g.get("user_id"))
            validated_data = validate_user_project_create({**data,"user_id":g.get("user_id")})
            project = user_project_crud.create(validated_data,True)
            db.session.add(project)
            db.session.refresh(project)
            return jsonify({"message":"Project Created Successfully!", "data":model_to_dict(project,["user_id"])}), 201
    except Exception as e:
        raise e

@user_project_bp.route('/<string:id>', methods=['PUT'])
@token_required
def update_user_project(id):
    try:
        with  app.app_context():
            data = get_all_request_body(request)
            validated_data = validate_user_project_update(data, id)
            project = user_project_crud.update(id, validated_data)
            db.session.add(project)
            db.session.refresh(project)
            if project:
                return jsonify({"id": model_to_dict(project)}), 200
            return jsonify({"error": "Project not found"}), 404
    except Exception as e:
        raise e

@user_project_bp.route('/<string:id>', methods=['DELETE'])
@token_required
def delete_user_project(id):
    try:
        
        result = user_project_crud.delete(id)
        if result:
            return jsonify({"message": "Project deleted successfully"}), 200
        return jsonify({"error": "Project not found"}), 404

    except Exception as e:
        raise e

@user_project_bp.route('/<string:id>', methods=['GET'])
@token_required
def get_user_project(id):
    try:
        with app.app_context():
            
            project = user_project_crud.get(id)
            db.session.add(project)
            db.session.refresh(project)
            if project:
                return jsonify({"message":"Project Data","data":model_to_dict(project)}), 200
            return jsonify({"error": "Project not found"}), 404

    except Exception as e:
        raise e
