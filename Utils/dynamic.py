import os
import importlib
import inspect
import sys
from pathlib import Path
from flask import Blueprint

def dinamicImportRoute(pathToIterate=".", app=None, recursive=True):
    """
    Importa dinamicamente blueprints de rotas de forma recursiva
    
    Args:
        pathToIterate (str): Caminho para iterar (padrão: diretório atual)
        app (Flask): Instância do Flask para registrar blueprints automaticamente
        recursive (bool): Se deve buscar recursivamente em subdiretórios
    
    Returns:
        list: Lista de blueprints importados
    """
    print(f"🔍 Iniciando busca {'recursiva' if recursive else 'simples'} em: {pathToIterate}")
    
    blueprints = []
    arquivos_processados = []
    
    # Busca arquivos Python recursivamente
    arquivos_python = buscar_arquivos_python(pathToIterate, recursive)
    
    for arquivo_path in arquivos_python:
        try:
            # Converte caminho do arquivo para nome do módulo
            nome_modulo = path_para_modulo(arquivo_path, pathToIterate)
            
            # Pula se já foi processado ou é arquivo especial
            if nome_modulo in arquivos_processados or deve_pular_arquivo(arquivo_path):
                continue
                
            print(f"\n📁 Processando: {arquivo_path}")
            print(f"📦 Módulo: {nome_modulo}")
            
            # Importa o módulo
            modulo = importar_modulo_seguro(nome_modulo, arquivo_path)
            if not modulo:
                continue
                
            arquivos_processados.append(nome_modulo)
            
            # Busca blueprints no módulo
            blueprints_encontrados = buscar_blueprints_no_modulo(modulo, arquivo_path)
            blueprints.extend(blueprints_encontrados)
            
        except Exception as e:
            print(f"⚠️ Erro geral ao processar {arquivo_path}: {e}")
    
    print(f"\n📊 Resumo da busca:")
    print(f"   📄 Arquivos processados: {len(arquivos_processados)}")
    print(f"   📋 Blueprints encontrados: {len(blueprints)}")
    
    # Registra blueprints automaticamente se app foi fornecido
    if app:
        print(f"\n🔧 Registrando blueprints no Flask...")
        for bp_info in blueprints:
            registrar_blueprint(app, bp_info)
    
    return blueprints


def buscar_arquivos_python(caminho, recursive=True):
    """
    Busca todos os arquivos Python no caminho especificado
    """
    arquivos = []
    caminho = Path(caminho).resolve()
    
    if recursive:
        # Busca recursiva usando glob
        for arquivo in caminho.rglob("*.py"):
            arquivos.append(arquivo)
    else:
        # Busca apenas no diretório atual
        for arquivo in caminho.glob("*.py"):
            arquivos.append(arquivo)
    
    return sorted(arquivos)

def deve_pular_arquivo(arquivo_path):
    """
    Determina se um arquivo deve ser pulado
    """
    arquivo_str = str(arquivo_path)
    nome_arquivo = Path(arquivo_path).name
    
    # Lista de padrões para pular
    padroes_pular = [
        '__pycache__',
        '.pyc',
        '__init__.py',
        'test_',
        '_test.py',
        'conftest.py',
        'setup.py',
        'manage.py'
    ]
    
    return any(padrao in arquivo_str for padrao in padroes_pular)

def path_para_modulo(arquivo_path, base_path):
    """
    Converte caminho do arquivo para nome do módulo Python
    """
    arquivo_path = Path(arquivo_path).resolve()
    base_path = Path(base_path).resolve()
    
    # Calcula caminho relativo
    try:
        relativo = arquivo_path.relative_to(base_path)
    except ValueError:
        # Se não conseguir calcular relativo, usa apenas o nome do arquivo
        relativo = arquivo_path
    
    # Remove extensão .py e converte separadores para pontos
    modulo = str(relativo.with_suffix(''))
    modulo = modulo.replace(os.sep, '.')
    
    return modulo

def importar_modulo_seguro(nome_modulo, arquivo_path):
    """
    Importa módulo de forma segura com tratamento de erros
    """
    try:
        # Adiciona o diretório do arquivo ao sys.path temporariamente
        dir_arquivo = str(Path(arquivo_path).parent)
        if dir_arquivo not in sys.path:
            sys.path.insert(0, dir_arquivo)
        
        # Tenta importar o módulo
        modulo = importlib.import_module(nome_modulo)
        print(f"  ✅ Módulo importado com sucesso")
        return modulo
        
    except ImportError as e:
        print(f"  ❌ Erro de import: {e}")
        # Tenta importar pelo nome do arquivo apenas
        try:
            nome_simples = Path(arquivo_path).stem
            modulo = importlib.import_module(nome_simples)
            print(f"  ✅ Módulo importado com nome simples: {nome_simples}")
            return modulo
        except ImportError:
            print(f"  ❌ Falha mesmo com nome simples")
            
    except Exception as e:
        print(f"  ⚠️ Erro inesperado: {e}")
    
    return None

def buscar_blueprints_no_modulo(modulo, arquivo_path):
    """
    Busca blueprints em um módulo usando múltiplas estratégias
    """
    blueprints_encontrados = []
    nome_arquivo = Path(arquivo_path).stem
    
    print(f"  🔍 Buscando blueprints em {modulo.__name__}...")
    
    # Estratégia 1: Classes que terminam com 'Route' ou 'Routes'
    classes_route = buscar_classes_route(modulo, nome_arquivo)
    blueprints_encontrados.extend(classes_route)
    
    # Estratégia 2: Blueprints diretos (objetos Blueprint)
    blueprints_diretos = buscar_blueprints_diretos(modulo, nome_arquivo)
    blueprints_encontrados.extend(blueprints_diretos)
    
    # Estratégia 3: Funções que retornam blueprints
    funcoes_blueprint = buscar_funcoes_blueprint(modulo, nome_arquivo)
    blueprints_encontrados.extend(funcoes_blueprint)
    
    if blueprints_encontrados:
        print(f"  ✅ {len(blueprints_encontrados)} blueprint(s) encontrado(s)")
    else:
        print(f"  ℹ️ Nenhum blueprint encontrado")
    
    return blueprints_encontrados

