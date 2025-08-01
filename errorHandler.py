from pymysql import DatabaseError, OperationalError
from Utils.ImportUtils.FlaskImports import jsonify
from Utils.ImportUtils.BaseDBImports import NoResultFound,InvalidRequestError
from  Utils.bootstrap import app
from Utils.ValidationError import ValidationError,DocumentNotFoundError

# registrar exception handlers
@app.errorhandler(404)
def  page_not_found(error):
    return jsonify({"error":"Page Not Found Error","message":"Page Not Found!","code":404}),404

@app.errorhandler(405)
def  method_not_allowed(error):
    return jsonify({"error":"Page Not Found Error","message":"Page Not Found!","code":404}),404

@app.errorhandler(ValidationError)
def validation_error(error):
    return jsonify({"error":"Validation Error","message":error.args[0],"code":400}), 400

@app.errorhandler(DatabaseError)
def special_exception_handler(error):
    return 'Database connection failed', 500
@app.errorhandler(OperationalError)
def special_database_handler(error):
    return jsonify({"error":"Unknown DataBase","message":"Banco de Dados Não Existe!","code":500}), 500

@app.errorhandler(NoResultFound)
def not_found_handler(error):
    return jsonify({"error":"Result Not Found","message":"Record Not Found","code":404}),404
@app.errorhandler(DocumentNotFoundError)
def not_found_document_handler(error):
    return jsonify({"error":"Result Not Found","message":error.args[0]["message"],"code":404}),404

