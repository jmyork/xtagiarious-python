from Utils.ImportUtils.BaseDBImports import (
    Integer, String, Boolean, Float, Date,
    DateTime, Enum, Numeric
)
from decimal import Decimal, InvalidOperation
from datetime import date, datetime
import re

EMAIL_REGEX = re.compile(r"^[\w\.-]+@[\w\.-]+\.\w+$")
PHONE_REGEX = re.compile(r"^\+?\d{7,15}$")
IBAN_REGEX = re.compile(r"^[A-Z]{2}[0-9]{2}[A-Z0-9]{1,30}$")
PASSPORT_REGEX = re.compile(r"^[A-Z0-9]{5,20}$")  # Simplificação


class SQLAlchemyValidator:
    def __init__(self, table, session):
        self.table = table
        self.columns = {col.name: col for col in table.columns}
        self.session = session

        self.required_fields = {
            name for name, col in self.columns.items()
            if not col.nullable and col.default is None and not col.primary_key
        }

    def validate(self, data: dict, require_required_fields: bool = True, instance_id=None):
        valid_data = {}
        errors = {}

        data_keys = set(data.keys())
        valid_keys = data_keys & self.columns.keys()

        for name in valid_keys:
            col = self.columns[name]
            value = data[name]
            col_type = col.type

            try:
                # Conversões de tipo
                if isinstance(col_type, Integer):
                    if not isinstance(value, int):
                        value = int(value)

                elif isinstance(col_type, Float):
                    if not isinstance(value, float):
                        value = float(value)

                elif isinstance(col_type, Numeric):
                    if not isinstance(value, Decimal):
                        value = Decimal(str(value))
                    decimal_places = -value.as_tuple().exponent
                    if col_type.scale is not None and decimal_places > col_type.scale:
                        raise ValueError(
                            f"Maximum of {col_type.scale} decimal places allowed"
                        )

                elif isinstance(col_type, String):
                    if not isinstance(value, str):
                        raise ValueError("Value is not a string")
                    if col_type.length and len(value) > col_type.length:
                        raise ValueError(f"Maximum length is {col_type.length}")

                elif isinstance(col_type, Boolean):
                    if isinstance(value, str):
                        value = value.lower() in ['true', '1', 'yes']
                    elif not isinstance(value, bool):
                        value = bool(value)

                elif isinstance(col_type, Date):
                    if isinstance(value, str):
                        value = date.fromisoformat(value)
                    elif not isinstance(value, date):
                        raise ValueError("Invalid date format")

                elif isinstance(col_type, DateTime):
                    if isinstance(value, str):
                        value = datetime.fromisoformat(value)
                    elif not isinstance(value, datetime):
                        raise ValueError("Invalid datetime format")

                elif isinstance(col_type, Enum):
                    if value not in col_type.enums:
                        raise ValueError(f"Invalid value. Expected one of: {col_type.enums}")

                # Verificação de unicidade
                if col.unique:
                    query = self.session.query(self.table).filter(getattr(self.table, name) == value)
                    if instance_id:  # em caso de update
                        query = query.filter(self.table.id_ != instance_id)
                    if query.first():
                        raise ValueError(f"{name} must be unique.")

                valid_data[name] = value

            except (ValueError, TypeError, InvalidOperation) as e:
                errors[name] = str(e)

        if require_required_fields:
            missing = self.required_fields - data_keys
            for name in missing:
                errors[name] = "Required field is missing."

        return valid_data, errors

    def isValidEmail(self, email: str):
        email = email.lower()
        if not EMAIL_REGEX.match(email):
            raise ValueError("Formato de email inválido")

    def isValidPhoneNumber(self, phoneNumber):
        if not PHONE_REGEX.match(phoneNumber):
            raise ValueError("Formato de número de telefone inválido")

    def isValidIBAN(self, IBAN: str):
        if not IBAN_REGEX.match(IBAN):
            raise ValueError("Formato de IBAN inválido")

    def isValidPassport(self, passport: str):
        if not PASSPORT_REGEX.match(passport):
            raise ValueError("Formato de número de passaporte inválido")
