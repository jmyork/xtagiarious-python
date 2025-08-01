from functools import wraps
from Utils.ImportUtils.FlaskImports import request,jsonify,g
from Utils.bootstrap import app,db
from Utils.Functions.Generic import generate_token, verify_password
from App.Models.Admin import Admin
from App.Models.User import User
from App.Models.UserPassWord import UserPassWord
from App.Models.AdminPassWord import AdminPassWord
from functools import wraps
import jwt
import os

# Chave secreta para codificação/decodificação do JWT
SECRET_KEY = os.getenv('APP_KEY', 'SECRET_KEY')

def token_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Obter o token do cabeçalho da requisição
        token = request.headers.get('Authorization').split(" ")[1] # type: ignore
        if not token:
            return jsonify({'error': 'Token de autenticação não fornecido'}), 401
        try:
            # Decodificar o token
            data=jwt.decode(token, SECRET_KEY, algorithms=['HS256'])  
            g.user_id=data.get("user_id")
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token expirado'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Token inválido'}), 401
        except jwt.InvalidKeyError:
            return jsonify({'error': 'Chave do token inválida'}), 401
        return f(*args, **kwargs)
    return decorated_function

def admin_token_required(f):
    @wraps(f)
    @token_required
    def decorated_function(*args, **kwargs):
        # Verificar se o usuário é um administrador
        if not g.user.is_admin:
            return jsonify({'error': 'Acesso negado: apenas administradores podem acessar esta rota'}), 403
        return f(*args, **kwargs)
    return decorated_function

def authenticate_resource(model, username_field='username', email_field='email'):
    """Autentica um usuário ou admin baseando-se no nome de usuário ou e-mail."""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            username_or_email = request.json.get("uid") # type: ignore

            password = request.json.get('password') # type: ignore

            if not username_or_email or not password:
                return jsonify({"error": "Username or email and password are required"}), 400

            # Procurar pelo usuário baseado no username ou email
            with app.app_context():
                try:
                    instance = db.session.query(model).filter(
                        (getattr(model, username_field) == username_or_email) |
                        (getattr(model, email_field) == username_or_email)
                    ).first()

                    if not instance:
                        return jsonify({"error": "Invalid credentials"}), 401

                    # Obter a senha hash associada
                    password_model = AdminPassWord if model == Admin else UserPassWord

                    # Obter senha
                    password_record = db.session.query(password_model).filter_by(
                        **{'admin_id' if model == Admin else 'user_id': instance.id_}
                    ).first()

                    if not password_record:
                        return jsonify({"error": "Invalid credentials"}), 401

                    # Verificar senha
                    if verify_password(password, password_record.password_hash):
                        token = generate_token(instance.id_, model == Admin)
                        return jsonify({"token": token, "user_id": instance.id_}), 200

                    return jsonify({"error": "Invalid credentials"}), 401

                except Exception as e:
                    return jsonify({"error": e}), 500

        return wrapper
    return decorator