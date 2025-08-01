from App.Models.ProjectTable import ProjectTable
from App.Models.User import User
from App.Models.UserProject import UserProject
from App.Models.ProjectTableField import ProjectTableField
from Utils.ImportUtils.FlaskImports import g,request
from  Utils.bootstrap import  db

# check if current user is the current owner
def is_user_project(user_project:UserProject)->bool:
    return user_project.user_id == g.user.user_id

# check if  current user is admin
def is_user_admin()->bool:
    return g.user.is_admin

# check if a table deserves to a project
def is_user_table(user_project:UserProject,table:ProjectTable):
    result= is_user_project(user_project)  and user_project.id_==table.user_project_id
    return result is not None

# check if  a user is the owner of the project that have some field
def is_user_table_field(field:ProjectTableField)->bool:
    result=db.session.query(User).join(UserProject,UserProject.user_id==User.id_).join(ProjectTable,ProjectTable.user_project_id==UserProject.id_).join(ProjectTableField,ProjectTableField.project_table_id==ProjectTable.id_)\
        .filter(field.id_==field.id_,User.id_==g.user.user_id).first()
    return  result is not None