from Utils.Functions.Validations import (
    validate_string, validate_required, validate_foreign_key,
    validate_unique, ValidationError
)
from Utils.bootstrap import db
from App.Models.ProjectTable import ProjectTable
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import List, Optional, Dict, Any, Set
import json

# Modelo Pydantic V2 para campos da tabela
class TableField(BaseModel):
    name: str
    type: str
    required: bool = Field(default=False)
    min: Optional[int] = Field(default=None)
    max: Optional[int] = Field(default=None)
    unique: Optional[bool] = Field(default=False)
    foreign_key: Optional[str] = Field(default=None, description="Nome da tabela referenciada")

    @field_validator('type')
    def validate_type(cls, v: str) -> str:
        available_types = {
            "integer", "decimal", "float", "string",
            "boolean", "uuid", "enum", "email", "username", "password"
        }
        if v not in available_types:
            raise ValueError(f"Type must be one of: {available_types}")
        return v

    @field_validator('max')
    def validate_min_max(cls, v: Optional[int], info) -> Optional[int]:
        min_val = info.data.get('min')
        if v is not None and min_val is not None and v < min_val:
            raise ValueError("max must be greater than or equal to min")
        return v

# Modelo Pydantic V2 para a tabela única com suporte a chaves únicas compostas
class SingleTableSchema(BaseModel):
    name: Optional[str]
    fields: (List[TableField])
    unique_constraints: Optional[List[List[str]]] = Field(
        default_factory=list,
        description="List of unique constraint groups (composite keys)"
    )

    @field_validator('fields')
    def validate_fields(cls, v: List[TableField]) -> List[TableField]:
        if not v:
            raise ValueError("At least one field must be defined")
        
        field_names = [field.name for field in v]
        if len(field_names) != len(set(field_names)):
            raise ValueError("Field names must be unique within a table")
        return v

    @model_validator(mode='after')
    def validate_unique_constraints(self):
        field_names = {field.name for field in self.fields}
        
        # Validar restrições únicas compostas
        for constraint in self.unique_constraints: # type: ignore
            if not isinstance(constraint, list):
                raise ValueError("Unique constraints must be lists of field names")
            
            if len(constraint) < 2:
                raise ValueError("Composite unique constraints must include at least 2 fields")
            
            for field_name in constraint:
                if field_name not in field_names:
                    raise ValueError(f"Field '{field_name}' in unique constraint does not exist")
        
        # Validar restrições únicas individuais
        for field in self.fields:
            if field.unique and field.name in [name for constraint in self.unique_constraints for name in constraint]: # type: ignore
                raise ValueError(f"Field '{field.name}' cannot have both individual unique constraint and be part of composite constraint")
        
        return self

# Função para validar o schema da tabela única
def validate_single_table_schema(value: Any, field_name: str, user_project_id: str) -> Dict:
    try:
        # Se for string, converte para dict
        if isinstance(value, str):
            try:
                value = json.loads(value)
            except json.JSONDecodeError:
                raise ValidationError(f"{field_name}: Invalid JSON format")
        
        # Valida usando o modelo Pydantic V2
        schema = SingleTableSchema.model_validate(value)
        schema_dict = schema.model_dump()
        
        # Verificar chaves estrangeiras
        for field in schema.fields:
            if field.foreign_key:
                # Verificar se a tabela referenciada existe no mesmo projeto
                ref_table = db.session.query(ProjectTable).filter(
                    ProjectTable.name == field.foreign_key,
                    ProjectTable.user_project_id == user_project_id
                ).first()
                
                if not ref_table:
                    raise ValidationError(
                        f"Referenced table '{field.foreign_key}' does not exist in this project"
                    )
        
        return schema_dict
    except ValidationError:
        raise  # Re-raise our custom ValidationError
    # except Exception as e:
    #     errors = [f"{'.'.join(str(loc) for loc in err['loc'])}: {err['msg']}" for err in e.errors()]
    #     raise ValidationError(f"{field_name}: Invalid schema - {', '.join(errors)}")
    except Exception as e:
        raise ValidationError(f"{field_name}: {str(e)}")

