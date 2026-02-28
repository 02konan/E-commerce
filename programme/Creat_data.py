from programme.base_donnee import connexion
import pymysql
from decimal import Decimal


def Creat_Lotissement(Localite, Nom_Projet, Superficie,Nombre_Lots, Status, Date,decoupage, id, agences):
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

              
                if not existe:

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

                    cursor.execute("""
                        UPDATE localites
                        SET superficie_totale = COALESCE(superficie_totale, 0) + %s
                        WHERE id=%s
                    """, (Superficie, Localite))

                    if Nombre_Lots > 0 and decoupage=="oui" :
                        superficie_ilot = Superficie / Nombre_Lots

                        for i in range(1, Nombre_Lots + 1):
                            nom_ilot = f"{Nom_Projet}-I{str(i).zfill(2)}"

                            cursor.execute("""
                                INSERT INTO ilots
                                (agence_id, lotissement_id,
                                 nom_ilot, superficie, statut, description)
                                VALUES (%s,%s,%s,%s,%s,%s)
                            """, (
                                agences,
                                lotissement_id,
                                nom_ilot,
                                superficie_ilot,
                                f"Disponible",
                                f"Ilot du projet {Nom_Projet}"
                            ))

                else:

                    ancienne_superficie = existe[0]
                    ancien_nombre = existe[1]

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

                    difference = Superficie - ancienne_superficie

                    cursor.execute("""
                        UPDATE localites
                        SET superficie_totale = COALESCE(superficie_totale, 0) + %s
                        WHERE id=%s
                    """, (difference, Localite))

                    cursor.execute("""
                        SELECT id FROM ilots
                        WHERE lotissement_id=%s
                        ORDER BY id ASC
                    """, (id,))

                    ilots_existants = cursor.fetchall()
                    total_existants = len(ilots_existants)

                    if Nombre_Lots == 0:
                        cursor.execute("""
                            DELETE FROM ilots
                            WHERE lotissement_id=%s
                        """, (id,))

                    else:
                        superficie_ilot = Superficie / Nombre_Lots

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

                        elif Nombre_Lots < total_existants:
                            ids_to_delete = ilots_existants[Nombre_Lots:]
                            for ilot in ids_to_delete:
                                cursor.execute(
                                    "DELETE FROM ilots WHERE id=%s",
                                    (ilot[0],)
                                )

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
 
def Creat_ilot(lotissement, superficie, statut, description, id=None):
   
    try:
        # make sure superficies are treated as decimals for accurate comparison
        superficie = Decimal(superficie)
        with connexion() as conn:
            with conn.cursor() as cursor:
                existe = 0
                if id is not None:
                    cursor.execute("SELECT COUNT(*) FROM ilots WHERE id = %s", (id,))
                    existe = cursor.fetchone()[0]

                # Fetch lotissement total superficie
                cursor.execute("SELECT superficie_totale FROM lotissements WHERE id = %s", (lotissement,))
                lot_row = cursor.fetchone()
                lot_sup = lot_row[0] if lot_row else None

                # compute current sum of ilots for this lotissement (excluding current if updating)
                if existe:
                    cursor.execute("SELECT superficie FROM ilots WHERE id = %s", (id,))
                    old_sup = cursor.fetchone()[0] or 0
                    cursor.execute(
                        "SELECT COALESCE(SUM(superficie),0) FROM ilots WHERE lotissement_id = %s AND id != %s",
                        (lotissement, id),
                    )
                    sum_existing = cursor.fetchone()[0] or 0
                    new_total = sum_existing + superficie
                else:
                    cursor.execute(
                        "SELECT COALESCE(SUM(superficie),0) FROM ilots WHERE lotissement_id = %s",
                        (lotissement,),
                    )
                    sum_existing = cursor.fetchone()[0] or 0
                    new_total = sum_existing + superficie

                # validate against lotissement superficie
                if lot_sup is not None and new_total > lot_sup:
                    # error condition: exceeding lotissement area
                    return "Erreur: la somme des superficies des ilots dépasse celle du lotissement"

                if existe:
                    sql = """
                    UPDATE ilots
                    SET superficie=%s, statut=%s, description=%s
                    WHERE id=%s
                    """
                    cursor.execute(sql, (superficie, statut, description, id))
                else:
                    cursor.execute(
                        "SELECT nom_projet, agence_id FROM lotissements WHERE id = %s",
                        (lotissement,)
                    )
                    row = cursor.fetchone()
                    if row:
                        nom_projet, agence_id = row
                    else:
                        nom_projet, agence_id = "LOT", None

                    cursor.execute(
                        "SELECT COUNT(*) FROM ilots WHERE lotissement_id = %s",
                        (lotissement,)
                    )
                    count = cursor.fetchone()[0] or 0
                    nom_ilot = f"{nom_projet}-I{str(count+1).zfill(2)}"

                    cursor.execute(
                        """
                        INSERT INTO ilots
                        (agence_id, lotissement_id, nom_ilot, superficie, statut, description)
                        VALUES (%s,%s,%s,%s,%s,%s)
                        """,
                        (
                            agence_id,
                            lotissement,
                            nom_ilot,
                            superficie,
                            statut,
                            description,
                        ),
                    )
            conn.commit()
            return True
    except pymysql.MySQLError as e:
        print(f"Erreur MySQL : {e}")
        return False


