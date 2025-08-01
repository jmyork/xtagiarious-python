from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import os
from pathlib import Path
import secrets
# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

def get_all_request_body(request):
    if request.is_json:
        return get_all_json(request)
    return get_all_data(request)

def get_all_json(request):
    data=request.get_json()
    content={}
    for key in data.keys():
        content[key]=get_key(key,data)
    return content
def get_all_data(request):
    content={}
    for key in request.form.keys():
        content[key]=get_key(key,request.form)
    return content

def get_request_body(request,keys:list,save_on:str|dict|None=None):
    if request.is_json:
        return get_json(request,keys)
    return get_data(request,keys,save_on)

def get_data(request,keys:list,save_on:str|dict|None=None):
    content={}
    for key in keys:
        if isinstance(save_on,str):
            content[key]=get_form_key(key,request,save_on)
        else:
            if save_on:
                if save_on.get(key):
                    content[key]=get_form_key(key,request,save_on[key])
            else:
                content[key]=get_form_key(key,request,os.getenv("STORAGE") or "STORAGE")
    return content

def get_json(request,keys:list):
    data=request.get_json()
    content={}
    for key in keys:
        content[key]=get_key(key,data)
    return content

def get_form_key(key:str,request,save_on:str):
    try:
        return request.form[key]
    except KeyError:
        try:
            print("save_on :",save_on)
            f=request.files[key]
            filename=secure_filename(f.filename)
            
            path=Path(filename)
            extension=path.suffix
            name=secrets.token_hex()
            if save_on:
                path=Path(save_on)
                if not path.exists():
                    Path.mkdir(path)
            f.save(f"{save_on}/{name}{extension}")
            return f"{name}{extension}"
        except KeyError:
            return None
def get_key(key:str,data:dict):
    try:
        return data[key]
    except KeyError:
        return None
