# from Utils.bootstrap import db
# from App.Models.Admin import Admin
# from App.Models.AdminPassWord import AdminPassWord

# def seed_admins():
#     # Dados de exemplo para Admin
#     admins = [
#         Admin(username='admin', email='admin@admin.com', verified=True),
#     ]
#     db.session.bulk_save_objects(admins)
#     db.session.commit()
#     return admins

# def seed_admin_passwords(admins):
#     # Dados de exemplo para AdminPassword
#     admin_passwords = [
#         AdminPassWord(password_hash='hashed_password1', admin_id=str(admins[0].id_)),
#     ]
#     db.session.bulk_save_objects(admin_passwords)
#     db.session.commit()

# def run_seeders():
#     admins = seed_admins()
#     seed_admin_passwords(admins)

# if __name__ == '__main__':
#     run_seeders()
