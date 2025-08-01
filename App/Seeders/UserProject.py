def seed_user_projects(users):
    # Dados de exemplo para UserProject
    user_projects = [
        UserProject(user_id=str(users[0].id_), project_name='Project 1', description='Description for Project 1'),
        UserProject(user_id=str(users[1].id_), project_name='Project 2', description='Description for Project 2'),
    ]
    db.session.bulk_save_objects(user_projects)
    db.session.commit()
    return user_projects