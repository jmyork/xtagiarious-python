from Utils.ImportUtils.BaseDBImports import event
from Utils.Functions.Generic import hash_password
from App.Models.UserPassWord import UserPassWord

# Adiciona eventos para hashing automático antes de salvar
@event.listens_for(UserPassWord, 'before_insert')
def receive_before_insert(mapper, connection, target):
    if target.password_hash and not target.password_hash.startswith('$2b$'):
        target.password_hash = hash_password(target.password_hash)

@event.listens_for(UserPassWord, 'before_update')
def receive_before_update(mapper, connection, target):
    if target.password_hash and not target.password_hash.startswith('$2b$'):
        target.password_hash = hash_password(target.password_hash)