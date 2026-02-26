from programme.base_donnee import connexion
import pymysql
from decimal import Decimal
import mysql.connector

# def Creat_Lotissement(Localite,Nom_Projet,Superficie,Nombre_Lots,Status,Date,id,agences):
#     try:
#         Superficie = float(Superficie)
#         Nombre_Lots = int(Nombre_Lots)
        
#         with connexion() as conn:
#             with conn.cursor() as cursor:
#                 cursor.execute("SELECT COUNT(*) FROM lotissements WHERE id = %s", (id,))
#                 result = cursor.fetchone()
#                 existe = result[0] if result and result[0] else 0

#                 if existe:
#                     Modifi_lotissement(Nom_Projet, Superficie, Nombre_Lots, Status, Date, id, agences)
#                 else:
#                     sql = """
#                     INSERT INTO 
#                     lotissements(agence_id,localite_id,nom_projet,superficie_totale,nombre_lots,statut,date)
#                     VALUES(%s,%s,%s,%s,%s,%s,%s)
#                     """
#                     cursor.execute(sql, (agences, Localite, Nom_Projet, Superficie, Nombre_Lots, Status, Date))
#                     lotissement_id = cursor.lastrowid

#                     retour_sql = "SELECT superficie_totale FROM localites WHERE id=%s"
#                     cursor.execute(retour_sql, (Localite,))
#                     resultat = cursor.fetchone()
#                     superficie_actuelle = resultat[0] if resultat and resultat[0] else 0

#                     nouvelle_superficie = superficie_actuelle + Superficie

#                     locale_update = """
#                     UPDATE localites
#                     SET superficie_totale=%s
#                     WHERE id=%s
#                     """
#                     cursor.execute(locale_update, (nouvelle_superficie, Localite))

#                     ilot_superficie = Superficie / Nombre_Lots if Nombre_Lots else 0

#                     for index in range(1, Nombre_Lots + 1):
#                         nom_ilot = f"{Nom_Projet}-I{str(index).zfill(2)}"
#                         sql_ilot = """
#                         INSERT INTO ilots(agence_id,lotissement_id,nom_ilot,superficie,description)
#                         VALUES(%s,%s,%s,%s,%s)
#                         """
#                         cursor.execute(
#                             sql_ilot,
#                             (
#                                 agences,
#                                 lotissement_id,
#                                 nom_ilot,
#                                 ilot_superficie,
#                                 f"ilots du projet {Nom_Projet}",
#                             ),
#                         )
            
#             conn.commit()  
#     except pymysql.MySQLError as e:
#          print(f"Erreur MySQL : {e}")
#          return False 

# def Modifi_lotissement(nouveau_nom, nouvelle_superficie, nouveau_nombre, status, Date, lotissement_id, agences):
#     nouvelle_superficie = float(nouvelle_superficie)
#     nouveau_nombre = int(nouveau_nombre)
#     try:
#         with connexion() as conn:
#             with conn.cursor() as curseur:
#                 sql_nbr = """
#                 SELECT nombre_lots FROM lotissements WHERE id=%s and agence_id=%s
#                 """
#                 curseur.execute(sql_nbr, (lotissement_id, agences))
#                 result = curseur.fetchone()
#                 ancien_nombre = result[0] if result and result[0] else 0

#                 sql_update = """
#                 UPDATE lotissements
#                    SET nom_projet=%s, superficie_totale=%s, nombre_lots=%s,statut=%s,date=%s
#                    WHERE id=%s and agence_id=%s
#                 """
#                 curseur.execute(
#                     sql_update,
#                     (
#                         nouveau_nom,
#                         nouvelle_superficie,
#                         nouveau_nombre,
#                         status,
#                         Date,
#                         lotissement_id,
#                         agences,
#                     ),
#                 )

#                 nouvelle_superficie_ilot = (
#                     nouvelle_superficie / nouveau_nombre if nouveau_nombre else 0
#                 )
#                 if nouveau_nombre > ancien_nombre:
                   

#                     for i in range(ancien_nombre + 1, nouveau_nombre + 1):
#                         nom_ilot = f"{nouveau_nom}-I{str(i).zfill(2)}"
#                         sql_ilot = """
#                         INSERT INTO ilots(agence_id,lotissement_id,nom_ilot,superficie,description)
#                         VALUES(%s,%s,%s,%s,%s)
#                         """
#                         curseur.execute(
#                             sql_ilot,
#                             (agences, lotissement_id, nom_ilot, nouvelle_superficie_ilot,f"ilots du projet{nouveau_nom}"),
#                         )
#                 elif nouveau_nombre < ancien_nombre:
#                     ligne = ancien_nombre - nouveau_nombre
#                     sql_delete = """
#                      DELETE FROM ilots
#                      WHERE lotissement_id =%s
#                      ORDER BY id DESC
#                      LIMIT %s;
#                     """
#                     curseur.execute(sql_delete, (lotissement_id, ligne))
#                     for i in range(1, nouveau_nombre + 1):
#                      nom_ilot = f"{nouveau_nom}-I{str(i).zfill(2)}"
#                      sql_update = """
#                      UPDATE ilots
#                      SET nom_ilot=%s, superficie=%s
#                      WHERE lotissement_id=%s AND id=%s
#                      """
#                      curseur.execute(
#                         sql_update,
#                         (nom_ilot, nouvelle_superficie_ilot, lotissement_id, i),
#                      )
#                 conn.commit()
#                 return "reussit"

