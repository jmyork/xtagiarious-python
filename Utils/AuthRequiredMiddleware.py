from functools import wraps
from Utils.ImportUtils.FlaskImports import verify_jwt_in_request,get_jwt_identity,request,jsonify
def auth_required():
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                verify_jwt_in_request()  # tenta validar o token na requisição
                user = get_jwt_identity()  # pega a identidade do usuário (payload)
                if not user:
                    return jsonify({"error": "Unauthorized"}), 401
                return func(*args, **kwargs)
            except Exception as e:
                return jsonify({"error": "Unauthorized", "message": str(e)}), 401
        return wrapper
    return decorator
