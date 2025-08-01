from pydantic import BaseModel, validator
from typing import List, Optional,Set

class Field(BaseModel):
    name: str
    type: str
    required: bool = False
    min: Optional[int] = 0
    max: Optional[int] = 0
    unique: Optional[bool] = False
    # primary_key: Optional[bool] = False  # Indica se o campo é uma chave primária
    foreign_key: Optional[str] = None  # Indica se o campo é uma chave estrangeira e referencia qual campo, somente vem o nome da tabela, este campo sempre aponta para a chave primaria que por sinal sempre terá o mesmo nome,  id_, quando se coloca como chave estrangeira, ignora-se o tipo colocado aqui em caso de inteiro já que por padraão todas as chaves serão uuid!

    @validator('type', pre=True, always=True)
    def validate_type(cls, v, values, **kwargs):
        available_types = kwargs.get('available_types', [])
        if v not in available_types:
            raise ValueError(f"Type must be one of {available_types}")
        return v

class Table(BaseModel):
    table: str
    fields: List[Field]

    @validator('fields')
    def validate_primary_key(cls, fields):
        primary_keys = [field for field in fields if field.primary_key]
        if len(primary_keys) == 0:
            raise ValueError("Each table must have one primary key.")
        return fields

class Schema(BaseModel):
    tables: Set[Table]
    available_types: Set[str] = [
        "integer", "decimal", "float", "string", "boolean", "uuid", "enum", "email", "username", "password"
    ]

    @validator('tables', each_item=True)
    def validate_fields(cls, table, values, **kwargs):
        for field in table.fields:
            field.available_types = values.get('available_types', [])
        return table
