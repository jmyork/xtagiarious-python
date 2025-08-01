from Utils.Functions.Validations import (
    validate_composite_unique, validate_string, validate_required, validate_foreign_key, ValidationError, validate_in, validate_number_range,
)


from App.Models.ProjectTableField import ProjectTableField
from Utils.bootstrap import db
from App.Models.ProjectTable import ProjectTable
from App.Models.ProjectTableField import AvailableTypes


def validate_project_table_field_create(data, session=None):
    errors = []
    session = session or db.session
    # Validar name
    try:
        data['name'] = validate_string(
            data.get('name'), 'name', min_length=3, max_length=100
        )
    except ValidationError as e:
        errors.append(str(e))

    # Validar is_required
    try:
        if 'is_required' in data:
            if not isinstance(data['is_required'], bool):
                raise ValidationError("is_required must be a boolean")
    except ValidationError as e:
        errors.append(str(e))

    # Validar is_unique
    try:
        if 'is_unique' in data:
            if not isinstance(data['is_unique'], bool):
                raise ValidationError("is_unique must be a boolean")
    except ValidationError as e:
        errors.append(str(e))

    # Validar project_table_id
    try:
        validate_required(data.get("project_table_id"),"project_table_id")
        
        data['project_table_id'] = validate_foreign_key(
            data.get('project_table_id'), ProjectTable, 'project_table_id', session=session
        )
    except ValidationError as e:
        errors.append(str(e))

    # Validar min
    try:
        if 'min' in data:
            data['min'] = validate_number_range(
                data.get('min'), 'min'
            )
    except ValidationError as e:
        errors.append(str(e))

    # Validar max
    try:
        if 'max' in data:
            data['max'] = validate_number_range(
                data.get('max'), 'max',
            )
    except ValidationError as e:
        errors.append(str(e))

    # Validar foreign_table
    try:
        if 'foreign_table' in data:
            data["foreign_table"]=validate_foreign_key(data.get("foreign_table"),ProjectTable,"foreign_table")
    except ValidationError as e:
        errors.append(str(e))

    # Validar field_type
    try:
        if 'field_type' in data:
            data['field_type'] = validate_in(
                data.get('field_type'),[e.value for e in AvailableTypes], 'field_type',AvailableTypes
            )

    except ValidationError as e:
        errors.append(str(e))

    # Validar chaves únicas compostas
    try:
        validate_composite_unique(ProjectTableField,field_values={"name":data.get("name"),"project_table_id":data.get("project_table_id")},exclude_id=data.get("project_table_id"),session=session)

    except ValidationError as e:
        errors.append(str(e))

    if errors:
        raise ValidationError(errors)

    return data

def validate_project_table_field_update(data, project_table_field_id, session=None):
    errors = []
    session = session or db.session

    # Validar name
    try:
        if 'name' in data:
            data['name'] = validate_string(
                data.get('name'), 'name', min_length=3, max_length=100
            )
    except ValidationError as e:
        errors.append(str(e))

    # Validar is_required
    try:
        if 'is_required' in data:
            if not isinstance(data['is_required'], bool):
                raise ValidationError("is_required must be a boolean")
    except ValidationError as e:
        errors.append(str(e))

    # Validar is_unique
    try:
        if 'is_unique' in data:
            if not isinstance(data['is_unique'], bool):
                raise ValidationError("is_unique must be a boolean")
    except ValidationError as e:
        errors.append(str(e))

    # Validar min
    try:
        if 'min' in data:
            data['min'] = validate_number_range(
                data.get('min'), 'min'
            )
    except ValidationError as e:
        errors.append(str(e))

    # Validar max
    try:
        if 'max' in data:
            data['max'] = validate_number_range(
                data.get('max'), 'max'
            )
    except ValidationError as e:
        errors.append(str(e))

    # Validar foreign_table
    try:
        if 'foreign_table' in data:
            data["foreign_table"]=validate_foreign_key(data.get("foreign_table"),ProjectTable,"foreign_table")
    except ValidationError as e:
        errors.append(str(e))

    # Validar field_type
    try:
        if 'field_type' in data:
            data['field_type'] = validate_in(
                data.get('field_type'), [e.value for e in AvailableTypes], 'field_type',AvailableTypes
            )
    except ValidationError as e:
        errors.append(str(e))

    # Validar chaves únicas compostas
    try:
        validate_composite_unique(ProjectTableField,field_values={"name":data.get("name"),"project_table_id":data.get("project_table_id")},exclude_id=data.get("project_table_id"),session=session)

    except ValidationError as e:
        errors.append(str(e))

    if errors:
        raise ValidationError(errors)

    return data

 