from App.Checkers.main import is_user_project
from App.Models.ProjectTableField import ProjectTableField
from App.Validators.ProjectTableField import validate_project_table_field_create
from Utils.Functions.Crud import AdvancedCrud
from Utils.Functions.Generic import model_to_dict
from App.Middlewares.AutenticateResource import token_required

from App.Models.ProjectTable import ProjectTable
from Utils.ImportUtils.FlaskImports import jsonify,Blueprint,request,g
from Utils.ValidationError import ValidationError
from App.Models.UserProject import UserProject
from App.Validators.ProjectTable import validate_project_table_create, validate_project_table_update
from Utils.bootstrap import app,db
from Utils.request_data import get_all_request_body
project_table_bp = Blueprint('project_table', __name__, url_prefix='/project_tables')
project_table_crud = AdvancedCrud(ProjectTable)
project_table_field_crud = AdvancedCrud(ProjectTableField)

# Rotas para UserProject
@project_table_bp.post('/<string:user_project_id>')
@token_required
def create_project_table(user_project_id):
    # Authorization and project validation
    project = project_table_crud.get(user_project_id)
    if not project or not is_user_project(project):
        return jsonify({"message": "Project Not Found"}), 403
    print("presenting ",g.user)
    db.session.begin_nested()
    try:
        data = get_all_request_body(request)
        
        # Validate top-level structure
        if "tables" not in data or not isinstance(data["tables"], list):
            return jsonify({"message": "Request must contain 'tables' array"}), 400
        
        # Pre-validation: Check all tables and fields before processing
        for table_data in data["tables"]:
            if "name" not in table_data:
                return jsonify({"message": "Table name is required"}), 400
            if "fields" not in table_data or not isinstance(table_data["fields"], list):
                return jsonify({"message": "Each table must have a 'fields' array"}), 400
                
            for field in table_data["fields"]:
                if not isinstance(field, dict):
                    return jsonify({"message": "Fields must be objects"}), 400
        
        # Create tables and resolve foreign keys
        name_id_map = {}  # Maps table names to their IDs for reference resolution
        created_tables = []
        
        # First pass: Create all tables (without foreign key resolution)
        for table_data in data["tables"]:
            # Prepare table data
            table_payload = {
                "name": table_data["name"],
                "user_project_id": user_project_id,
                "description": table_data.get("description", ""),
                "uniComposes": table_data.get("uniComposes", []),
                "enabled": True
            }
            
            # Create table
            validated_table = validate_project_table_create(table_payload)
            table = project_table_crud.create(validated_table, commit=False)
            db.session.add(table)
            db.session.flush()  # Get ID without committing
            
            # Store mapping for foreign key resolution
            name_id_map[table_data["name"]] = table.id_
            created_tables.append(table)
        
        # Second pass: Create fields with resolved foreign keys
        for table_data, table in zip(data["tables"], created_tables):
            for field_data in table_data["fields"]:
                # Resolve foreign table references
                if "foreign_table" in field_data:
                    foreign_table_name = field_data["foreign_table"]
                    
                    # Check if referenced table exists in this batch
                    if foreign_table_name in name_id_map:
                        field_data["foreign_table"] = name_id_map[foreign_table_name]
                    else:
                        # Check if table exists in database
                        existing_table = ProjectTable.query.filter_by(
                            name=foreign_table_name,
                            user_project_id=user_project_id
                        ).first()
                        
                        if not existing_table:
                            db.session.rollback()
                            return jsonify({
                                "error": f"Referenced table '{foreign_table_name}' not found"
                            }), 400
                            
                        field_data["foreign_table"] = existing_table.id_
                
                # Create field
                field_payload = {
                    **field_data,
                    "project_table_id": table.id_,
                    "enabled": True
                }
                
                validated_field = validate_project_table_field_create(field_payload)
                field_obj = project_table_field_crud.create(validated_field, commit=False)
                db.session.add(field_obj)
        
        # Final commit
        db.session.commit()
        
        # Prepare response
        response_data = []
        for table in created_tables:
            table_dict = model_to_dict(table, ["user_id"])
            table_dict["fields"] = [
                model_to_dict(field) 
                for field in table.fields
            ]
            response_data.append(table_dict)
        
        return jsonify({
            "message": "Tables created successfully",
            "count": len(created_tables),
            "data": response_data
        }), 201

    except KeyError as e:
        db.session.rollback()
        return jsonify({"error": f"Missing key: {str(e)}"}), 400
    except Exception as e:
        db.session.rollback()
        app.logger.exception("Error creating tables")
        return jsonify({"error": "Internal server error"}), 500

@project_table_bp.route('/<string:id>', methods=['PUT'])
@token_required
def update_project_table(id):
    try:
        data = get_all_request_body(request)
        with app.app_context():
            validated_data = validate_project_table_update(data, id)
            project = project_table_crud.update(id, validated_data)
            # adicionar o que foi retornado na sessão atual
            db.session.add(project)
            db.session.refresh(project)

            if project:
                return jsonify({"message":"Datas Updated Successfully","data": model_to_dict(project)}), 200
            return jsonify({"error": "Project not found"}), 404

    except Exception as e:
        raise e

@project_table_bp.route('/<string:id>', methods=['DELETE'])
@token_required
def delete_project_table(id):
    try:
        
        result = project_table_crud.delete(id)
        if result:
            return jsonify({"message": "Project deleted successfully"}), 200
        return jsonify({"error": "Project not found"}), 404
   
    except Exception as e:
        raise e

@project_table_bp.route('/<string:id>', methods=['GET'])
@token_required
def get_project_table(id):
    try:
        with app.app_context():
            
            project = project_table_crud.get(id)
            db.session.add(project)
            db.session.refresh(project)
            if project:
                return jsonify({"message":"Project Data","data":model_to_dict(project)}), 200
            return jsonify({"error": "Project not found"}), 404

    except Exception as e:
        raise e
