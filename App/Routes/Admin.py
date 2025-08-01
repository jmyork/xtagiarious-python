from App.Middlewares.AutenticateResource import authenticate_resource
from Utils.ValidationError import ValidationError
from Utils.ImportUtils.FlaskImports import Blueprint,jsonify,request
from Utils.Functions.Crud import AdvancedCrud
from App.Models.Admin import Admin
from App.Validators.Admin import validate_admin_create, validate_admin_update
from Utils.request_data import get_all_request_body
admin_bp = Blueprint("admin", __name__, url_prefix=f"/admin")
admin_crud = AdvancedCrud(Admin)

# Rotas para Admin
@admin_bp.route('/', methods=['POST'])
def create_admin():
    try:
        data = get_all_request_body(request)
        validated_data = validate_admin_create(data)
        admin = admin_crud.create(validated_data,False)
        return jsonify({"id": admin.id_}), 201

    except Exception as e:
        raise e

@admin_bp.route('/<string:id>', methods=['PUT'])
@authenticate_resource(Admin)
def update_admin(id):
    try:
        data = get_all_request_body(request)
        validated_data = validate_admin_update(data, id)
        admin = admin_crud.update(id, validated_data)
        if admin:
            return jsonify({"id": admin.id_}), 200
        return jsonify({"error": "Admin not found"}), 404

    except Exception as e:
        raise e

@admin_bp.route('/<string:id>', methods=['DELETE'])
@authenticate_resource(Admin)
def delete_admin(id):
    try:
        result = admin_crud.delete(id)
        if result:
            return jsonify({"message": "Admin deleted successfully"}), 200
        return jsonify({"error": "Admin not found"}), 404
    except Exception as e:
        raise e

@admin_bp.route('/<string:id>', methods=['GET'])
@authenticate_resource(Admin)
def get_admin(id):
    try:
        admin = admin_crud.get(id)
        if admin:
            return jsonify({
                "id": admin.id_,
                "username": admin.username,
                "email": admin.email,
                "verified": admin.verified
            }), 200
        return jsonify({"error": "Admin not found"}), 404
    except Exception as e:
        raise e