def buscar_classes_route(modulo, nome_arquivo):
    """Busca classes que terminam com Route ou Routes"""
    blueprints = []
    
    for nome_atributo in dir(modulo):
        if (nome_atributo.endswith('Route') or nome_atributo.endswith('Routes')) and not nome_atributo.startswith('_'):
            try:
                classe = getattr(modulo, nome_atributo)
                
                if inspect.isclass(classe):
                    instance = classe()
                    
                    # Tenta diferentes métodos para obter blueprint
                    metodos_blueprint = ['get_custom_bp', 'get_blueprint', 'blueprint', 'bp']
                    
                    for metodo in metodos_blueprint:
                        if hasattr(instance, metodo):
                            blueprint_obj = getattr(instance, metodo)
                            
                            # Se for método, chama ele
                            if callable(blueprint_obj):
                                blueprint = blueprint_obj()
                            else:
                                blueprint = blueprint_obj
                            
                            if isinstance(blueprint, Blueprint):
                                blueprints.append({
                                    'blueprint': blueprint,
                                    'classe': nome_atributo,
                                    'modulo': modulo.__name__,
                                    'arquivo': nome_arquivo,
                                    'metodo': metodo
                                })
                                print(f"    📋 Classe: {nome_atributo}.{metodo}()")
                                break
                        
            except Exception as e:
                print(f" ⚠️ Erro na classe {nome_atributo}: {e}")
    
    return blueprints

def buscar_blueprints_diretos(modulo, nome_arquivo):
    """Busca objetos Blueprint diretos"""
    blueprints = []
    
    for nome_atributo in dir(modulo):
        if not nome_atributo.startswith('_'):
            try:
                obj = getattr(modulo, nome_atributo)
                if isinstance(obj, Blueprint):
                    blueprints.append({
                        'blueprint': obj,
                        'classe': None,
                        'modulo': modulo.__name__,
                        'arquivo': nome_arquivo,
                        'tipo': 'direto'
                    })
                    print(f"    📋 Blueprint direto: {nome_atributo}")
                    
            except Exception as e:
                print(f"    ⚠️ Erro no atributo {nome_atributo}: {e}")
    
    return blueprints

def buscar_funcoes_blueprint(modulo, nome_arquivo):
    """Busca funções que retornam blueprints"""
    blueprints = []
    
    # Lista de nomes de funções comuns que retornam blueprints
    nomes_funcoes = ['get_blueprint', 'create_blueprint', 'make_blueprint', 'blueprint']
    
    for nome_funcao in nomes_funcoes:
        if hasattr(modulo, nome_funcao):
            try:
                funcao = getattr(modulo, nome_funcao)
                if callable(funcao):
                    blueprint = funcao()
                    if isinstance(blueprint, Blueprint):
                        blueprints.append({
                            'blueprint': blueprint,
                            'classe': None,
                            'modulo': modulo.__name__,
                            'arquivo': nome_arquivo,
                            'funcao': nome_funcao
                        })
                        print(f"    📋 Função: {nome_funcao}()")
            except Exception as e:
                print(f"    ⚠️ Erro na função {nome_funcao}: {e}")
    
    return blueprints

def registrar_blueprint(app, bp_info):
    """
    Registra um blueprint na aplicação Flask
    """
    blueprint = bp_info['blueprint']
    arquivo = bp_info.get('arquivo', 'unknown')
    
    # Gera URL prefix inteligente baseado no nome do arquivo/classe
    if bp_info.get('classe'):
        # Remove 'Route' ou 'Routes' do final
        nome_base = bp_info['classe'].replace('Routes', '').replace('Route', '')
    else:
        nome_base = arquivo.replace('Route', '').replace('Routes', '')
    
    url_prefix = f'/{nome_base.lower()}'
    
    try:
        app.register_blueprint(blueprint, url_prefix=url_prefix)
        print(f"    ✅ Registrado: {blueprint.name} -> {url_prefix}")
    except Exception as e:
        print(f"    ❌ Erro ao registrar {blueprint.name}: {e}")

# Função auxiliar simplificada
def auto_register_routes(app, routes_path=".", recursive=True):
    """
    Função simplificada para auto-registrar todas as rotas recursivamente
    
    Args:
        app (Flask): Instância do Flask
        routes_path (str): Caminho onde estão os módulos de rota
        recursive (bool): Se deve buscar recursivamente
    
    Returns:
        int: Número de blueprints registrados
    """
    blueprints = dinamicImportRoute(routes_path, app, recursive)
    return len(blueprints)

# Exemplo de uso
# if __name__ == "__main__":
    # from flask import Flask
    
    # app = Flask(__name__)
    
    # print("=== TESTE DE BUSCA RECURSIVA ===")
    
    # # Busca recursiva em todo o projeto
    # blueprints = auto_register_routes(app, ".", recursive=True)
    
    # print(f"\n🎉 Total de blueprints registrados: {blueprints}")
    # print(f"📋 Blueprints no Flask: {list(app.blueprints.keys())}")
    
    # # Lista todas as rotas registradas
    # print(f"\n🛣️ Rotas disponíveis:")
    # for rule in app.url_map.iter_rules():
    #     methods = ','.join(rule.methods - {'HEAD', 'OPTIONS'})
    #     print(f"  {methods:10} {rule.rule}")