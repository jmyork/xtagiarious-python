from .Admin import Admin
from .AdminPassWord import AdminPassWord
from .ProjectRoute import ProjectRoute
from .ProjectTable import ProjectTable
from .ProjectTableField import ProjectTableField
from .User import User
from .UserPassWord import UserPassWord
from .UserProject import UserProject


_models_details=[
    {
        "model":Admin,
        "foreign_keys":[]
    },
    {"model":AdminPassWord,"foreign_keys":[{"model":Admin,"field":"admin_id"}]},
    {"model":ProjectRoute,"foreign_keys":[{"model":UserProject,"field":"user_project_id"}]},
    {"model":ProjectTable,"foreign_keys":[{"model":UserProject,"field":"user_project_id"}]},
    {"model":ProjectTableField,"foreign_keys":[{"model":ProjectTable,"field":"project_table_id"}]},
    {"model":User,"foreign_keys":[]},
    {"model":UserProject,"foreign_keys":[{"model":User,"field":"user_id"}]},
    {"model":UserPassWord,"foreign_keys":[{"model":User,"field":"user_id"}]}
]