# import json
# import os
# from uuid import UUID
from dotenv import load_dotenv
from Utils.ImportUtils.FlaskImports import Flask, SQLAlchemy
from config import Config

# Carrega variáveis de ambiente PRIMEIRO
load_dotenv()
# Configuração da aplicação Flask
app = Flask(__name__)
app.config.from_object(Config)
db = SQLAlchemy(app)

# Importar triggers
try:
    from App.Triggers.__ExportTriggers import _triggers
    print("✅ Triggers importados com sucesso")
except ImportError as e:
    print(f"⚠️  Erro ao importar triggers: {e}")


def create_db():
    """Configuração de bancos de dados"""
    try:
        with app.app_context():
            db.create_all()
    except Exception as e:
        print(f"🔥 ERRO no banco: {str(e)}")
        raise


def create_app():
    """Factory function que cria e configura a aplicação Flask"""
    # Inicializar a aplicação com middleware

    try:
        from App.Routes._ExportRoutes import _routes
        for bp in _routes:
            print(bp.url_prefix)
            app.register_blueprint(bp)
        print(f"✅ {len(_routes)} blueprints registrados com sucesso")
    except ImportError as e:
        print(f"⚠️  Erro ao importar rotas: {e}")
    except Exception as e:
        print(f"❌ Erro ao registrar blueprints: {e}")
    
    return app


def run_app():
    """Executa a aplicação Flask"""
    app_instance = create_app()
    create_db()
    app_instance.run(host=app.config["HOST"], port=app.config["PORT"], debug=app.config["DEBUG_MODE"], threaded=True)



# Exportar para uso em outros módulos
__all__ = [
    "db", 
    "app",
    "create_app",
    "run_app"
]


if __name__ == '__main__':
    run_app()