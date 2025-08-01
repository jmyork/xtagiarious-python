import uuid
import base64
import os
import importlib
from pathlib import Path
from typing import List, Tuple

from sqlalchemy.orm import class_mapper, RelationshipProperty

def generate_short_uuid() -> str:
    uuid_bytes = uuid.uuid4().bytes
    short_uuid = base64.urlsafe_b64encode(uuid_bytes).rstrip(b'=').decode('utf-8')[:16]
    return short_uuid


def has_relationship_with_field_value(source_obj, target_model, field_name, expected_value):
    visited = set()

    def check(obj, model, depth):
        if depth > 3 or model in visited:
            return False
        visited.add(model)

        mapper = class_mapper(model)
        for prop in mapper.iterate_properties:
            if isinstance(prop, RelationshipProperty):
                related_obj = getattr(obj, prop.key, None)
                related_model = prop.mapper.class_

                # Caso direto: está relacionado e o campo bate
                if isinstance(related_obj, target_model):
                    if getattr(related_obj, field_name, None) == expected_value:
                        return True

                # Caso lista (ex: muitos para muitos)
                if isinstance(related_obj, list):
                    for item in related_obj:
                        if isinstance(item, target_model) and getattr(item, field_name, None) == expected_value:
                            return True
                        if check(item, related_model, depth + 1):
                            return True
                elif related_obj:
                    if check(related_obj, related_model, depth + 1):
                        return True
        return False

    return check(source_obj, type(source_obj), 0)


def generate_routes_module(root_module: str = "AppModules", 
                          output_file: str = "AppModules/Routes.py",
                          route_suffix: str = "route.py") -> Tuple[List[str], List[str]]:
    """
    Gera dinamicamente um módulo de rotas importando todos os arquivos *route.py
    
    Args:
        root_module: Nome do módulo raiz (ex: "AppModules")
        output_file: Caminho do arquivo de saída
        route_suffix: Sufixo dos arquivos de rota (ex: "route.py")
    
    Returns:
        Tuple com (lista de imports, lista de rotas exportadas)
    """
    caminho = Path(root_module).resolve()
    files = [f for f in caminho.rglob(f"*{route_suffix}") if f.is_file()]

    imported_objects = []
    exported_models = []
    
    for file in sorted(files):
        relative_path = file.relative_to(caminho)
        module_parts = [root_module] + list(relative_path.with_suffix("").parts)
        module_path = ".".join(module_parts)
        module_name = module_parts[-2]  # Pega o penúltimo componente (nome do módulo)
        
        # Formata o import
        import_path = f".{str(relative_path.with_suffix('')).replace('\\', '.')}"
        imported_objects.append(f"from {import_path} import {module_name}Routes")
        exported_models.append(f"{module_name}Routes")

    # Escreve o arquivo de saída
    with Path(output_file).open(mode="w+", encoding="utf-8") as arquivo:
        arquivo.write("\n".join(imported_objects))
        arquivo.write(f"\n\nAppRoutes = [{', '.join(exported_models)}]")
    
    return imported_objects, exported_models
    pastas=[nome for nome in os.listdir(pathToIterate) if os.path.isdir(os.path.join(pathToIterate,nome))]

    bps=[]
    for pasta in pastas:
        nome_modulo=f'{pasta}Route'

        try:
            # importa dinamicamente um módulo
            modulo=importlib.import_module(nome_modulo)
            for atributo in dir(modulo):
                
                obj=getattr(modulo,atributo)
                if atributo.endswith('Route'):
                    instance=obj()
                    bps.append(instance)
                print(f"Instacia de {atributo}, criada:{instance}")
            return bps
        except ImportError:
            print(f'Modulo {nome_modulo} não encontrado.')