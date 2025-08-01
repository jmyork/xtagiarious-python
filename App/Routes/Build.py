from App.Middlewares.AutenticateResource import token_required
from App.Models.UserProject import UserProject
from Utils.ImportUtils.FlaskImports import jsonify,Blueprint,request,g
from Utils.bootstrap import db,app
from App.Models.User import User
from  Utils.generator import ProjectGenerator
build_bp = Blueprint('xtagiarious', __name__, url_prefix='/build')
from Utils.request_data import get_all_request_body
@build_bp.post('/<string:id>') # type: ignore
@token_required
def post_build_project(id):
    try:
        data = get_all_request_body(request)
        with app.app_context():
            project=db.session.query(UserProject).get(id)

            if not project:
                return jsonify({"message":"Project Not Found"}), 404
            
            user=db.session.query(User).get(data["user_id"])
            generate=ProjectGenerator(db.session,user.username) # type: ignore
            generate.generate_project(id)

        return  jsonify({"message":"Project Created SucessFully"}), 200
    except Exception as e:
        raise e