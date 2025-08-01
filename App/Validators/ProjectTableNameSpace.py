from App.Models.ProjectNameSpace import ProjectNameSpace
from Utils.Functions.Validations import (
    validate_string, validate_required, validate_foreign_key, ValidationError,
    validate_composite_unique, validate_type, validate_in, validate_number_range
)
from App.Models.ProjectTable import ProjectTable
from App.Models.ProjectTableNameSpace import ProjectTableNameSpace
from Utils.bootstrap import db


def validate_project_table_namespace_create(data):
    errors = []
    # Validar 'project_name_space'
    try:
        validate_required(data.get("project_name_space"),"project_name_space")
        
        data['project_name_space'] = validate_foreign_key(
            data.get('project_name_space'), ProjectNameSpace, 'project_name_space', session=db.session
        )
    except ValidationError as e:
        errors.append(str(e))

    # Validar 'refered_table'
    try:
        data['refered_table'] = validate_foreign_key(
            data.get('refered_table'), ProjectTable, 'refered_table', session=db.session
        )
    except ValidationError as e:
        errors.append(str(e))

    # Validar composite unique constraint
    try:
        validate_composite_unique(
            ProjectTableNameSpace,
            {
                'project_name_space': data.get('project_name_space'),
                'refered_table': data.get('refered_table')
            },
            session=db.session
        )
    except ValidationError as e:
        errors.append(str(e))

    if errors:
        raise ValidationError(errors)
    return data

def validate_project_table_namespace_update(data, namespace_id):
    errors = []
    # Validar composite unique constraint se alterar 'project_name_space' ou 'refered_table'
    if ('project_name_space' in data or 'refered_table' in data):
        try:
            validate_composite_unique(
                ProjectTableNameSpace,
                {
                    'project_name_space': data.get('project_name_space', None),
                    'refered_table': data.get('refered_table', None)
                },
                exclude_id=namespace_id,
                session=db.session
            )
        except ValidationError as e:
            errors.append(str(e))

    if errors:
        raise ValidationError(errors)
    return data
