import sqlite3
import pandas as pd


class ARES:
    def __init__(self):
        self.connection = sqlite3.connect('ares.db')
        self.cursor = self.connection.cursor()
        self.Crate_Table()
    def close(self):
        self.connection.close()

    def Crate_Table(self):
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS utenti (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            cognome TEXT,
            password TEXT,
            privilegio TEXT
        )
        ''')
    
    def check_user(self,full_name):
        self.cursor.execute("SELECT * FROM utenti WHERE (nome||' '||cognome)=?", (full_name,))
        result = self.cursor.fetchone()
        if result:
            return True
        else:
            return False
        
    def search_user(self):
        search_name = input("Inserisci nome utente da cercare: ")
        search_surname = input("Inserisci cognome utente da cercare: ")
        
        query = "SELECT * FROM utenti WHERE nome=? AND cognome=?"
        self.cursor.execute(query, (search_name, search_surname))
        
        result = self.cursor.fetchone()
        if result:
            print("Utente presente nel Database!!")
            return True
        else:
            print("Utente non presente nel Database")
            choice = input("Vuoi aggiungere l'utente all'elenco? si/no: ")
            if choice == 'si':
                new_pw = input("Inserisci password nuovo utente: ")
                new_priv = input("Inserisci privilegio nuovo utente ADMIN/USER: ")
                self.add_user(search_name, search_surname, new_pw, new_priv)
            return False
    
    def verify_password(self,full_name, input_password):
        self.cursor.execute("SELECT * FROM utenti WHERE (nome||' '||cognome)=? AND password=?", (full_name, input_password))
        result = self.cursor.fetchone()
        if result:
            print("Password corretta!!")
            return True
        else:
            print("Password Errata!!")
            return False
        
    def check_privileges(self,full_name, input_password):
        self.cursor.execute("SELECT * FROM utenti WHERE (nome||' '||cognome)=? AND password=? AND privilegio='ADMIN'", (full_name, input_password))
        result = self.cursor.fetchone()
        return True if result else False
        
    def add_user(self,name, surname, password, privilege):
        query = "INSERT INTO utenti (nome, cognome, password, privilegio) VALUES (?, ?, ?, ?)"
        self.cursor.execute(query, (name, surname, password, privilege))
        self.connection.commit()
        print("Utente aggiunto con successo!")
    
    def delete_user(self,name_to_remove):
        self.cursor.execute("SELECT COUNT(*) FROM utenti WHERE (nome||' '||cognome)=?", (name_to_remove,))
        count = self.cursor.fetchone()[0]
        
        if count == 1:
            confirm = input(f"Sei sicuro di voler eliminare {name_to_remove}? si/no: ")
            if confirm == 'si':
                self.cursor.execute("DELETE FROM utenti WHERE (nome||' '||cognome) = ?", (name_to_remove,))
                self.connection.commit()
                print("Eliminazione completata")
        elif count > 1:
            print(f"ATTENZIONE!! {count} utenti trovati:")
            query_duplicates = "SELECT id, nome, cognome, privilegio FROM utenti WHERE (nome||' '||cognome) = ?"
            df_duplicates = pd.read_sql_query(query_duplicates, self.connection, params=(name_to_remove,))
            print(df_duplicates)
            id_to_delete = input("Digitare ID dell'utente da rimuovere: ")
            if id_to_delete.isdigit():
                self.cursor.execute("DELETE FROM utenti WHERE id = ?", (id_to_delete,))
                self.connection.commit()
                print("Eliminazione completata")
            else:
                print("Errore: devi inserire un ID numerico valido.")
        else:
            print("Impossibile procedere: utente non presente nel Database")
    
    def change_personal_password(self,full_name, new_password):
        if self.check_user(full_name):
            query = "UPDATE utenti SET password=? WHERE (nome||' '||cognome) = ?"
            self.cursor.execute(query, (new_password, full_name))
            self.connection.commit()
            print("Password aggiornata")
        else:
            print("Modifica non riuscita")
            
    def change_user_password(self,new_password):
        target_user = input("Inserisci Nome e Cognome utente: ")
        if self.check_user(target_user):
            query = "UPDATE utenti SET password=? WHERE (nome||' '||cognome) = ?"
            self.cursor.execute(query, (new_password, target_user))
            self.connection.commit()
            print("Password aggiornata")
        else:
            print("Modifica non riuscita")
             
    def modify_privilege(self,full_name, new_priv):
        if self.check_user(full_name):
            query = "UPDATE utenti SET privilegio=? WHERE (nome||' '||cognome) = ?"
            self.cursor.execute(query, (new_priv, full_name))
            self.connection.commit()
            print("Privilegio aggiornato")
        else:
            print("Modifica non riuscita")
    
    def show_database_user(self):
        df = pd.read_sql_query("SELECT id, nome, cognome FROM utenti", self.connection)
        print(df)
        
    def show_database(self):
        df = pd.read_sql_query("SELECT * FROM utenti", self.connection)
        print(df)
    
    def admin_menu(self,full_name):
        choice = ""
        print(f"\n----------- BENVENUTO {full_name} -----------")
        print("--------- INGRESSO SISTEMA ADMIN ----------")
        while choice != "8":
            print("\n-------------- MENU PRINCIPALE ADMIN ----------------")
            print("1. Vedi lista utenti")
            print("2. Ricerca utenti")
            print("3. Modifica password USER")
            print("4. Modifica password personale")
            print("5. Aggiungi Utente")
            print("6. Modifica privilegio utente")
            print("7. Elimina Utente")
            print("8. Esci")
            choice = input("Inserisci la tua scelta: ")
            
            if choice == "1":
                self.show_database()
                input("\nPremi INVIO per tornare al menu...")
            elif choice == "2":
                self.search_user()
            elif choice == "3":
                new_pw = input("Fai inserire la nuova password: ")
                self.change_user_password(new_pw)
            elif choice == "4":
                new_pw = input("Inserisci la tua nuova password: ")
                self.change_personal_password(full_name, new_pw)
            elif choice == "5":
                n = input("Nome: "); c = input("Cognome: "); p = input("Password: "); pr = input("Privilegio: ")
                self.add_user(n, c, p, pr)
            elif choice == "6":
                user_to_mod = input("Nome e Cognome utente: ")
                new_p = input("Nuovo privilegio (ADMIN/USER): ")
                self.modify_privilege(user_to_mod, new_p)
            elif choice == "7":
                user_to_del = input("Nome e Cognome utente da rimuovere: ")
                self.delete_user(user_to_del)
            elif choice == "8":
                print("Chiusura sessione ARES...")
    
    def open_user_menu(self,full_name):
        choice = ""
        print(f"\n----------- BENVENUTO {full_name} -----------")
        while choice != "5":
            print("\n--------- MENU PRINCIPALE USER --------")
            print("1. Vedi lista utenti (limitata)")
            print("2. Ricerca utenti")
            print("3. Aggiungi Utente")
            print("4. Modifica password personale")
            print("5. Esci")
            choice = input("Inserisci la tua scelta: ")
            
            if choice == "1":
                self.show_database_user()
                input("\nPremi INVIO per tornare al menu...")
            elif choice == "2":
                self.search_user()
            elif choice == "3":
                n = input("Nome: "); c = input("Cognome: "); p = input("Password: "); pr = input("Privilegio: ")
                self.add_user(n, c, p, pr)
            elif choice == "4":
                new_pw = input("Inserisci la nuova password: ")
                self.change_personal_password(full_name, new_pw)
            elif choice == "5":
                print("Uscita in corso...")

    def main(self):
        print("---- SISTEMA DI ACCESSO ARES ----")
        full_name = input("Inserisci Nome e Cognome: ").strip()
        if self.check_user(full_name):
            attempts = 3
            while attempts > 0:
                password = input("Inserisci password: ")
                if self.verify_password(full_name, password):
                    if self.check_privileges(full_name, password):
                        self.admin_menu(full_name)
                    else:
                        self.open_user_menu(full_name)
                    break
                else:
                    attempts -= 1
                    if attempts > 0:
                        print(f"Password errata! Rimangono {attempts} tentativi.")
                    else:
                        print("ACCESSO BLOCCATO: TROPPI TENTATIVI")
        else:
            print("Utente non registrato.")

if __name__ == "__main__":
    ares = ARES()
    try:
        ares.main()
    finally:
        ares.close()
