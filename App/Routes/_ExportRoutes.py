from .Admin import admin_bp
from .User import user_bp
from .Auth import auth_bp
from .UserProject import user_project_bp
from .ProjectTable import project_table_bp
from .UserPassWord import user_password_bp
from .AdminPassWord import admin_password_bp
from .ProjectTableField import project_table_field_bp
from .ProjectRoute import project_route_bp
from .ProjectNameSpace import project_namespace_bp
from .ProjectRouteParam import project_route_param_bp
from .ProjectRouteQuery import  project_route_query_bp
from  .Build import build_bp
from .ProjectRouteMiddleWare import project_route_middleware_bp
from .ProjectMiddleware import project_middleware_bp
_routes=[admin_bp,user_bp,user_project_bp,user_password_bp,admin_password_bp,auth_bp,project_table_bp,project_table_field_bp,project_route_bp,project_namespace_bp,project_route_query_bp,project_route_param_bp,build_bp,project_middleware_bp,project_route_middleware_bp]