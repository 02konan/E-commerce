from programme.base_donnee import connexion
import pymysql

def creat_rapports(fichier, utilisateur,id_utilisateur,type):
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