#     except pymysql.MySQLError as e:
#         conn.rollback()
#         print(f"Erreur MySQL : {e}")

def Creat_Lotissement(Localite, Nom_Projet, Superficie,Nombre_Lots, Status, Date, id, agences):
    try:
        Superficie = Decimal(Superficie)
        Nombre_Lots = int(Nombre_Lots)

        with connexion() as conn:
            with conn.cursor() as cursor:

                # Vérifier si le lotissement existe
                cursor.execute("""
                    SELECT superficie_totale, nombre_lots
                    FROM lotissements
                    WHERE id=%s AND agence_id=%s
                """, (id, agences))

                existe = cursor.fetchone()

                # =====================================================
                # ================== CREATION ==========================
                # =====================================================
                if not existe:

                    # 1️⃣ Insert lotissement
                    sql_insert = """
                        INSERT INTO lotissements
                        (agence_id, localite_id, nom_projet,
                         superficie_totale, nombre_lots, statut, date)
                        VALUES (%s,%s,%s,%s,%s,%s,%s)
                    """
                    cursor.execute(sql_insert, (
                        agences, Localite, Nom_Projet,
                        Superficie, Nombre_Lots, Status, Date
                    ))

                    lotissement_id = cursor.lastrowid

                    # 2️⃣ Mise à jour superficie localite
                    cursor.execute("""
                        UPDATE localites
                        SET superficie_totale = superficie_totale + %s
                        WHERE id=%s
                    """, (Superficie, Localite))

                    # 3️⃣ Création des ilots
                    if Nombre_Lots > 0:
                        superficie_ilot = Superficie / Nombre_Lots

                        for i in range(1, Nombre_Lots + 1):
                            nom_ilot = f"{Nom_Projet}-I{str(i).zfill(2)}"

                            cursor.execute("""
                                INSERT INTO ilots
                                (agence_id, lotissement_id,
                                 nom_ilot, superficie, description)
                                VALUES (%s,%s,%s,%s,%s)
                            """, (
                                agences,
                                lotissement_id,
                                nom_ilot,
                                superficie_ilot,
                                f"Ilot du projet {Nom_Projet}"
                            ))

                # =====================================================
                # ================== MODIFICATION ======================
                # =====================================================
                else:

                    ancienne_superficie = existe[0]
                    ancien_nombre = existe[1]

                    # 1️⃣ Mise à jour lotissement
                    cursor.execute("""
                        UPDATE lotissements
                        SET nom_projet=%s,
                            superficie_totale=%s,
                            nombre_lots=%s,
                            statut=%s,
                            date=%s
                        WHERE id=%s AND agence_id=%s
                    """, (
                        Nom_Projet,
                        Superficie,
                        Nombre_Lots,
                        Status,
                        Date,
                        id,
                        agences
                    ))

                    # 2️⃣ Correction superficie localite
                    difference = Superficie - ancienne_superficie

                    cursor.execute("""
                        UPDATE localites
                        SET superficie_totale = superficie_totale + %s
                        WHERE id=%s
                    """, (difference, Localite))

                    # 3️⃣ Gestion des ilots existants
                    cursor.execute("""
                        SELECT id FROM ilots
                        WHERE lotissement_id=%s
                        ORDER BY id ASC
                    """, (id,))

                    ilots_existants = cursor.fetchall()
                    total_existants = len(ilots_existants)

                    # 🔹 Si nombre = 0 → supprimer tous les ilots
                    if Nombre_Lots == 0:
                        cursor.execute("""
                            DELETE FROM ilots
                            WHERE lotissement_id=%s
                        """, (id,))

                    else:
                        superficie_ilot = Superficie / Nombre_Lots

                        # 🔹 Si on augmente le nombre
                        if Nombre_Lots > total_existants:
                            for i in range(total_existants + 1, Nombre_Lots + 1):
                                nom_ilot = f"{Nom_Projet}-I{str(i).zfill(2)}"

                                cursor.execute("""
                                    INSERT INTO ilots
                                    (agence_id, lotissement_id,
                                     nom_ilot, superficie, description)
                                    VALUES (%s,%s,%s,%s,%s)
                                """, (
                                    agences,
                                    id,
                                    nom_ilot,
                                    superficie_ilot,
                                    f"Ilot du projet {Nom_Projet}"
                                ))

                        # 🔹 Si on diminue le nombre
                        elif Nombre_Lots < total_existants:
                            ids_to_delete = ilots_existants[Nombre_Lots:]
                            for ilot in ids_to_delete:
                                cursor.execute(
                                    "DELETE FROM ilots WHERE id=%s",
                                    (ilot[0],)
                                )

                        # 🔹 Mise à jour des noms + superficies
                        cursor.execute("""
                            SELECT id FROM ilots
                            WHERE lotissement_id=%s
                            ORDER BY id ASC
                        """, (id,))

                        ilots_final = cursor.fetchall()

                        for index, ilot in enumerate(ilots_final, start=1):
                            nom_ilot = f"{Nom_Projet}-I{str(index).zfill(2)}"

                            cursor.execute("""
                                UPDATE ilots
                                SET nom_ilot=%s,
                                    superficie=%s
                                WHERE id=%s
                            """, (
                                nom_ilot,
                                superficie_ilot,
                                ilot[0]
                            ))

            conn.commit()
            return True

    except pymysql.MySQLError as e:
        conn.rollback()
        print(f"Erreur MySQL : {e}")
        return False
   
