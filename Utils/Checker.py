from Utils.ImportUtils.BaseDBImports import inspect,or_
from Utils.bootstrap import db
def build_query(models, filters):
    if not models:
        return None

    # Comece a consulta com a primeira tabela na lista
    base_model = models[0]
    query = db.session.query(base_model)

    # Adicionar joins com base nas relações de chave estrangeira
    for model in models[1:]:
        inspector = inspect(model)
        for rel in inspector.relationships:
            if rel.mapper.class_ in models:
                query = query.join(rel.mapper.class_)

    # Adicionar filtros à consulta
    for filter_ in filters:
        table = filter_.get("table")
        field = filter_.get("field")
        operation = filter_.get("operation", "equals")  # Default to equality
        value = filter_.get("value")

        if table in models:
            column = getattr(table, field)
            if operation == "in":
                query = query.filter(column.in_(value))
            else:
                # Default operation is equality
                query = query.filter(column == value)

    return query

def Checker(tables=[], checker=[]):
    query = build_query(tables, checker)
    if query:
        result = query.first()
        if result:
            return True
    return False

# Exemplo de uso com operação IN
# tables = [User, UserProject, Project]

# checker = [
#     {"table": User, "field": "id", "operation": "in", "value": [1, 2, 3]},  # Filtro: usuário com ID em [1, 2, 3]
#     {"table": Project, "field": "name", "value": "Project Alpha"}  # Filtro: projeto com nome "Project Alpha"
# ]

# exists = Checker(tables, checker)
# print("Registro existe:", exists)