from Utils.SqlAlchemyValidator import SQLAlchemyValidator
from Utils.ValidationError import ValidationError
from Utils.ImportUtils.BaseDBImports import or_,inspect
from Utils.bootstrap import app,db

class CrudClass:
    def __init__(self,model):
        self.model=model

    def add(self, data):
        with app.app_context():
            validator = SQLAlchemyValidator(self.__class__.__name__, db.session)
            valid_data, errors = validator.validate(data, require_required_fields=True)
            if errors:
                raise ValidationError(errors)

            instance = self.model(**valid_data)
            db.session.add(instance)
            db.session.commit()
            return instance

    def update(self, data,pk_value):
        pk_name = "__id"
        with app.app_context():
            validator = SQLAlchemyValidator(self.__class__.__name__, db.session)
            valid_data, errors = validator.validate(data, instance_id=pk_value)
            if errors:
                raise ValidationError(errors)
            
            obj=self.get(data[pk_name])
            if not obj:
                raise ValidationError({pk_name: "Record not found."})

            for k, v in valid_data.items():
                setattr(obj, k, v)

            db.session.commit()
            return obj

    def delete(self, pk_value):
        with app.app_context():
            obj=self.get(pk_value)
            if obj:
                db.session.delete(obj)
                db.session.commit()
            else:
                raise ValidationError({"error": "Record not found."})

    def get(self, pk_value):
        with app.app_context():
            return db.session.query(self.model).get(pk_value)

    def query(self,filters):
        page = int(filters.pop("page", 1))
        per_page = int(filters.pop("per_page", 10))

        with app.app_context():
            query = db.session.query(self.model_class) # type: ignore

            for key, value in filters.items():
                column = getattr(self.model_class, key, None) # type: ignore
                if column is None:
                     continue
                if "," in value:
                    parts = value.split(",")
                    or_clauses = [column.ilike(f"%{part.strip()}%") for part in parts]
                    query = query.filter(or_(*or_clauses))
                else:
                    query = query.filter(column.ilike(f"%{value}%"))

            pagination = query.paginate(page=page, per_page=per_page, error_out=False) # type: ignore
            return [item.as_dict() for item in pagination.items] , pagination
