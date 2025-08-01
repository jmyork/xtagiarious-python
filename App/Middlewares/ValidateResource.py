from functools import wraps
from Utils.ValidationError import QueryBuilderError
from Utils.ImportUtils.FlaskImports import g, request, jsonify
from Utils.ImportUtils.BaseDBImports import inspect
from Utils.bootstrap import db
from App.Models._ExportModels import _models_details
from sqlalchemy.exc import SQLAlchemyError, ProgrammingError
import traceback

def get_nested_attr(obj, attr_path):
    """Obtém atributo aninhado usando 'dot notation'."""
    if obj is None:
        return None
    attrs = attr_path.split(".")
    for attr in attrs:
        obj = getattr(obj, attr, None)
        if obj is None:
            return None
    return obj

def getTableJoinedCondition(model1, model2):
    for currentModel in _models_details:
        if currentModel["model"] is model2:
            foreign_keys = currentModel["foreign_keys"]
            for currentKey in foreign_keys:
                if currentKey["model"] is model1:
                    return currentKey
    return None

def build_query(models, filters):
    if not models:
        return None
    base_model = models[0]

    query = db.session.query(base_model)

    # Adicionar joins explícitos com base nos relacionamentos definidos
    if len(models) > 1:
        prev_model = base_model

        for i in range(1, len(models)):
            current_model = models[i]

            # Tentar encontrar uma relação direta
            join_condition = getTableJoinedCondition(prev_model, current_model)
            if join_condition:
                query = query.join(current_model, prev_model.id_ == getattr(current_model, join_condition["field"]))
            else:
                raise QueryBuilderError(f"{current_model} has not dependency {prev_model}")
            prev_model = current_model

    # Adicionar filtros à consulta
    for filter_ in filters:
        table = filter_.get("table")
        field = filter_.get("field")
        operation = filter_.get("operation", "equals")
        value = filter_.get("value")

        if table:
            column = getattr(table, field)
            if operation == "in":
                # Garantir que value seja uma lista/tupla para a operação IN
                if not isinstance(value, (list, tuple, set)):
                    value = [value]
                query = query.filter(column.in_(value))
            elif operation == "equals":
                query = query.filter(column == value)
            elif operation == "like":
                query = query.filter(column.like(f"%{value}%"))
            else:
                # Tratar campos ID como strings para UUIDs
                if field.endswith('id_') or field == 'id':
                    if not isinstance(value, str):
                        value = str(value)
                query = query.filter(column == value)

    return query

def fill_filter_values_from_request(filters):
    """Preenche os valores dos filtros buscando em todas as fontes possíveis da requisição."""
    filled_filters = []
    for filter_ in filters:
        filter_copy = filter_.copy()
        field = filter_copy.get("field")
        expected_param = filter_copy.get("expected_param", field)
        value=filter_copy.get("value",None)

        # Procurar o valor esperado em todas as fontes possíveis
        if value is None:
            value = request.view_args.get(expected_param) # type: ignore
        if value is None and request.is_json:
            data = request.get_json()
            if data:
                value = data.get(expected_param)
        if value is None:
            value = request.args.get(expected_param)
        if value is None and hasattr(g, 'user'):
            value = get_nested_attr(g.user, expected_param)
        if value is None and ((request.content_type and 'application/x-www-form-urlencoded' in request.content_type) or request.content_type and 'multipart/form-data' in request.content_type) and request.form:
            value = request.form.get(expected_param)
        # if value is None:
        #     value = expected_param

        if value is None:
            raise ValueError(f"Value for '{expected_param}' not found in any source")

        # Converter conjuntos (set) para listas para evitar erros de subscrição
        if isinstance(value, set):
            value = list(value)

        # Se o campo for um ID, garantir que seja string
        if field.startswith('id_') or field.endswith('id'):
            value = str(value)

        filter_copy["value"] = value
        filled_filters.append(filter_copy)
    return filled_filters

def Checker(tables=[], checker=[]):
    query = build_query(tables, checker)
    if query:
        try:
            result = query.first()
            if result:
                return True
        except QueryBuilderError as e:
            raise QueryBuilderError(f"Error executing query: {e}")
        except SQLAlchemyError as e:
            # Capturar erros específicos do SQLAlchemy
            raise QueryBuilderError(f"Database error: {str(e)}")
    return False

def query_and_validate(tables=[], filters=[]):
    """
    Decorator que preenche os filtros com base nos parâmetros da requisição,
    realiza a consulta e valida o resultado.
    """
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            try:
                # Preenche os valores dos filtros com base na requisição
                filled_filters = fill_filter_values_from_request(filters)
                # Realiza a consulta com os filtros preenchidos
                if not Checker(tables, filled_filters):
                    return jsonify({"error": "Unauthorize"}), 403
                return f(*args, **kwargs)
            
            except QueryBuilderError as e:
                return jsonify({"error": str(e)}), 400
            
            except ValueError as e:
                # Erros de validação de parâmetros
                return jsonify({"error": f"Parameter error: {str(e)}"}), 400
            
            except SQLAlchemyError as e:
                # Erros específicos do SQLAlchemy
                print(f"SQLAlchemy error: {e}")
                print(f"Traceback: {traceback.format_exc()}")
                return jsonify({"error": "Database operation failed"}), 500
            
            except Exception as e:
                # Para outros erros, usar apenas a mensagem de erro simples
                error_message = str(e) if hasattr(e, '__str__') else repr(e)
                print(f"Unexpected error: {error_message}")
                print(f"Traceback: {traceback.format_exc()}")
                return jsonify({"error": f"Validation error: {error_message}"}), 500
                
        return wrapper
    return decorator