def Creat_locale(Ville, Desciption, status, id, agences):
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) FROM localites WHERE id = %s", (id,))
                result = cursor.fetchone()
                existe = result[0] if result and result[0] else 0
                if existe:
                    sql_mj = """UPDATE localites
                    SET ville=%s, description=%s, Status=%s
                    WHERE id=%s and agence_id=%s
                    """
                    cursor.execute(sql_mj, (Ville, Desciption, status, id, agences))
                else:
                    sql = "INSERT INTO localites(agence_id,ville,description,Status) VALUES(%s, %s, %s, %s)"
                    cursor.execute(sql, (agences, Ville, Desciption, status))

                conn.commit()
                return True
    except pymysql.MySQLError as e:
        print(f"Erreur MySQL : {e}")
        return False
 
def creat_historique(fichier, utilisateur,id_utilisateur,type):
    try:
        with connexion() as conn:
            with conn.cursor() as curseur:
                sql = "INSERT INTO rapports (fichier, utilisateur,id_utilisateur,type) VALUES (%s, %s, %s, %s)"
                curseur.execute(sql, (fichier, utilisateur,id_utilisateur,type))
            conn.commit()
            return True
    except pymysql.MySQLError as e:
        print(f"Erreur MySQL : {e}")
        return False

def Creat_Client(code_client,agences,Nom,Prenom,telephone,adresse, email, date):
    try:
        with connexion() as conn:
            with conn.cursor() as curseur:
                curseur.execute("SELECT COUNT(*) FROM clients WHERE email = %s", (email,))
                existe = curseur.fetchone()[0]

                if existe:
                    sql = """
                    UPDATE clients
                    SET agence_id=%s,Nom=%s, code_client=%s, Prenom=%s, telephone=%s, adresse=%s, email=%s, date=%s
                    WHERE  email=%s
                    """
                    curseur.execute(sql,(agences ,Nom, code_client, Prenom,telephone,adresse, email, date, email))
                else:
                    sql = """
                    INSERT INTO clients (agence_id, Nom, code_client, Prenom, telephone, adresse, email, date)
                    VALUES (%s,%s, %s, %s, %s, %s, %s, %s)
                    """
                    curseur.execute(sql, (agences,Nom, code_client, Prenom,telephone,adresse, email, date))

            conn.commit()
    except pymysql.MySQLError as e:
        print(f"Erreur MySQL : {e}")
  
def cret_User(nom, email, role, agence, password, id=None):
    
    try:
        with connexion() as conn:
            with conn.cursor() as curseur:
                # determine whether we're updating an existing user
                existe = 0
                if id is not None:
                    curseur.execute("SELECT COUNT(*) FROM utilisateurs WHERE id = %s", (id,))
                    existe = curseur.fetchone()[0]

                if existe:
                    sql = """
                    UPDATE utilisateurs
                    SET nom=%s, email=%s, role=%s, agence_id=%s
                    WHERE id=%s
                    """
                    curseur.execute(sql, (nom, email, role, agence, id))
                else:
                    sql = """
                    INSERT INTO `utilisateurs` (`nom`, `email`, `role`, `agence_id`, `mpd`)
                    VALUES (%s, %s, %s, %s, %s)
                    """
                    curseur.execute(sql, (nom, email, role, agence, password))
                    print("Nouvel utilisateur inséré avec succès.")
            conn.commit()
    except pymysql.MySQLError as e:
        print(f"Erreur MySQL : {e}")