# Validador principal para registro de tabela única com chaves compostas
def validate_single_table_register(data: Dict) -> Dict:
    errors = []
    validated_schema = None
    
    # Validar name
    try:
        data['name'] = validate_string(
            data.get('name'), 'name', 
            min_length=3, max_length=100,
            custom_messages={
                'required': "Table name is required",
                'min_length': "Table name must be at least 3 characters",
                'max_length': "Table name cannot exceed 100 characters"
            }
        )
    except ValidationError as e:
        errors.append(str(e))
    
    # Validar user_project_id
    try:
        from App.Models.UserProject import UserProject
        data['user_project_id'] = validate_foreign_key(
            data.get('user_project_id'), 
            UserProject, 
            'user_project_id', 
            custom_message="Invalid project reference"
        )
    except ValidationError as e:
        errors.append(str(e))
    except ImportError:
        errors.append("Could not import UserProject model")
    
    # Validar schema da tabela
    if 'table' in data and 'user_project_id' in data and not errors:
        try:
            validate_required(data.get('table'), 'table',
                             custom_message="Table schema is required")
            validated_schema = validate_single_table_schema(
                data.get('table'), 
                'table',
                user_project_id=data.get('user_project_id') # type: ignore
            )
            data['table'] = validated_schema
            validated_schema["name"]=data.get("name")
            # Verificar correspondência de nomes
            if 'name' in data:
                if validated_schema.get('name') != data['name']:
                    errors.append("Table name in schema must match the main table name")
        except ValidationError as e:
            errors.append(str(e))
    else:
        if 'table' not in data:
            errors.append("Schema is required")
    
    # Verificar unicidade do nome da tabela no projeto
    if 'name' in data and 'user_project_id' in data and not errors:
        try:
            validate_unique(
                value=data['name'],
                model_class=ProjectTable,
                field_name='name',
                session=db.session,
                custom_message=f"A table with name '{data['name']}' already exists in this project",
                # additional_filters={'user_project_id': data['user_project_id']}
            )
        except ValidationError as e:
            errors.append(str(e))
    
    if errors:
        raise ValidationError(errors)
    
    return data

# Validador para atualização de tabela única com chaves compostas
def validate_single_table_update(data: Dict, table_id: str) -> Dict:
    errors = []
    validated_schema = None
    
    # Obter a tabela atual
    current_table = db.session.get(ProjectTable, table_id)
    if not current_table:
        raise ValidationError("Table not found")
    
    # Validar name (se fornecido)
    if 'name' in data:
        try:
            data['name'] = validate_string(
                data.get('name'), 'name',
                min_length=3, max_length=100,
                custom_messages={
                    'required': "Table name is required",
                    'min_length': "Table name must be at least 3 characters",
                    'max_length': "Table name cannot exceed 100 characters"
                }
            )
            
            # Verificar se o nome foi alterado
            if data['name'] != current_table.name:
                validate_unique(
                    value=data['name'],
                    model_class=ProjectTable,
                    field_name='name',
                    session=db.session,
                    current_id=table_id,
                    custom_message=f"A table with name '{data['name']}' already exists in this project",
                )
        except ValidationError as e:
            errors.append(str(e))
    
    # Validar table schema (se fornecido)
    if 'table' in data:
        try:
            validate_required(data.get('table'), 'table',
                           custom_message="Table schema is required")
            validated_schema = validate_single_table_schema(
                data.get('table'), 
                'table',
                user_project_id=current_table.user_project_id # type: ignore
            )
            data['table'] = validated_schema
            
            # Verificar consistência do nome
            expected_name = data.get('name', current_table.name)
            if validated_schema.get('name') != expected_name:
                errors.append("Table name in schema must match the main table name")
        except ValidationError as e:
            errors.append(str(e))
    
    # Validar user_project_id (não pode ser alterado)
    if 'user_project_id' in data and data['user_project_id'] != current_table.user_project_id:
        errors.append("Cannot change the associated project of an existing table")
    
    if errors:
        raise ValidationError(errors)
    
    return data