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

def creat_data_employee(idEmploye,telephone, address, email, poste,date, section,role_id):
    try:
        with connexion() as conn:
            with conn.cursor() as curseur:
                curseur.execute("SELECT COUNT(*) FROM employe WHERE Matricule = %s", (idEmploye,))
                existe = curseur.fetchone()[0]

                if existe:
                    sql = """
                    UPDATE employe
                    SET Telephone=%s, Adresse=%s, Email=%s, Poste=%s,Date_Embauche=%s, section=%s,id_role=%s
                    WHERE Matricule=%s
                    """
                    curseur.execute(sql,(telephone, address, email, poste,date, section,role_id, idEmploye))
                    print("Employé mis à jour avec succès.")
                else:
                    sql = """
                    INSERT INTO employe (Matricule, Telephone, Adresse, Email, Poste,Date_Embauche, section,id_role)
                    VALUES (%s, %s,%s, %s, %s, %s, %s, %s)
                    """
                    curseur.execute(sql, (idEmploye,telephone, address, email, poste,date, section,role_id))
                    print("Nouvel employé inséré avec succès.")

            conn.commit()
    except pymysql.MySQLError as e:
        print(f"Erreur MySQL : {e}")
  

def cret_User(Nom, Email, password, role, IDsection):
    try:
        with connexion() as conn:
            with conn.cursor() as curseur:
                curseur.execute("SELECT COUNT(*) FROM utilisateurs WHERE id = %s", (id,))
                existe = curseur.fetchone()[0]
                if existe:
                    sql = """
                    UPDATE utilisateurs
                    SET nom=%s, email=%s,role_id=%s, IDSection=%s
                    WHERE id=%s
                    """
                    curseur.execute(sql, (Nom, Email, password, role, IDsection, id))
                    print("Utilisateur mis à jour avec succès.")
                else:
                    sql = """
                    INSERT INTO `utilisateurs` (`nom`, `email`, `mot_de_passe`, `role_id`, `IDSection`)
                    VALUES (%s, %s, %s, %s, %s)
                    """
                    curseur.execute(sql, (Nom, Email, password, role, IDsection))
                    print("Nouvel utilisateur inséré avec succès.")
            conn.commit()
    except pymysql.MySQLError as e:
        print(f"Erreur MySQL : {e}")