import pymysql
from programme.base_donnee import connexion


def read_raports(utilisateur_name):
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                sql = """
                SELECT r.fichier, u.nom
                FROM rapports r
                JOIN utilisateurs u ON r.id_utilisateur = u.id
                WHERE u.nom = %s
                """
                cursor.execute(sql, (utilisateur_name,))
                return cursor.fetchall()
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
        return []
    except Exception as e:
        print("Erreur générale :", e)
        return []

def liste_lotis(code_agence):
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                sql="""
                SELECT lotissements.id,ville,nom_projet,lotissements.superficie_totale as superficie ,nombre_lots,statut,lotissements.date as date_lotis
                FROM `lotissements`
                JOIN localites on lotissements.localite_id=localites.id
                JOIN agences on lotissements.agence_id=agences.id
                WHERE agences.id=%s;
                """
                cursor.execute(sql,(code_agence))
                return cursor.fetchall()
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
        return []
    except Exception as e:
        print("Erreur générale :", e)
        return []

def liste_utilisateur(code_agence):
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                sql = """
                SELECT utilisateurs.nom, utilisateurs.email, mpd, 
                role.nom as role
                FROM utilisateurs
                JOIN agences ON agences.id = utilisateurs.agence_id
                JOIN role ON role.id_role = utilisateurs.role
                where agences.id=%s
                """
                cursor.execute(sql, code_agence)
                return cursor.fetchall()
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
        return []
    except Exception as e:
        print("Erreur générale :", e)
        return []

def liste_client(code_agence):
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                sql = """SELECT
   c.nom,
   c.prenom,
   c.code_client,
   c.email,
   c.telephone,
   c.adresse
FROM clients c
join agences on c.agence_id=agences.id
WHERE agences.id=%s
"""
                cursor.execute(sql,code_agence)
                return cursor.fetchall()
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
        return []
    except Exception as e:
        print("Erreur générale :", e)
        return []

def liste_localite(code_agence):
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                sql = """
                SELECT id,ville,superficie_totale,surperficie_vendue,description,status 
                FROM localites 
                WHERE agence_id=%s
                """
                cursor.execute(sql, (code_agence,))
                return cursor.fetchall()
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
        return []

def liste_ilots(code_agence):
    """Return a list of ilots for the given agency.

    Tuple format:
        (ilot_id, lotissement_id, lotissement_name, nom_ilot,
         superficie, statut, description)
    """
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                sql = """
                SELECT
                    ilots.id,
                    ilots.lotissement_id,
                    lotissements.nom_projet AS lotissement_name,
                    ilots.nom_ilot,
                    ilots.superficie,
                    ilots.statut,
                    ilots.description
                FROM `ilots`
                JOIN lotissements ON ilots.lotissement_id = lotissements.id
                JOIN agences ON ilots.agence_id = agences.id
                WHERE agences.id = %s;
                """
                cursor.execute(sql, (code_agence,))
                return cursor.fetchall()
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
        return []
    except Exception as e:
        print("Erreur générale :", e)
        return []

def read_idrole():
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT id_role, nom FROM role")
                return cursor.fetchall()
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
        return []
    except Exception as e:
        print("Erreur générale :", e)
        return []

def read_idlotis(code_agence):
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT id, nom_projet FROM lotissements WHERE agence_id=%s",(code_agence,))
                return cursor.fetchall()
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
        return []
    except Exception as e:
        print("Erreur générale :", e)
        return []   

def read_ilot(code_agence):
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT id, numero_lot FROM lots WHERE agence_id=%s",(code_agence,))
                return cursor.fetchall()
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
        return []
    except Exception as e:
        print("Erreur générale :", e)
        return []   

def read_client(code_agence):
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT id, nom FROM clients WHERE agence_id=%s",(code_agence,))
                return cursor.fetchall()
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
        return []
    except Exception as e:
        print("Erreur générale :", e)
        return []   


def read_idlocalite(code_agence):
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT id, ville FROM localites WHERE Status='Actif' AND agence_id=%s",(code_agence,))
                return cursor.fetchall()
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
        return []
    except Exception as e:
        print("Erreur générale :", e)
        return []

def historique_data():
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                sql="""
             SELECT DISTINCT e.Nom, p.date_pointage, p.Status,s.NomSection
             FROM pointages p
             JOIN empreintes e ON p.IDEmploye = e.IDEmploye
             JOIN pointeuse pt ON pt.idPointeuse = p.idPointeuse
             JOIN section s ON s.idPointeuse = pt.idPointeuse
             ORDER BY p.date_pointage DESC
            """
                cursor.execute(sql)
                return cursor.fetchall()
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
    except Exception as e:
        print("Erreur générale :", e)
