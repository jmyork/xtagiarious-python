import os
import json
from typing import Dict, List, Any
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from jinja2 import Template
from enum import Enum

from App.Models.ProjectRoute import ProjectRoute
from App.Models.UserProject import UserProject

class ProjectGenerator:
    def __init__(self, db_session,base):
        self.db_session = db_session
        self.base_path ="###GeneratedProject/"+base
        
    def generate_project(self, user_project_id: str):
        """Gera um projeto Flask completo baseado nos dados do banco"""
        
        # Criar estrutura de pastas
        self._create_project_structure()
        
        # Obter dados do projeto
        project_data = self._get_project_data(user_project_id)
        
        # Gerar modelos SQLAlchemy
        self._generate_models(project_data['tables'])
        
        # Gerar rotas Flask
        self._generate_routes(project_data['routes'], project_data['tables'])
        
        # Gerar arquivo principal da aplicação
        self._generate_app_file(project_data)
        
        # Gerar requirements.txt
        self._generate_requirements()
        
        print(f"Projeto gerado em: {self.base_path}")
    
    def _create_project_structure(self):
        """Cria a estrutura de pastas do projeto"""
        folders = [
            self.base_path,
            f"{self.base_path}/Models",
            f"{self.base_path}/Routes",
            f"{self.base_path}/Utils",
            f"{self.base_path}/Config",
            f"{self.base_path}/Triggers",
            f"{self.base_path}/Seeders",
            f"{self.base_path}/Validators",
            f"{self.base_path}/Middlewares",
            f"{self.base_path}/ErrorsHandling",
            f"{self.base_path}/Listeners",
        ]
        
        for folder in folders:
            os.makedirs(folder, exist_ok=True)
    
    def _get_project_data(self, user_project_id: str) -> Dict:
        """Obtém todos os dados necessários do projeto"""
        
        # Buscar tabelas do projeto
        tables_query = """
        SELECT pt.id_, pt.name, pt.description, pt.uniComposes
        FROM project_table pt
        WHERE pt.user_project_id = :user_project_id
        """
        
        tables = self.db_session.execute(text(tables_query), {"user_project_id": user_project_id}).fetchall()
        
        project_data = {
            'tables': {},
            'routes': [],
            'namespaces': []
        }
        
        # Para cada tabela, buscar os campos
        for table in tables:
            table_id = table.id_
            table_name = table.name
            
            # Buscar campos da tabela
            fields_query = """
            SELECT ptf.name, ptf.is_required, ptf.is_unique, ptf.field_type,
                   ptf.min, ptf.max, ptf.enum_allowed_values, ptf.foreign_table
            FROM project_table_field ptf
            WHERE ptf.project_table_id = :table_id
            """
            
            fields = self.db_session.execute(text(fields_query), {"table_id": table_id}).fetchall()
            
            project_data['tables'][table_name] = {
                'id': table_id,
                'name': table_name,
                'description': table.description,
                'uniComposes': table.uniComposes,
                'fields': [dict(field._mapping) for field in fields]
            }
        
        # Buscar rotas
        # routes_query = """
        # SELECT pr.name, pr.description, pr.action, pr.table
        # FROM project_route pr
        # WHERE pr.user_project_id = :user_project_id
        # """
        
        routes = self.db_session.query(ProjectRoute).filter(ProjectRoute.user_project_id==user_project_id)
        project_data['routes'] = [dict(route._mapping) for route in routes]
        
        return project_data
    
    def _generate_models(self, tables: Dict):
        """Gera os modelos SQLAlchemy"""
        
        model_template = Template("""
from sqlalchemy import Column, String, Integer, Float, Boolean, Text, JSON, ForeignKey, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid
from enum import Enum

Base = declarative_base()

{% for table_name, table_data in tables.items() %}
class {{ table_name|title }}(Base):
    __tablename__ = "{{ table_name.lower() }}"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    {% for field in table_data.fields %}
    {{ field.name }} = Column({{ self._get_sqlalchemy_type(field.field_type) }}{% if field.is_required %}, nullable=False{% endif %}{% if field.is_unique %}, unique=True{% endif %})
    {% endfor %}
    
    {% if table_data.uniComposes %}
    __table_args__ = (
        {% for constraint in table_data.uniComposes %}
        UniqueConstraint({{ constraint|join(', ') }}, name='uq_{{ table_name }}_{{ loop.index }}'),
        {% endfor %}
    )
    {% endif %}

{% endfor %}
""")
        
        models_content = model_template.render(tables=tables, self=self)
        
        with open(f"{self.base_path}/models/models.py", "w") as f:
            f.write(models_content)
    
    def _get_sqlalchemy_type(self, field_type: str) -> str:
        """Converte o tipo do campo para tipo SQLAlchemy"""
        type_mapping = {
            'integer': 'Integer',
            'decimal': 'Float',  # ou DECIMAL se precisar de precisão
            'float': 'Float',
            'string': 'String(255)',
            'text': 'Text',
            'boolean': 'Boolean',
            'uuid': 'UUID(as_uuid=True)',
            'enum': 'String(50)',  # Será customizado depois
            'email': 'String(255)',
            'username': 'String(100)',
            'password': 'String(255)'
        }
        
        return type_mapping.get(field_type, 'String(255)')
    
    def _generate_routes(self, routes: List, tables: Dict):
        """Gera as rotas Flask"""
        
        route_template = Template("""
from flask import Blueprint, request, jsonify
from sqlalchemy.orm import sessionmaker
from App.Models.models import {{ tables.keys()|join(', ') }}
from utils.database import get_db_session

{% for route in routes %}
{{ route.name }}_bp = Blueprint('{{ route.name }}', __name__)

@{{ route.name }}_bp.route('/{{ route.name }}', methods=['{{ route.action }}'])
def {{ route.name }}_handler():
    db_session = get_db_session()
    
    try:
        {% if route.action == 'GET' %}
        # Implementar lógica GET
        {% set table_info = route.table %}
        {% if table_info %}
        results = db_session.query({{ table_info.keys()|first|title }}).all()
        return jsonify([{
            {% for field in tables[table_info.keys()|first].fields %}
            '{{ field.name }}': getattr(item, '{{ field.name }}'),
            {% endfor %}
        } for item in results])
        {% endif %}
        
        {% elif route.action == 'POST' %}
        # Implementar lógica POST
        data = request.get_json()
        {% set table_info = route.table %}
        {% if table_info %}
        new_item = {{ table_info.keys()|first|title }}(
            {% for field in tables[table_info.keys()|first].fields %}
            {{ field.name }}=data.get('{{ field.name }}'),
            {% endfor %}
        )
        db_session.add(new_item)
        db_session.commit()
        return jsonify({'message': 'Created successfully'}), 201
        {% endif %}
        
        {% elif route.action == 'PUT' %}
        # Implementar lógica PUT
        data = request.get_json()
        item_id = request.args.get('id')
        {% set table_info = route.table %}
        {% if table_info %}
        item = db_session.query({{ table_info.keys()|first|title }}).filter_by(id=item_id).first()
        if item:
            {% for field in tables[table_info.keys()|first].fields %}
            if '{{ field.name }}' in data:
                setattr(item, '{{ field.name }}', data['{{ field.name }}'])
            {% endfor %}
            db_session.commit()
            return jsonify({'message': 'Updated successfully'})
        return jsonify({'error': 'Item not found'}), 404
        {% endif %}
        
        {% elif route.action == 'DELETE' %}
        # Implementar lógica DELETE
        item_id = request.args.get('id')
        {% set table_info = route.table %}
        {% if table_info %}
        item = db_session.query({{ table_info.keys()|first|title }}).filter_by(id=item_id).first()
        if item:
            db_session.delete(item)
            db_session.commit()
            return jsonify({'message': 'Deleted successfully'})
        return jsonify({'error': 'Item not found'}), 404
        {% endif %}
        {% endif %}
        
    except Exception as e:
        db_session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        db_session.close()

{% endfor %}
""")
        
        routes_content = route_template.render(routes=routes, tables=tables)
        
        with open(f"{self.base_path}/routes/routes.py", "w") as f:
            f.write(routes_content)
    
    def _generate_app_file(self, project_data: Dict):
        """Gera o arquivo principal da aplicação Flask"""
        
        app_template = Template("""
from flask import Flask
from App.Models.models import Base
from App.Routes.routes import *
from utils.database import engine
from config.config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Criar tabelas
    Base.metadata.create_all(engine)
    
    # Registrar blueprints
    {% for route in project_data.routes %}
    app.register_blueprint({{ route.name }}_bp, url_prefix='/api')
    {% endfor %}
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
""")
        
        app_content = app_template.render(project_data=project_data)
        
        with open(f"{self.base_path}/app.py", "w") as f:
            f.write(app_content)
    
    def _generate_requirements(self):
        """Gera o arquivo requirements.txt"""
        requirements = """
Flask==2.3.3
SQLAlchemy==2.0.21
psycopg2-binary==2.9.7
Jinja2==3.1.2
python-dotenv==1.0.0
"""
        
        with open(f"{self.base_path}/requirements.txt", "w") as f:
            f.write(requirements.strip())
    
    def _generate_database_utils(self):
        """Gera utilitários de banco de dados"""
        
        db_utils = """
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from config.config import Config

engine = create_engine(Config.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db_session():
    return SessionLocal()
"""
        
        with open(f"{self.base_path}/utils/database.py", "w") as f:
            f.write(db_utils)
    
    def _generate_config(self):
        """Gera arquivo de configuração"""
        
        config_content = """
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://user:password@localhost/dbname')
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-here')
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
"""
        
        with open(f"{self.base_path}/config/config.py", "w") as f:
            f.write(config_content)

# # Exemplo de uso
# def main():
#     # Configurar conexão com o banco
#     from Utils.bootstrap import db
    
#     generator = ProjectGenerator(db.session,"base")
    
#     # Gerar projeto para um user_project_id específico
#     user_project_id = "your-user-project-id-here"
#     generator.generate_project(user_project_id)

# if __name__ == "__main__":
#     main()