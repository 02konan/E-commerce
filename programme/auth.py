import pymysql
from programme.base_donnee import connexion

def Authentification(utiliteur,mot_pass):
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                sql = """
                SELECT utilisateurs.id_utilisateur as identifiants, utilisateurs.nom as nom_utilisateur, 
                role.nom as nom_roles, utilisateurs.mpd as motdepass,
                role.id_role as role_id, agences.id as code_agences,agences.nom as nom_agence
                FROM utilisateurs
                JOIN role ON utilisateurs.role = role.id_role
                JOIN agences ON utilisateurs.agence_id=agences.id
                where utilisateurs.nom=%s and utilisateurs.mpd=%s and Active=0
                """
                cursor.execute(sql, (utiliteur,mot_pass))
                result = cursor.fetchone()
                if result:
                    return {
                        'identifiants': result[0],
                        'nom_utilisateur': result[1],
                        'nom_roles': result[2],
                        'mot_de_passe': result[3],
                        'role_id': result[4],
                        'code_agences': result[5],
                        'nom_agence':result[6]
                    }
                return None
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
        return None
    except Exception as e:
        print("Erreur générale :", e)
        return None