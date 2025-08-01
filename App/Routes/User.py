from App.Middlewares.AutenticateResource import token_required
from Utils.Functions.Crud import AdvancedCrud
from App.Models.User import User
from Utils.bootstrap import app,db
from App.Validators.User import validate_user_create, validate_user_update
from Utils.ImportUtils.FlaskImports import jsonify,Blueprint,request
from Utils.ValidationError import ValidationError
from Utils.Functions.Generic import model_to_dict
from App.Validators.UserPassWord import validate_user_password_create
from  App.Routes.UserPassWord import user_password_crud
from Utils.request_data import get_all_request_body
user_crud = AdvancedCrud(User)
user_bp = Blueprint('user', __name__, url_prefix='/users')

# Rotas para User
@user_bp.post('/')
def create_user():
    try:
        with app.app_context():
            
            db.session.begin_nested()
            try:
                data = get_all_request_body(request)
                validated_data = validate_user_create(data)
                user = user_crud.create(validated_data,False)
                db.session.add(user)
                db.session.commit()
                
                try:
                    data["user_id"] = user.id_ # type: ignore
                    print(data.get("user_id"))
                    validated_data = validate_user_password_create(data)
                    user_pass = user_password_crud.create(data,False)
                    db.session.add(user_pass)
                    db.session.commit()
                except:
                    db.session.rollback()

                return jsonify({
                    "message": "User Registered Successfully",
                    "data": model_to_dict(user, ["updated_at", "created_at", "verified"])
                }), 201

            except Exception as e:
                db.session.rollback()
                raise e
    except Exception as e:
        raise e

# @user_bp.route('/<string:id>', methods=['PUT'])
# def update_user(id):
#     try:
#         if not request.is_json:
#             raise ValidationError("A json request body is required!")
#         with app.app_context():
#             data = get_all_request_body(request)
#             validated_data = validate_user_update(data, id)
#             user = user_crud.update(id, validated_data,False)
#             db.session.add(user)
#             db.session.refresh(user)
#             db.session.commit()
#             if user:
#                 return jsonify({"message":"User's Data Updated Sucessfully","data": model_to_dict(user)}), 200
#             return jsonify({"error": "User not found"}), 404

#     except Exception as e:
#         raise e

@user_bp.route('/<string:id>', methods=['DELETE'])
def delete_user(id):
    try:
        
        result = user_crud.delete(id)
        if result:
            return jsonify({"message": "User deleted successfully"}), 200
        return jsonify({"error": "User not found"}), 404

    except Exception as e:
        raise e

@user_bp.route('/<string:id>', methods=['GET'])
def get_user(id):
    try:
        with app.app_context():
            
            user = user_crud.get(id)
            db.session.add(user)
            db.session.refresh(user)
            if user:
                return jsonify({
                    "id": user.id_,
                    "username": user.username,
                    "email": user.email,
                    "verified": user.verified
                }), 200
            return jsonify({"error": "User not found"}), 404

    except Exception as e:
        raise e

@user_bp.get('/')
# @token_required
def get_user_list():
    try:
        # pegar os filtros
        filters = {key: request.args.get(key) for key in request.args if not key.startswith('page') and not key.startswith('per_page')}

        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        users=[
            model_to_dict(user)
            for user in user_crud.list(filters,page,per_page)
         ]
        return jsonify({"message":"Data Returned Successfully","data":users}), 200
        # return jsonify({"error": "User not found"}), 404
    except Exception as e:
        raise e

