from typing import Any, Dict, Tuple, List, Optional, Type
from Utils.SqlAlchemyValidator import SQLAlchemyValidator
from Utils.ValidationError import ValidationError
from Utils.ImportUtils.BaseDBImports import or_
from Utils.bootstrap import app, db


class CrudClass:
    """
    Mixin class que fornece operações CRUD para modelos SQLAlchemy.
    Esta classe deve ser usada como mixin junto com db.Model.
    """
    
    @classmethod
    def _get_primary_key_column(cls):
        """Obtém a coluna de chave primária do modelo"""
        return list(cls.__table__.primary_key.columns)[0]

    @classmethod
    def _get_primary_key_name(cls) -> str:
        """Obtém o nome da coluna de chave primária"""
        return cls._get_primary_key_column().name

    # Métodos de instância (wrappers para compatibilidade)
    def add(self, data: Dict[str, Any]):
        """
        Adiciona um novo registro (método de instância)
        Delega para o método de classe create() que já possui o contexto Flask
        """
        return self.__class__.create(data)

    def update(self, data: Dict[str, Any], pk_value: Any):
        """
        Atualiza um registro existente (método de instância)
        Delega para o método de classe update_by_id() que já possui o contexto Flask
        """
        return self.__class__.update_by_id(pk_value, data)

    def delete(self, pk_value: Any) -> None:
        """
        Remove um registro (método de instância)
        Delega para o método de classe delete_by_id() que já possui o contexto Flask
        """
        self.__class__.delete_by_id(pk_value)

    def get(self, pk_value: Any):
        """
        Busca um registro pela chave primária (método de instância)
        Delega para o método de classe find_by_id() que já possui o contexto Flask
        """
        return self.__class__.find_by_id(pk_value)

    def query(self, filters: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], Any]:
        """
        Consulta registros com filtros e paginação (método de instância)
        Delega para o método de classe find_with_filters() que já possui o contexto Flask
        """
        return self.__class__.find_with_filters(filters)

    # Métodos de classe (mais limpos para uso direto)
    @classmethod
    def create(cls, data: Dict[str, Any]):
        """Cria um novo registro"""
        with app.app_context():
            validator = SQLAlchemyValidator(cls.__table__, db.session)
            valid_data, errors = validator.validate(data, require_required_fields=True)
            if errors:
                raise ValidationError(errors)

            instance = cls(**valid_data)
            db.session.add(instance)
            db.session.commit()
            return instance

    @classmethod
    def update_by_id(cls, pk_value: Any, data: Dict[str, Any]):
        """Atualiza um registro pela chave primária"""
        with app.app_context():
            pk_name = cls._get_primary_key_name()
            validator = SQLAlchemyValidator(cls.__table__, db.session)
            valid_data, errors = validator.validate(data, instance_id=pk_value)
            if errors:
                raise ValidationError(errors)
            
            obj = cls.find_by_id(pk_value)
            if not obj:
                raise ValidationError({pk_name: "Record not found."})

            for k, v in valid_data.items():
                setattr(obj, k, v)

            db.session.commit()
            return obj

    @classmethod
    def delete_by_id(cls, pk_value: Any) -> None:
        """Remove um registro pela chave primária"""
        with app.app_context():
            pk_name = cls._get_primary_key_name()
            obj = cls.find_by_id(pk_value)
            if obj:
                db.session.delete(obj)
                db.session.commit()
            else:
                raise ValidationError({pk_name: "Record not found."})

    @classmethod
    def find_by_id(cls, pk_value: Any) -> Optional['CrudClass']:
        """Busca um registro pela chave primária"""
        with app.app_context():
            return db.session.query(cls).get(pk_value)

    @classmethod
    def find_with_filters(cls, filters: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], Any]:
        """Consulta registros com filtros e paginação"""
        # Cria uma cópia dos filtros para não modificar o original
        filters_copy = filters.copy()
        page = int(filters_copy.pop("page", 1))
        per_page = int(filters_copy.pop("per_page", 10))
        order_by = filters_copy.pop("order_by", None)
        order_desc = filters_copy.pop("order_desc", False)

        with app.app_context():
            query = db.session.query(cls)

            for key, value in filters_copy.items():
                column = getattr(cls, key, None)
                if column is None:
                    continue
                    
                # Converte value para string para garantir que split funcione
                value_str = str(value)
                if "," in value_str:
                    parts = value_str.split(",")
                    or_clauses = [column.ilike(f"%{part.strip()}%") for part in parts]
                    query = query.filter(or_(*or_clauses))
                else:
                    query = query.filter(column.ilike(f"%{value_str}%"))

            # Ordenação
            if order_by and hasattr(cls, order_by):
                order_column = getattr(cls, order_by)
                if order_desc:
                    query = query.order_by(order_column.desc())
                else:
                    query = query.order_by(order_column)

            pagination = query.paginate(page=page, per_page=per_page, error_out=False)
            
            # Serializa os resultados
            results = []
            for item in pagination.items:
                if hasattr(item, 'as_dict'):
                    results.append(item.as_dict())
                else:
                    # Serialização de fallback excluindo atributos privados
                    item_dict = {k: v for k, v in item.__dict__.items() 
                               if not k.startswith('_')}
                    results.append(item_dict)
            
            return results, pagination

    @classmethod
    def find_multiple(cls, filters: Dict[str, Any], limit: Optional[int] = None) -> List['CrudClass']:
        """Busca múltiplos registros sem paginação"""
        with app.app_context():
            query = db.session.query(cls)
            
            for key, value in filters.items():
                column = getattr(cls, key, None)
                if column is None:
                    continue
                    
                # Diferentes tipos de filtros
                if isinstance(value, list):
                    # Filtro IN para listas
                    query = query.filter(column.in_(value))
                elif isinstance(value, dict):
                    # Filtros avançados com operadores
                    for operator, op_value in value.items():
                        if operator == 'gt':  # maior que
                            query = query.filter(column > op_value)
                        elif operator == 'gte':  # maior ou igual
                            query = query.filter(column >= op_value)
                        elif operator == 'lt':  # menor que
                            query = query.filter(column < op_value)
                        elif operator == 'lte':  # menor ou igual
                            query = query.filter(column <= op_value)
                        elif operator == 'ne':  # diferente
                            query = query.filter(column != op_value)
                        elif operator == 'like':  # contém
                            query = query.filter(column.ilike(f"%{op_value}%"))
                        elif operator == 'starts_with':  # começa com
                            query = query.filter(column.ilike(f"{op_value}%"))
                        elif operator == 'ends_with':  # termina com
                            query = query.filter(column.ilike(f"%{op_value}"))
                        elif operator == 'is_null':  # é nulo
                            if op_value:
                                query = query.filter(column.is_(None))
                            else:
                                query = query.filter(column.isnot(None))
                else:
                    # Filtro de igualdade simples
                    query = query.filter(column == value)
            
            if limit:
                query = query.limit(limit)
                
            return query.all()

    @classmethod
    def find_with_joins(cls, joins: List[str], filters: Dict[str, Any] = None) -> List['CrudClass']:
        """Busca com joins em relacionamentos"""
        with app.app_context():
            query = db.session.query(cls)
            
            # Adiciona joins
            for join_rel in joins:
                if hasattr(cls, join_rel):
                    query = query.join(getattr(cls, join_rel))
            
            # Aplica filtros se fornecidos
            if filters:
                for key, value in filters.items():
                    # Suporte para filtros em tabelas relacionadas
                    if '.' in key:
                        # Formato: "relationship.column"
                        rel_name, col_name = key.split('.', 1)
                        if hasattr(cls, rel_name):
                            rel_class = getattr(cls, rel_name).property.mapper.class_
                            if hasattr(rel_class, col_name):
                                column = getattr(rel_class, col_name)
                                query = query.filter(column == value)
                    else:
                        # Filtro na tabela principal
                        column = getattr(cls, key, None)
                        if column is not None:
                            query = query.filter(column == value)
            
            return query.all()

    @classmethod
    def count_with_filters(cls, filters: Dict[str, Any] = None) -> int:
        """Conta registros com filtros"""
        with app.app_context():
            query = db.session.query(cls)
            
            if filters:
                for key, value in filters.items():
                    column = getattr(cls, key, None)
                    if column is None:
                        continue
                    
                    if isinstance(value, list):
                        query = query.filter(column.in_(value))
                    elif isinstance(value, dict):
                        # Aplica operadores como em find_multiple
                        for operator, op_value in value.items():
                            if operator == 'gt':
                                query = query.filter(column > op_value)
                            elif operator == 'gte':
                                query = query.filter(column >= op_value)
                            elif operator == 'lt':
                                query = query.filter(column < op_value)
                            elif operator == 'lte':
                                query = query.filter(column <= op_value)
                            elif operator == 'ne':
                                query = query.filter(column != op_value)
                            elif operator == 'like':
                                query = query.filter(column.ilike(f"%{op_value}%"))
                    else:
                        query = query.filter(column == value)
            
            return query.count()

    @classmethod
    def find_raw_query(cls, raw_filters: str, params: Dict[str, Any] = None) -> List['CrudClass']:
        """Executa consulta com SQL raw personalizado"""
        with app.app_context():
            query = db.session.query(cls)
            
            if raw_filters:
                query = query.filter(db.text(raw_filters))
                if params:
                    query = query.params(**params)
            
            return query.all()

    @classmethod
    def find_by(cls, **kwargs) -> Optional['CrudClass']:
        """Busca um registro pelos atributos especificados"""
        with app.app_context():
            return db.session.query(cls).filter_by(**kwargs).first()

    @classmethod
    def find_all_by(cls, **kwargs) -> List['CrudClass']:
        """Busca todos os registros pelos atributos especificados"""
        with app.app_context():
            return db.session.query(cls).filter_by(**kwargs).all()

    def as_dict(self) -> Dict[str, Any]:
        """
        Converte a instância do modelo para dicionário.
        Sobrescreva este método nas suas classes modelo para serialização customizada.
        """
        return {k: v for k, v in self.__dict__.items() if not k.startswith('_')}