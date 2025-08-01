from Utils.ValidationError import ValidationError
from email_validator import validate_email, EmailNotValidError
import re
from Utils.bootstrap import db
from Utils.ImportUtils.BaseDBImports import inspect,and_,NoResultFound

def validate_in(value, allowed_values, field_name, enum_class, custom_message=None):
    """
    Valida que um valor está nos valores permitidos e retorna a instância do enum correspondente.
    
    Args:
        value: O valor a ser validado
        allowed_values: Lista de valores permitidos
        field_name: Nome do campo para mensagens de erro
        enum_class: Classe do enum para retornar a instância
        custom_message: Mensagem de erro personalizada (opcional)
    
    Returns:
        Instância do enum correspondente ao valor
    
    Raises:
        ValidationError: Se o valor não estiver nos valores permitidos
    """
    # Validação básica dos allowed_values
    if not isinstance(allowed_values, list):
        raise ValidationError("allowed_values must be a list")
    
    if not allowed_values:
        raise ValidationError("allowed_values cannot be empty")
    
    # Validação se o valor está nos valores permitidos
    if value not in allowed_values:
        allowed_str = ", ".join(map(str, allowed_values))
        msg = custom_message or f"Invalid value. Allowed values: {allowed_str}"
        raise ValidationError(f"{field_name}: {msg}")
    # Retorna a instância do enum correspondente
    try:
        return enum_class(value)
    except ValueError:
        raise ValidationError(f"{field_name}: Invalid enum value '{value}' for {enum_class.__name__}")


def validate_composite_unique(model_class, field_values, exclude_id=None,session=None,):
    """
    Validates that a combination of field values is unique in the table.

    Args:
        session: SQLAlchemy session for database operations.
        model_class: SQLAlchemy model class to check uniqueness in.
        field_values: Dictionary of field names and values to check uniqueness for.
        exclude_id: Optional ID to exclude from the check (useful for updates).

    Raises:
        ValidationError: If the combination of field values already exists in the table.
    """
    session = session or db.session
    # Create a list of conditions for the query
    
    conditions = [getattr(model_class, field) == value for field, value in field_values.items()]

    # If an ID is provided, exclude it from the query
    if exclude_id is not None:
        primary_key = inspect(model_class).primary_key[0].name
        conditions.append(getattr(model_class, primary_key) != exclude_id)

    # Query the database for existing records with the same field values
    existing_record = session.query(model_class).filter(and_(*conditions)).first()
    

    if existing_record:
        field_names = ", ".join(field_values.keys())
        raise ValidationError(
            f"A record with the same {field_names} already exists in the table."
        )
    


def validate_required(value, field_name, custom_message=None):
    """Validates that a required field is not empty"""
    if value is None or (isinstance(value, str) and not value.strip()):
        msg = custom_message or f"The '{field_name}' field is required"
        raise ValidationError(msg)
    return value


def validate_type(value, expected_type, field_name, custom_message=None):
    """Validates that a value is of the correct type"""
    if not isinstance(value, expected_type):
        type_name = expected_type.__name__
        received_type = type(value).__name__
        msg = custom_message or (
            f"Invalid type for '{field_name}'. "
            f"Expected: {type_name}, Received: {received_type}"
        )
        raise ValidationError(msg)
    return value


def validate_string(value, field_name, min_length=None, max_length=None, 
                   custom_messages=None):
    """
    Validates string fields with length constraints
    custom_messages: dict with optional keys:
        - 'required'
        - 'type'
        - 'min_length'
        - 'max_length'
    """
    messages = custom_messages or {}
    
    try:
        value = validate_required(
            value, 
            field_name, 
            custom_message=messages.get('required')
        )
        
        value = validate_type(
            value, 
            str, 
            field_name, 
            custom_message=messages.get('type')
        )
        
        value = value.strip()
        
        if min_length is not None and len(value) < min_length:
            msg = messages.get('min_length') or (
                f"The '{field_name}' must be at least {min_length} characters"
            )
            raise ValidationError(msg)
        
        if max_length is not None and len(value) > max_length:
            msg = messages.get('max_length') or (
                f"The '{field_name}' cannot exceed {max_length} characters"
            )
            raise ValidationError(msg)
            
        return value
    except ValidationError as e:
        raise ValidationError(f"{field_name}: {str(e)}")

def validate_email_format(value, field_name, custom_message=None):
    """Validates email format using email-validator library"""
    try:
        value = validate_string(
            value, 
            field_name, 
            min_length=5, 
            max_length=255
        )
        
        email_info = validate_email(value, check_deliverability=False)
        return email_info.normalized
    except ValidationError:
        raise  # Re-raise ValidationError from string validation
    except EmailNotValidError as e:
        msg = custom_message or f"Invalid email format: {str(e)}"
        raise ValidationError(f"{field_name}: {msg}")

