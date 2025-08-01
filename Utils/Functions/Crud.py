from Utils.Functions.Generic import model_to_dict
from Utils.ValidationError import ValidationError,DocumentNotFoundError
from Utils.ImportUtils.BaseDBImports import or_, and_,class_mapper,func
from Utils.bootstrap import app, db

class AdvancedCrud:
    def __init__(self, model):
        self.model = model

    def create_with_relation(self, data, commit=True):
        with app.app_context():
            from sqlalchemy import inspect
            model_columns = {column.key for column in inspect(self.model).columns}
            
            instances = []
            for item in data:
                filtered = {k: v for k, v in item.items() if k in model_columns}
                instances.append(self.model(**filtered))
            
            db.session.add_all(instances)
            if commit:
                db.session.commit()
            else:
                db.session.flush()  # To get generated IDs without commit
            
            return instances
        

    def create_many(self, data, commit=True):
        with app.app_context():
            from sqlalchemy import inspect
            model_columns = {column.key for column in inspect(self.model).columns}
            
            instances = []
            for item in data:
                filtered = {k: v for k, v in item.items() if k in model_columns}
                instances.append(self.model(**filtered))
            
            db.session.add_all(instances)
            if commit:
                db.session.commit()
            else:
                db.session.flush()  # To get generated IDs without commit
            
            return instances
    
    def create(self, data, commit=True):
        with app.app_context():
            # Get the model's column names
            model_columns = {column.key for column in class_mapper(self.model).columns}

            # Filter the data dictionary to include only keys that are actual model columns
            filtered_data = {key: value for key, value in data.items() if key in model_columns}

            # Create an instance of the model with the filtered data
            instance = self.model(**filtered_data)

            # Add the instance to the session
            db.session.add(instance)

            # Commit the session if commit is True
            if commit:
                db.session.commit()

            return instance

    def update(self, id, data, commit=True):
        with app.app_context():
            instance = self.get(id)
            if not instance:
                raise ValidationError({"message": "Registro não encontrado"})

            # Obter as colunas válidas do modelo
            model_columns = {column.key for column in class_mapper(self.model).columns}
            # Filtrar apenas colunas existentes e que não são ID
            valid_data = {}
            for key, value in data.items():
                if key in model_columns and key != "id_":  # Evitar atualizar a chave primária
                    valid_data[key] = value
            
            # Aplicar as alterações
            for key, value in valid_data.items():
                setattr(instance, key, value)
            # adicionar instancia 
            db.session.add(instance)
            if commit:
                try:
                    db.session.commit()
                except Exception as e:
                    db.session.rollback()
                    raise ValidationError({"message": f"Erro na atualização: {str(e)}"})
            return instance

    def delete(self, id, commit=True):
        with app.app_context():
            instance = self.get(id)
            if not instance:
                raise ValidationError({"message": "Registro não encontrado"})
            db.session.delete(instance)
            if commit:
                db.session.commit()
            return True

    def get(self, id):
        with app.app_context():
            instance=db.session.get(self.model, id)
            if not instance:
                raise DocumentNotFoundError({"message": "Registro não encontrado"})
            return instance

    def get_by(self, **filters):
        with app.app_context():
            return db.session.query(self.model).filter_by(**filters).first()

    def list(self, filters=None, page=1, per_page=10):
        with app.app_context():
            query = db.session.query(self.model)
            aggregate_functions = {
                '_count': func.count,
                '_max': func.max,
                '_min': func.min,
                '_sum': func.sum,
                '_avg': func.avg
            }

            aggregate_columns = []
            group_by_columns = []

            if filters:
                filter_conditions = []
                model_columns = {column.key: column for column in class_mapper(self.model).columns}

                for key, value in filters.items():
                    # Check for aggregate functions
                    if key.startswith(tuple(aggregate_functions.keys())):
                        for agg_key in aggregate_functions:
                            if key.startswith(agg_key):
                                field = key[len(agg_key)+1:]  # Remove the prefix and underscore
                                if field in model_columns:
                                    column = getattr(self.model, field)
                                    aggregate_columns.append(aggregate_functions[agg_key](column))
                                break
                    elif key == '_group_by':
                        fields = value.split(',')
                        for field in fields:
                            if field in model_columns:
                                group_by_columns.append(getattr(self.model, field))
                    else:
                        # Handle regular filters
                        if key.startswith('_or_'):
                            field = key[4:]
                        elif key.startswith('_like_'):
                            field = key[6:]
                        else:
                            field = key

                        if field in model_columns:
                            if key.startswith('_or_'):
                                or_conditions = [getattr(self.model, field).ilike(f"%{v}%") for v in value.split(',')]
                                filter_conditions.append(or_(*or_conditions))
                            elif key.startswith('_like_'):
                                filter_conditions.append(getattr(self.model, field).ilike(f"%{value}%"))
                            elif isinstance(value, list):
                                or_conditions = [getattr(self.model, field).ilike(f"%{v}%") for v in value]
                                filter_conditions.append(or_(*or_conditions))
                            else:
                                filter_conditions.append(getattr(self.model, field).ilike(f"%{value}%"))
                        else:
                            print(f"Warning: Field '{field}' does not exist in the model and will be ignored.")

                if filter_conditions:
                    query = query.filter(and_(*filter_conditions))

            if group_by_columns:
                query = query.group_by(*group_by_columns)

            if aggregate_columns:
                query = query.with_entities(*group_by_columns, *aggregate_columns)

            # print("page:", page, "per_page:", per_page)
            return query.paginate( # type: ignore
                page=page,
                per_page=per_page,
                error_out=False
            )
    
    def create_with_relations(self, main_data, relation_cruds):
        """Cria entidade com relações em transação única"""
        with app.app_context():
            try:
                # Inicia uma transação
                db.session.begin_nested()

                # Cria entidade principal
                main_instance = self.create(main_data, commit=False)

                # Processa relações
                for relation_crud, relation_data in relation_cruds:
                    relation_data[f"{self.model.__name__.lower()}_id"] = main_instance.id_
                    relation_crud.create(relation_data, commit=False)

                # Confirma a transação se tudo estiver ok
                db.session.commit()
                return main_instance
            except Exception as e:
                # Reverte a transação em caso de erro
                db.session.rollback()
                raise ValidationError({"transaction_error": str(e)})
