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
    except Exception as e:
        print("Erreur générale :", e)

def historique_pointage(section_name):
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                sql="""
             SELECT DISTINCT e.Nom, date(p.date_pointage) as date_pointage,time(p.date_pointage) as heure_pointage, p.Status,s.NomSection
             FROM pointages p
             JOIN empreintes e ON p.IDEmploye = e.IDEmploye
             JOIN pointeuse pt ON pt.idPointeuse = p.idPointeuse
             JOIN section s ON s.idPointeuse = pt.idPointeuse
             WHERE s.IDSection=%s
             ORDER BY p.date_pointage DESC
            """
                cursor.execute(sql,(section_name))
                return cursor.fetchall()
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
    except Exception as e:
        print("Erreur générale :", e)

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
    except Exception as e:
        print("Erreur générale :", e)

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
    except Exception as e:
        print("Erreur générale :", e)

def read_idrole():
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT id_role, nom FROM role")
                return cursor.fetchall()
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
    except Exception as e:
        print("Erreur générale :", e)

def read_data_presence(section_name):
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                sql="""SELECT
    pr.professeur_code,
    pr.professeur_nom,
    arrivee,
    depart,
    p.jour_pointage,
    DATE(p.date_pointage) AS date_pointage,
    Duree_initial,
    pp.Status,
    pr.heure_arrivee,
    TIMEDIFF(depart,arrivee) AS temps_presence
FROM pointage_programe pp
JOIN Programme pr ON pr.IDProgramme = pp.IDProgramme
JOIN pointages p ON pp.IDPointage = p.id
JOIN pointeuse pt ON pt.idPointeuse = p.idPointeuse
JOIN section s ON s.idPointeuse = pt.idPointeuse
  AND s.IDSection = %s
GROUP BY pr.professeur_code, pr.professeur_nom, DATE(p.date_pointage)
ORDER BY p.date_pointage DESC, temps_presence;
                      """
                cursor.execute(sql, (section_name,))
                return cursor.fetchall()
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
    except Exception as e:
        print("Erreur générale :", e)

def pointage_invalid(section_name):
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                sql = """SELECT 
    p.professeur_code,
    p.professeur_nom,
    DATE(ptg.date_pointage) AS date_pointage,
    po.idPointeuse,
    TIME(ptg.date_pointage) AS heure_pointage,
    p.heure_arrivee,
    p.heure_depart,
    p.duree_cours,
    ptg.jour_pointage
FROM Programme p
INNER JOIN pointages ptg 
    ON p.professeur_code = ptg.IDEmploye
    AND ptg.jour_pointage = p.jour
INNER JOIN pointeuse po 
    ON po.idPointeuse = ptg.idPointeuse
INNER JOIN section s 
    ON s.idPointeuse = po.idPointeuse
WHERE s.IDSection = %s AND DATE(date_pointage)=CURRENT_DATE()
GROUP BY  
    p.professeur_code, 
    DATE(ptg.date_pointage),
    po.idPointeuse,
    ptg.jour_pointage,
    p.professeur_nom,
    p.heure_arrivee,
    p.heure_depart,
    p.duree_cours
HAVING COUNT(DISTINCT ptg.id) = 1
ORDER BY p.professeur_code;

                """
                cursor.execute(sql, (section_name,))
                return cursor.fetchall()
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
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
