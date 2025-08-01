from Utils.Functions.Crud import AdvancedCrud
from Utils.ImportUtils.FlaskImports import jsonify,Blueprint,request
from Utils.ValidationError import ValidationError
from App.Models.UserPassWord import UserPassWord
from App.Validators.UserPassWord import validate_user_password_create, validate_user_password_update
from Utils.request_data import get_all_request_body
user_password_crud = AdvancedCrud(UserPassWord)
user_password_bp = Blueprint('user_password', __name__, url_prefix='/user_passwords')
# Rotas para UserPassword
@user_password_bp.route('/', methods=['POST'])
def create_user_password():
    try:
        data = get_all_request_body(request)
        validated_data = validate_user_password_create(data)
        password = user_password_crud.create(validated_data,False)
        return jsonify({"id": password.id_}), 201

    except Exception as e:
        raise e

@user_password_bp.route('/<string:id>', methods=['PUT'])
def update_user_password(id):
    try:
        data = get_all_request_body(request)
        validated_data = validate_user_password_update(data, id)
        password = user_password_crud.update(id, validated_data)
        if password:
            return jsonify({"id": password.id_}), 200
        return jsonify({"error": "Password not found"}), 404

    except Exception as e:
        raise e

@user_password_bp.route('/<string:id>', methods=['DELETE'])
def delete_user_password(id):
    try:
        result = user_password_crud.delete(id)
        if result:
            return jsonify({"message": "Password deleted successfully"}), 200
        return jsonify({"error": "Password not found"}), 404
    except Exception as e:
        raise e

@user_password_bp.route('/<string:id>', methods=['GET'])
def get_user_password(id):
    try:
        password = user_password_crud.get(id)
        if password:
            return jsonify({
                "id": password.id_,
                "user_id": password.user_id
            }), 200
        return jsonify({"error": "Password not found"}), 404
    except Exception as e:
        raise e