def Creat_lot(ilot_id, superficie, statut, agence_id, id=None):
    """
    Créer ou modifier un lot (subdivision d'un ilot).
    Valide que la somme des superficies des lots ne dépasse pas celle de l'ilot.
    """
    try:
        superficie = Decimal(superficie)
        
        with connexion() as conn:
            with conn.cursor() as cursor:
                existe = 0
                if id is not None:
                    cursor.execute("SELECT COUNT(*) FROM lots WHERE id = %s", (id,))
                    existe = cursor.fetchone()[0]

                # Fetch ilot total superficie
                cursor.execute("SELECT superficie FROM ilots WHERE id = %s", (ilot_id,))
                ilot_row = cursor.fetchone()
                ilot_sup = ilot_row[0] if ilot_row else None

                # Calculate sum of lots for this ilot (excluding current if updating)
                if existe:
                    cursor.execute("SELECT superficie FROM lots WHERE id = %s", (id,))
                    old_sup = cursor.fetchone()[0] or 0
                    cursor.execute(
                        "SELECT COALESCE(SUM(superficie), 0) FROM lots WHERE ilot_id = %s AND id != %s",
                        (ilot_id, id),
                    )
                    sum_existing = cursor.fetchone()[0] or 0
                    new_total = sum_existing + superficie
                else:
                    cursor.execute(
                        "SELECT COALESCE(SUM(superficie), 0) FROM lots WHERE ilot_id = %s",
                        (ilot_id,),
                    )
                    sum_existing = cursor.fetchone()[0] or 0
                    new_total = sum_existing + superficie

                # Validate against ilot superficie
                if ilot_sup is not None and new_total > ilot_sup:
                    return f"Erreur: la somme des superficies des lots ({new_total}) dépasse celle de l'ilot ({ilot_sup})"

                if existe:
                    # Update existing lot
                    sql = """
                    UPDATE lots
                    SET superficie=%s, statut=%s
                    WHERE id=%s
                    """
                    cursor.execute(sql, (superficie, statut, id))
                else:
                    # Create new lot
                    cursor.execute(
                        "SELECT nom_ilot FROM ilots WHERE id = %s",
                        (ilot_id,)
                    )
                    ilot_row = cursor.fetchone()
                    nom_ilot = ilot_row[0] if ilot_row else "LOT"

                    cursor.execute(
                        "SELECT COUNT(*) FROM lots WHERE ilot_id = %s",
                        (ilot_id,)
                    )
                    count = cursor.fetchone()[0] or 0
                    nom_lot = f"{nom_ilot}-L{str(count+1).zfill(2)}"

                    cursor.execute(
                        """
                        INSERT INTO lots
                        (agence_id, ilot_id, nom_lot, superficie, statut)
                        VALUES (%s, %s, %s, %s, %s)
                        """,
                        (
                            agence_id,
                            ilot_id,
                            nom_lot,
                            superficie,
                            statut,
                        ),
                    )

            conn.commit()
            return True
    except pymysql.MySQLError as e:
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

def Creat_Vente(lot_id, client_id, prix_vente,	date_vente,agence_id,id):
    try:
        with connexion() as conn:
            with conn.cursor() as curseur:
                curseur.execute("SELECT COUNT(*) FROM ventes WHERE id = %s", (id,))
                existe = curseur.fetchone()[0]

                if existe:
                    sql = """
                    UPDATE ventes
                    SET lot_id=%s,client_id=%s, prix_vente=%s, date_vente=%s, agence_id=%s, id=%s
                    WHERE  id=%s
                    """
                    curseur.execute(sql,(lot_id, client_id, prix_vente,	date_vente,agence_id,id))
                else:
                    sql = """
                    INSERT INTO clients (lot_id, client_id, prix_vente, date_vente, agence_id)
                    VALUES (%s,%s, %s, %s, %s)
                    """
                    curseur.execute(sql, (lot_id, client_id, prix_vente,date_vente,agence_id))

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
