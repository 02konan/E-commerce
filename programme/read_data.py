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

def read_data_employe(section_name):
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                sql = """SELECT DISTINCT
    e.matricule,
    e.telephone,
    p.professeur_nom AS Nom,
    e.adresse,
    e.email,
    e.poste,
    e.date_embauche,
    e.section,
    e.ID_Employe
FROM employe e
LEFT JOIN Programme p 
    ON e.matricule = p.professeur_code
WHERE NOT EXISTS (
    SELECT 1
    FROM empreintes em
    JOIN pointeuse pt 
        ON pt.idPointeuse = em.idPointeuse
    JOIN section s 
        ON s.idPointeuse = pt.idPointeuse
    WHERE s.IDSection =%s
      AND em.IDEmploye = e.matricule
)
ORDER BY e.ID_Employe DESC   

"""
                cursor.execute(sql,section_name)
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

def verification_utilisateur(username, password):
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                sql = """
                SELECT utilisateurs.id as identifiants, utilisateurs.nom as nom_utilisateur, 
                       roles.nom as nom_roles, utilisateurs.mot_de_passe, 
                       roles.id as role_id, utilisateurs.IDSection as id_section
                FROM utilisateurs
                JOIN roles ON utilisateurs.role_id = roles.id
                WHERE utilisateurs.nom = %s AND utilisateurs.mot_de_passe = %s
                """
                cursor.execute(sql, (username, password))
                result = cursor.fetchone()
                if result:
                    return {
                        'identifiants': result[0],
                        'nom_utilisateur': result[1],
                        'nom_roles': result[2],
                        'mot_de_passe': result[3],
                        'role_id': result[4],
                        'id_section': result[5]
                    }
                return None
    except pymysql.MySQLError as e:
        print("Erreur MySQL :", e)
        return None
    except Exception as e:
        print("Erreur générale :", e)
        return None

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
