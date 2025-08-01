from Utils.ValidationError import ValidationError
from Utils.ImportUtils.FlaskImports import Blueprint,jsonify,request
from Utils.Functions.Crud import AdvancedCrud
from App.Models.AdminPassWord import AdminPassWord
from App.Validators.AdminPassWord import validate_admin_password_create, validate_admin_password_update
from Utils.request_data import get_all_request_body
admin_password_crud = AdvancedCrud(AdminPassWord)
admin_password_bp = Blueprint('admin_password', __name__, url_prefix='/admin_passwords')

# Rotas para AdminPassword
@admin_password_bp.route('/', methods=['POST'])
def create_admin_password():
    try:
        data = get_all_request_body(request)
        validated_data = validate_admin_password_create(data)
        password = admin_password_crud.create(validated_data,False)
        return jsonify({"id": password.id_}), 201

    except Exception as e:
        raise e

@admin_password_bp.route('/<string:id>', methods=['PUT'])
def update_admin_password(id):
    try:
        data = get_all_request_body(request)
        validated_data = validate_admin_password_update(data, id)
        password = admin_password_crud.update(id, validated_data)
        if password:
            return jsonify({"id": password.id_}), 200
        return jsonify({"error": "Password not found"}), 404

    except Exception as e:
        raise e

@admin_password_bp.route('/<string:id>', methods=['DELETE'])
def delete_admin_password(id):
    try:
        result = admin_password_crud.delete(id)
        if result:
            return jsonify({"message": "Password deleted successfully"}), 200
        return jsonify({"error": "Password not found"}), 404
    except Exception as e:
        raise e

@admin_password_bp.route('/<string:id>', methods=['GET'])
def get_admin_password(id):
    try:
        password = admin_password_crud.get(id)
        if password:
            return jsonify({
                "id": password.id_,
                "admin_id": password.admin_id
            }), 200
        return jsonify({"error": "Password not found"}), 404
    except Exception as e:
        raise e
