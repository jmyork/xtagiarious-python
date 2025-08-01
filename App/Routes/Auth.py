from App.Middlewares.AutenticateResource import authenticate_resource
from App.Models.Admin import Admin
from App.Models.User import User
from Utils.ImportUtils.FlaskImports import Blueprint

auth_bp=Blueprint("auth", __name__, url_prefix=f"/login")

@auth_bp.route('/admin', methods=['POST']) # type: ignore
@authenticate_resource(Admin)
def login_admin():
    pass  # Implementação do decorador já lida com a lógica de login

@auth_bp.route('/user', methods=['POST']) # type: ignore
@authenticate_resource(User)
def login_user():
    pass  # Implementação do decorador já lida com a lógica de login


