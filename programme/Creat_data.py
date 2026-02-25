from programme.base_donnee import connexion
import pymysql

def Creat_Lotissement(Localite,Nom_Projet,Superficie,Nombre_Lots,Status,Date,id,agences):
    try:
        # Convertir les parameters en types numériques
        Superficie = float(Superficie)
        Nombre_Lots = int(Nombre_Lots)
        
        with connexion() as conn:
            with conn.cursor() as cursor:
               cursor.execute("SELECT COUNT(*) FROM lotissements WHERE id = %s",(id,))
               existe=cursor.fetchone()[0]
               
               if existe:
                   sql_update="""
                   UPDATE lotissements
                   SET nom_projet=%s, superficie_totale=%s, nombre_lots=%s,statut=%s,date=%s
                   WHERE id=%s and agence_id=%s
                   """
                   cursor.execute(sql_update,(Nom_Projet,Superficie,Nombre_Lots,Status,Date,id,agences))
                   lotissement_id = id
               else:
                   sql="""
                   INSERT INTO 
                   lotissements(agence_id,localite_id,nom_projet,superficie_totale,nombre_lots,statut,date)
                   VALUES(%s,%s,%s,%s,%s,%s,%s)
                   """
                   cursor.execute(sql,(agences,Localite,Nom_Projet,Superficie,Nombre_Lots,Status,Date))
                   lotissement_id=cursor.lastrowid
                   
                   # Récupérer la superficie_totale actuelle de la localité
                   retour_sql="SELECT superficie_totale FROM localites WHERE id=%s"
                   cursor.execute(retour_sql,(Localite,))
                   resultat=cursor.fetchone()
                   superficie_actuelle = resultat[0] if resultat and resultat[0] else 0
                   
                   # Ajouter la nouvelle superficie du lotissement à celle existante
                   nouvelle_superficie = superficie_actuelle + Superficie
                   
                   locale_update="""
                   UPDATE localites
                   SET superficie_totale=%s
                   WHERE id=%s
                   """
                   cursor.execute(locale_update,(nouvelle_superficie, Localite))
               
               ilot_superficie=Superficie/Nombre_Lots
               
               
               for index in range(1, Nombre_Lots+1): 
                   nom_ilot=f"{Nom_Projet}-I{str(index).zfill(2)}" 
                   sql_ilot="""
                   INSERT INTO ilots(agence_id,lotissement_id,nom_ilot,superficie,description)
                   VALUES(%s,%s,%s,%s,%s)
                   """
                   cursor.execute(sql_ilot,(agences,lotissement_id,nom_ilot,ilot_superficie,f"ilots du projet {Nom_Projet}"))
            
            conn.commit()  
    except pymysql.MySQLError as e:
         print(f"Erreur MySQL : {e}")
         return False 
   
def Creat_locale(Ville,Desciption,status,id,agences):
    try:
        with connexion() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) FROM localites WHERE id = %s",(id,))
                existe=cursor.fetchone()[0]
                if existe:
                    sql_mj="""UPDATE localites
                    SET ville=%s, description=%s, Status=%s
                    WHERE id=%s and agence_id=%s
                    """
                    cursor.execute(sql_mj,(Ville,Desciption,status,id,agences))
                else:    
                 sql="INSERT INTO localites(agence_id,ville,description,Status) VALUES(%s, %s, %s, %s)"
                 cursor.execute(sql,(id,Ville,Desciption,status))
                 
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