def validate_password_strength(value, field_name, custom_messages=None):
    """
    Validates password strength with customizable messages
    custom_messages: dict with optional keys:
        - 'length': "Password must be at least 8 characters"
        - 'uppercase': "Must contain uppercase letter"
        - 'lowercase': "Must contain lowercase letter"
        - 'digit': "Must contain a digit"
        - 'special': "Must contain special character"
    """
    messages = custom_messages or {}
    default_messages = {
        'length': "must be at least 8 characters",
        'uppercase': "must contain at least one uppercase letter",
        'lowercase': "must contain at least one lowercase letter",
        'digit': "must contain at least one digit",
        'special': "must contain at least one special character"
    }
    
    final_messages = {**default_messages, **messages}
    
    try:
        value = validate_string(
            value, 
            field_name, 
            min_length=8, 
            max_length=100,
            custom_messages={
                'min_length': final_messages['length'],
                'max_length': final_messages['length']
            }
        )
        
        errors = []
        if not re.search(r"[A-Z]", value):
            errors.append(final_messages['uppercase'])
        if not re.search(r"[a-z]", value):
            errors.append(final_messages['lowercase'])
        if not re.search(r"\d", value):
            errors.append(final_messages['digit'])
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", value):
            errors.append(final_messages['special'])
        
        if errors:
            error_msg = ", ".join(errors)
            raise ValidationError(f"{field_name}: {error_msg}")
        
        return value
    except ValidationError as e:
        raise ValidationError(f"{field_name}: {str(e)}")



def validate_number_range(value, field_name, min_value=None, max_value=None, 
                          custom_messages=None):
    """
    Validates numeric range constraints
    custom_messages: dict with optional keys:
        - 'type': "Must be a number"
        - 'min': "Value too small"
        - 'max': "Value too large"
    """
    messages = custom_messages or {}
    
    if not isinstance(value, (int, float)):
        msg = messages.get('type') or "must be a number"
        raise ValidationError(f"{field_name}: {msg}")
    
    if min_value is not None and value < min_value:
        msg = messages.get('min') or f"must be at least {min_value}"
        raise ValidationError(f"{field_name}: {msg}")
    
    if max_value is not None and value > max_value:
        msg = messages.get('max') or f"cannot exceed {max_value}"
        raise ValidationError(f"{field_name}: {msg}")
    
    return value

def validate_regex(value, pattern, field_name, custom_message=None):
    """Validates a value against a regex pattern"""
    if not re.match(pattern, value):
        msg = custom_message or "has invalid format"
        raise ValidationError(f"{field_name}: {msg}")
    return value


def validate_foreign_key(value, model_class, field_name, session=None, custom_message=None):
    """
    Validates if a foreign key exists in the referenced table
    Args:
        value: The FK value to validate
        model_class: The SQLAlchemy model class being referenced
        field_name: Name of the field being validated (for error message)
        session: SQLAlchemy session (optional, falls back to current session)
        custom_message: Custom error message
    """
    if value is None:  # Allow NULL FKs if column is nullable
        return value
        
    session = session or db.session
    
    try:
        exists = session.query(model_class).filter_by(id_=value).one()
        if exists:
            return value
        else:
            print(value)
            raise ValidationError
    except NoResultFound:
        msg = custom_message or (
            f"Invalid reference: {model_class.__name__} with ID {value} doesn't exist"
        )
        raise ValidationError(f"{field_name}: {msg}")
    except ValidationError:
        msg = custom_message or (
            f"Invalid reference: {model_class.__name__} with ID {value} doesn't exist"
        )
        raise ValidationError(f"{field_name}: {msg}")

def validate_unique(value, model_class, field_name, session=None, 
                   current_id=None, custom_message=None):
    """
    Validates uniqueness of a field value (for both insert and update)
    Args:
        value: The value to check for uniqueness
        model_class: The SQLAlchemy model class
        field_name: Name of the field being validated
        session: SQLAlchemy session (optional)
        current_id: When updating, the ID of the current record to exclude from check
        custom_message: Custom error message
    """
    if value is None:  # Skip check for NULL values
        return value
        
    session = session or db.session
    
    query = session.query(model_class).filter(getattr(model_class, field_name) == value)
    
    # For updates, exclude the current record from the uniqueness check
    if current_id is not None:
        primary_key = inspect(model_class).primary_key[0].name
        query = query.filter(getattr(model_class, primary_key) == current_id)

    if session.query(query.exists()).scalar():
        msg = custom_message or (
            f"The {field_name} '{value}' already exists"
        ) 
        raise ValidationError(f"{field_name}: {msg}")
    
    return value