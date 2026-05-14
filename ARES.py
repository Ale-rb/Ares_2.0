import sqlite3
import pandas as pd

# Connessione al database
db_connection = sqlite3.connect('ares.db')
db_cursor = db_connection.cursor()

# CREATE DB - Assicurati che i nomi colonne siano coerenti
db_cursor.execute('''
CREATE TABLE IF NOT EXISTS utenti (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT,
    cognome TEXT,
    password TEXT,
    privilegio TEXT
)
''')

def check_user(full_name):
    db_cursor.execute("SELECT * FROM utenti WHERE (nome||' '||cognome)=?", (full_name,))
    result = db_cursor.fetchone()
    if result:
        return True
    else:
        return False
    
def search_user():
    search_name = input("Inserisci nome utente da cercare: ")
    search_surname = input("Inserisci cognome utente da cercare: ")
    
    query = "SELECT * FROM utenti WHERE nome=? AND cognome=?"
    db_cursor.execute(query, (search_name, search_surname))
    
    result = db_cursor.fetchone()
    if result:
        print("Utente presente nel Database!!")
        return True
    else:
        print("Utente non presente nel Database")
        choice = input("Vuoi aggiungere l'utente all'elenco? si/no: ")
        if choice == 'si':
            new_pw = input("Inserisci password nuovo utente: ")
            new_priv = input("Inserisci privilegio nuovo utente ADMIN/USER: ")
            add_user(search_name, search_surname, new_pw, new_priv)
        return False

def verify_password(full_name, input_password):
    db_cursor.execute("SELECT * FROM utenti WHERE (nome||' '||cognome)=? AND password=?", (full_name, input_password))
    result = db_cursor.fetchone()
    if result:
        print("Password corretta!!")
        return True
    else:
        print("Password Errata!!")
        return False
    
def check_privileges(full_name, input_password):
    db_cursor.execute("SELECT * FROM utenti WHERE (nome||' '||cognome)=? AND password=? AND privilegio='ADMIN'", (full_name, input_password))
    result = db_cursor.fetchone()
    return True if result else False
    
def add_user(name, surname, password, privilege):
    query = "INSERT INTO utenti (nome, cognome, password, privilegio) VALUES (?, ?, ?, ?)"
    db_cursor.execute(query, (name, surname, password, privilege))
    db_connection.commit()
    print("Utente aggiunto con successo!")

def delete_user(name_to_remove):
    db_cursor.execute("SELECT COUNT(*) FROM utenti WHERE (nome||' '||cognome)=?", (name_to_remove,))
    count = db_cursor.fetchone()[0]
    
    if count == 1:
        confirm = input(f"Sei sicuro di voler eliminare {name_to_remove}? si/no: ")
        if confirm == 'si':
            db_cursor.execute("DELETE FROM utenti WHERE (nome||' '||cognome) = ?", (name_to_remove,))
            db_connection.commit()
            print("Eliminazione completata")
    elif count > 1:
        print(f"ATTENZIONE!! {count} utenti trovati:")
        query_duplicates = "SELECT id, nome, cognome, privilegio FROM utenti WHERE (nome||' '||cognome) = ?"
        df_duplicates = pd.read_sql_query(query_duplicates, db_connection, params=(name_to_remove,))
        print(df_duplicates)
        id_to_delete = input("Digitare ID dell'utente da rimuovere: ")
        if id_to_delete.isdigit():
            db_cursor.execute("DELETE FROM utenti WHERE id = ?", (id_to_delete,))
            db_connection.commit()
            print("Eliminazione completata")
        else:
            print("Errore: devi inserire un ID numerico valido.")
    else:
        print("Impossibile procedere: utente non presente nel Database")

def change_personal_password(full_name, new_password):
    if check_user(full_name):
        query = "UPDATE utenti SET password=? WHERE (nome||' '||cognome) = ?"
        db_cursor.execute(query, (new_password, full_name))
        db_connection.commit()
        print("Password aggiornata")
    else:
        print("Modifica non riuscita")
        
def change_user_password(new_password):
    target_user = input("Inserisci Nome e Cognome utente: ")
    if check_user(target_user):
        query = "UPDATE utenti SET password=? WHERE (nome||' '||cognome) = ?"
        db_cursor.execute(query, (new_password, target_user))
        db_connection.commit()
        print("Password aggiornata")
    else:
        print("Modifica non riuscita")
         
def modify_privilege(full_name, new_priv):
    if check_user(full_name):
        query = "UPDATE utenti SET privilegio=? WHERE (nome||' '||cognome) = ?"
        db_cursor.execute(query, (new_priv, full_name))
        db_connection.commit()
        print("Privilegio aggiornato")
    else:
        print("Modifica non riuscita")

def show_database_user():
    df = pd.read_sql_query("SELECT id, nome, cognome FROM utenti", db_connection)
    print(df)
    
def show_database():
    df = pd.read_sql_query("SELECT * FROM utenti", db_connection)
    print(df)

def admin_menu(full_name):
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
            show_database()
            input("\nPremi INVIO per tornare al menu...")
        elif choice == "2":
            search_user()
        elif choice == "3":
            new_pw = input("Fai inserire la nuova password: ")
            change_user_password(new_pw)
        elif choice == "4":
            new_pw = input("Inserisci la tua nuova password: ")
            change_personal_password(full_name, new_pw)
        elif choice == "5":
            n = input("Nome: "); c = input("Cognome: "); p = input("Password: "); pr = input("Privilegio: ")
            add_user(n, c, p, pr)
        elif choice == "6":
            user_to_mod = input("Nome e Cognome utente: ")
            new_p = input("Nuovo privilegio (ADMIN/USER): ")
            modify_privilege(user_to_mod, new_p)
        elif choice == "7":
            user_to_del = input("Nome e Cognome utente da rimuovere: ")
            delete_user(user_to_del)
        elif choice == "8":
            print("Chiusura sessione ARES...")

def open_user_menu(full_name):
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
            show_database_user()
            input("\nPremi INVIO per tornare al menu...")
        elif choice == "2":
            search_user()
        elif choice == "3":
            n = input("Nome: "); c = input("Cognome: "); p = input("Password: "); pr = input("Privilegio: ")
            add_user(n, c, p, pr)
        elif choice == "4":
            new_pw = input("Inserisci la nuova password: ")
            change_personal_password(full_name, new_pw)
        elif choice == "5":
            print("Uscita in corso...")

def main():
    print("---- SISTEMA DI ACCESSO ARES ----")
    full_name = input("Inserisci Nome e Cognome: ").strip()
    if check_user(full_name):
        attempts = 3
        while attempts > 0:
            password = input("Inserisci password: ")
            if verify_password(full_name, password):
                if check_privileges(full_name, password):
                    admin_menu(full_name)
                else:
                    open_user_menu(full_name)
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
    main()
    db_connection.close()
