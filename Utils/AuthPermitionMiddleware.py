from functools import wraps
from sqlalchemy.orm import joinedload
from Utils.ImportUtils.FlaskImports import verify_jwt_in_request,get_jwt_identity,request,jsonify,g

def get_nested_attr(obj, attr_path):
    """Pega atributo aninhado via 'dot notation'."""
    attrs = attr_path.split(".")
    for attr in attrs:
        obj = getattr(obj, attr, None)
        if obj is None:
            return None
    return obj

def validate_resource_match(resource_model, lookup_param, resource_field, expected_param, expected_from="view_args"):
    """
    Decorator genérico para validar se o valor de resource_field no recurso buscado 
    bate com o valor esperado vindo de expected_from (view_args, json, query, user ou fixed).
    
    Exemplo uso:
    @validate_resource_match(Post, "id", "user.id_", "id", "user")
    
    """
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            # Pega o id do recurso na rota
            resource_id = kwargs.get(lookup_param)
            if resource_id is None:
                return jsonify({"error": f"Missing URL parameter '{lookup_param}'"}), 400
            
            # Pega o recurso no banco
            with DBConnectionHandler() as db:
                # Carrega relacionamentos (lazy load pode quebrar)
                # Carregamento eager via joinedload pode ser configurado aqui se quiser (não implementado)
                resource = db.session.get(resource_model, resource_id)
                if not resource:
                    return jsonify({"error": f"{resource_model.__tablename__.capitalize()} not found"}), 404
                
                # Pega valor do campo no recurso
                resource_value = get_nested_attr(resource, resource_field)
                if resource_value is None:
                    return jsonify({"error": f"Resource field '{resource_field}' not found or is None"}), 400
                
                # Pega o valor esperado conforme expected_from
                if expected_from == "view_args":
                    expected_value = kwargs.get(expected_param)
                elif expected_from == "json":
                    expected_value = request.json.get(expected_param)
                elif expected_from == "query":
                    expected_value = request.args.get(expected_param)
                elif expected_from == "user":
                    expected_value = get_nested_attr(g.user, expected_param)
                elif expected_from == "fixed":
                    expected_value = expected_param
                else:
                    return jsonify({"error": f"Invalid expected_from '{expected_from}'"}), 400
                
                if expected_value is None:
                    return jsonify({"error": f"Expected value for '{expected_param}' not found in {expected_from}"}), 400
                
                # Comparar valores
                if str(resource_value) != str(expected_value):
                    return jsonify({"error": "Access forbidden: validation failed"}), 403
                
                # Tudo ok, continua
                return f(*args, **kwargs)
        return wrapper
    return decorator
