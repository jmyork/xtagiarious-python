# from Utils.bootstrap import db
# from App.Models.User import User
# from App.Models.UserPassWord import UserPassWord

# def seed_users():
#     # Dados de exemplo para User
#     users = [
#         User(username='user1', email='user1@example.com', verified=True),
#         User(username='user2', email='user2@example.com', verified=False),
#     ]
#     db.session.bulk_save_objects(users)
#     db.session.commit()
#     return users

# def seed_user_passwords(users):
#     # Dados de exemplo para UserPassword
#     user_passwords = [
#         UserPassWord(password_hash='hashed_password1', user_id=str(users[0].id_)),
#         UserPassWord(password_hash='hashed_password2', user_id=str(users[1].id_)),
#     ]
#     db.session.bulk_save_objects(user_passwords)
#     db.session.commit()
# def run_seeders():
#     users = seed_users()
#     seed_user_passwords(users)

# if __name__ == '__main__':
#     run_seeders()
