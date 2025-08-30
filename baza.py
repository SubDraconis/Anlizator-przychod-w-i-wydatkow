
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import sqlite3
import os
from datetime import date, datetime

#-----Łączenie lub tworzenie bazy danych-----
script_dir = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(script_dir, 'baza_danych.db')

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

#--Tworzenie tabel w bazie danych, jeśli nie istnieją--
cursor.execute("""
CREATE TABLE IF NOT EXISTS wydatki (
    id INTEGER PRIMARY KEY,
    nazwa TEXT,
    kwota REAL,
    data_zakupu DATE,
    id_konta INTEGER,
    FOREIGN KEY (id_konta) REFERENCES konta (id)
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS konta (
    id INTEGER PRIMARY KEY,
    nazwa TEXT UNIQUE NOT NULL,
    saldo REAL,
    haslo TEXT
)
""")
cursor.execute("""
CREATE TABLE IF NOT EXISTS historia_salda (
    id INTEGER PRIMARY KEY,
    id_konta INTEGER,
    saldo REAL,
    data DATE,
    FOREIGN KEY (id_konta) REFERENCES konta (id)
)
""")

#-----Globalne zmienne-----
ZALOGOWANY_Uzytkownik = None
ADMIN_ZALOGOWANY = False
ADMIN_PASSWORD = "admin"

#-----Funkcje i klasy do obsługi aplikacji-----
#--funkcja do zapisu historii salda--
def _zapisz_historie_salda(id_konta, nowe_saldo):
    """Pomocnicza funkcja do zapisu zmiany salda w historii."""
    dzisiejsza_data = date.today().strftime("%Y-%m-%d")
    cursor.execute(
        "INSERT INTO historia_salda (id_konta, saldo, data) VALUES (?, ?, ?)",
        (id_konta, nowe_saldo, dzisiejsza_data)
    )
    conn.commit()

#--Klasa do obsługi logowania i wylogowywania--
class Login:
    #-Logowanie użytkownika--
    @staticmethod
    def login():
        global ZALOGOWANY_Uzytkownik, ADMIN_ZALOGOWANY
        if ZALOGOWANY_Uzytkownik or ADMIN_ZALOGOWANY:
            print("Ktoś jest już zalogowany. Wyloguj się, aby zmienić konto.")
            return
        nazwa = input("Podaj nazwę konta: ")
        haslo = input(f"Podaj hasło do konta '{nazwa}': ")
        cursor.execute("SELECT haslo FROM konta WHERE nazwa = ?", (nazwa,))
        wynik = cursor.fetchone()
        if wynik and haslo == wynik[0]:
            ZALOGOWANY_Uzytkownik = nazwa
            print(f"Zalogowano pomyślnie jako '{nazwa}'.")
        else:
            print("Błędna nazwa użytkownika lub hasło.")
    #-Logowanie administratora--
    @staticmethod
    def admin_login():
        global ADMIN_ZALOGOWANY, ZALOGOWANY_Uzytkownik
        if ADMIN_ZALOGOWANY:
            print("Administrator jest już zalogowany.")
            return
        if ZALOGOWANY_Uzytkownik:
            print(f"Użytkownik '{ZALOGOWANY_Uzytkownik}' jest zalogowany. Wyloguj się najpierw.")
            return
        haslo = input("Podaj hasło administratora: ")
        if haslo == ADMIN_PASSWORD:
            ADMIN_ZALOGOWANY = True
            print("Zalogowano jako administrator.")
        else:
            print("Błędne hasło administratora.")
    #-Wylogowywanie użytkownika lub administratora--
    @staticmethod
    def logout():
        global ZALOGOWANY_Uzytkownik, ADMIN_ZALOGOWANY
        if ZALOGOWANY_Uzytkownik:
            print(f"Wylogowano użytkownika '{ZALOGOWANY_Uzytkownik}'.")
            ZALOGOWANY_Uzytkownik = None
        elif ADMIN_ZALOGOWANY:
            print("Wylogowano administratora.")
            ADMIN_ZALOGOWANY = False
        else:
            print("Nikt nie jest zalogowany.")

#--Klasa do obsługi kont i salda--
class Konta:
    #-Sprawdzanie salda konta--
    @staticmethod
    def saldo_konta():
        if not ZALOGOWANY_Uzytkownik:
            print("Musisz być zalogowany jako użytkownik, aby sprawdzić saldo.")
            return
        cursor.execute("SELECT saldo FROM konta WHERE nazwa = ?", (ZALOGOWANY_Uzytkownik,))
        wynik = cursor.fetchone()
        if wynik:
            saldo = wynik[0]
            print(f"Saldo konta '{ZALOGOWANY_Uzytkownik}': {saldo if saldo is not None else 'nieustawione'}")
    #-Dodawanie nowego konta (admin)--
    @staticmethod
    def dodaj():
        if not ADMIN_ZALOGOWANY:
            print("Tylko administrator może dodawać nowe konta.")
            return
        nazwa = input("Podaj nazwę nowego konta: ")
        try:
            saldo_str = input("Podaj saldo początkowe (domyślnie 0): ")
            saldo = float(saldo_str) if saldo_str else 0.0
        except ValueError:
            print("Błędna wartość salda. Ustawiono na 0.")
            saldo = 0.0
        haslo = input("Ustaw hasło dla konta: ")
        try:
            cursor.execute("INSERT INTO konta (nazwa, saldo, haslo) VALUES (?, ?, ?)", (nazwa, saldo, haslo))
            conn.commit()
            print(f"Konto '{nazwa}' dodane pomyślnie.")
            cursor.execute("SELECT id FROM konta WHERE nazwa = ?", (nazwa,))
            id_konta = cursor.fetchone()[0]
            _zapisz_historie_salda(id_konta, saldo)
        except sqlite3.IntegrityError:
            print("Konto o tej nazwie już istnieje!")
    #-Usuwanie konta (admin)--
    @staticmethod
    def usun():
        if not ADMIN_ZALOGOWANY:
            print("Tylko administrator może usuwać konta.")
            return
        Konta.lista_kont()
        nazwa = input("Podaj nazwę konta do usunięcia: ")
        cursor.execute("SELECT id FROM konta WHERE nazwa = ?", (nazwa,))
        wynik = cursor.fetchone()
        if not wynik:
            print("Konto o podanej nazwie nie istnieje.")
            return
        id_konta = wynik[0]
        potwierdzenie = input(f"Czy na pewno chcesz usunąć konto '{nazwa}' oraz całą jego historię? (t/n): ")
        if potwierdzenie.lower() == 't':
            cursor.execute("DELETE FROM konta WHERE id = ?", (id_konta,))
            cursor.execute("DELETE FROM wydatki WHERE id_konta = ?", (id_konta,))
            cursor.execute("DELETE FROM historia_salda WHERE id_konta = ?", (id_konta,))
            conn.commit()
            print(f"Konto '{nazwa}' i wszystkie powiązane dane zostały usunięte.")
        else:
            print("Anulowano usuwanie konta.")
    #-Dodawanie przychodu--
    @staticmethod
    def dodaj_przychod():
        if not ZALOGOWANY_Uzytkownik:
            print("Musisz być zalogowany, aby dodać przychód.")
            return
        try:
            kwota = float(input("Podaj kwotę przychodu: "))
            if kwota <= 0:
                print("Kwota musi być dodatnia.")
                return
        except ValueError:
            print("Błędna kwota!")
            return
        cursor.execute("UPDATE konta SET saldo = saldo + ? WHERE nazwa = ?", (kwota, ZALOGOWANY_Uzytkownik))
        cursor.execute("SELECT id, saldo FROM konta WHERE nazwa = ?", (ZALOGOWANY_Uzytkownik,))
        id_konta, nowe_saldo = cursor.fetchone()
        _zapisz_historie_salda(id_konta, nowe_saldo)
        conn.commit()
        print(f"Dodano przychód {kwota} zł do konta '{ZALOGOWANY_Uzytkownik}'. Nowe saldo: {nowe_saldo} zł.")
    #-Edycja salda konta--
    @staticmethod
    def edytuj_saldo():
        if not ZALOGOWANY_Uzytkownik:
            print("Musisz być zalogowany, aby edytować swoje saldo.")
            return
        try:
            nowe_saldo_str = input(f"Edytujesz konto '{ZALOGOWANY_Uzytkownik}'. Podaj nowe saldo: ")
            nowe_saldo = float(nowe_saldo_str)
            cursor.execute("UPDATE konta SET saldo = ? WHERE nazwa = ?", (nowe_saldo, ZALOGOWANY_Uzytkownik))
            cursor.execute("SELECT id FROM konta WHERE nazwa = ?", (ZALOGOWANY_Uzytkownik,))
            id_konta = cursor.fetchone()[0]
            _zapisz_historie_salda(id_konta, nowe_saldo)
            conn.commit()
            print(f"Saldo konta '{ZALOGOWANY_Uzytkownik}' zostało zmienione na {nowe_saldo}.")
        except ValueError:
            print("To nie jest prawidłowa liczba. Spróbuj ponownie.")
    #-Wyświetlanie listy wszystkich kont (admin)--
    @staticmethod
    def lista_kont():
        if not ADMIN_ZALOGOWANY:
            print("Tylko administrator może wyświetlić listę wszystkich kont.")
            return
        cursor.execute("SELECT nazwa, saldo FROM konta")
        konta = cursor.fetchall()
        if not konta:
            print("W bazie danych nie ma żadnych kont.")
            return
        print("\n--- Lista Wszystkich Kont ---")
        for k in konta:
            print(f"- Nazwa: {k[0]:<15} | Saldo: {k[1] if k[1] is not None else 'Brak danych'}")
        print("----------------------------\n")
    #-Generowanie wykresu historii salda w czasie (ostatni rok)--
    @staticmethod
    def wykres_salda_w_czasie():
        if not ZALOGOWANY_Uzytkownik:
            print("Musisz być zalogowany, aby zobaczyć wykres swojego salda.")
            return
        cursor.execute("SELECT id FROM konta WHERE nazwa = ?", (ZALOGOWANY_Uzytkownik,))
        id_konta = cursor.fetchone()[0]
        cursor.execute("""
            SELECT data, saldo FROM historia_salda
            WHERE id_konta = ? AND data >= date('now', '-1 year')
            ORDER BY data ASC
        """, (id_konta,))
        dane = cursor.fetchall()
        if len(dane) < 2:
            print("Masz zbyt mało danych z ostatniego roku, aby wygenerować wykres (potrzebne są co najmniej 2 punkty).")
            return
        daty_str = [wiersz[0] for wiersz in dane]
        daty = [datetime.strptime(d, "%Y-%m-%d").date() for d in daty_str]
        salda = [wiersz[1] for wiersz in dane]
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(daty, salda, marker='o', linestyle='-', color='royalblue')
        ax.set_xlabel('Data', fontsize=12)
        ax.set_ylabel('Saldo (zł)', fontsize=12)
        ax.set_title(f'Historia salda dla konta "{ZALOGOWANY_Uzytkownik}" (Ostatni rok)', fontsize=14)
        ax.grid(True, which='both', linestyle='--', linewidth=0.5)
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        ax.xaxis.set_major_locator(mdates.AutoDateLocator())
        fig.autofmt_xdate()
        plt.tight_layout()
        plt.show()

#--Klasa do obsługi wydatków--
class Wydatki:
    #-Dodawanie wydatku--
    @staticmethod
    def dodaj_wydatek():
        if not ZALOGOWANY_Uzytkownik:
            print("Musisz być zalogowany, aby dodać wydatek.")
            return
        nazwa_wydatku = input("Podaj nazwę wydatku: ")
        try:
            kwota = float(input("Podaj kwotę wydatku: "))
        except ValueError:
            print("Błędna kwota!")
            return
        data_zakupu = input("Podaj datę zakupu (YYYY-MM-DD) [Enter = dziś]: ")
        if not data_zakupu:
            data_zakupu = date.today().strftime("%Y-%m-%d")
        cursor.execute("SELECT id FROM konta WHERE nazwa = ?", (ZALOGOWANY_Uzytkownik,))
        id_konta = cursor.fetchone()[0]
        cursor.execute(
            "INSERT INTO wydatki (nazwa, kwota, data_zakupu, id_konta) VALUES (?, ?, ?, ?)",
            (nazwa_wydatku, kwota, data_zakupu, id_konta)
        )
        cursor.execute("UPDATE konta SET saldo = saldo - ? WHERE nazwa = ?", (kwota, ZALOGOWANY_Uzytkownik))
        cursor.execute("SELECT saldo FROM konta WHERE id = ?", (id_konta,))
        nowe_saldo = cursor.fetchone()[0]
        _zapisz_historie_salda(id_konta, nowe_saldo)
        conn.commit()
        print(f"Dodano wydatek '{nazwa_wydatku}' i obciążono konto '{ZALOGOWANY_Uzytkownik}'.")
    #-Wyszukiwanie wydatków (nazwa)-
    @staticmethod
    def wyszukaj_nazwa():
        nazwa = input("Podaj fragment nazwy wydatku do wyszukania: ")
        cursor.execute("SELECT nazwa, kwota, data_zakupu FROM wydatki WHERE nazwa LIKE ?", ('%' + nazwa + '%',))
        wyniki = cursor.fetchall()
        if not wyniki:
            print("Nie znaleziono wydatków o tej nazwie.")
            return
        for w in wyniki:
            print(f"Znaleziono: {w[0]} - {w[1]} zł - {w[2]}")
    #-Wyszukiwanie wydatków (data)-
    @staticmethod
    def wyszukaj_data():
        data_zakupu = input("Podaj datę zakupu do wyszukania (YYYY-MM-DD): ")
        cursor.execute("SELECT nazwa, kwota, data_zakupu FROM wydatki WHERE data_zakupu = ?", (data_zakupu,))
        wyniki = cursor.fetchall()
        if not wyniki:
            print("Nie znaleziono wydatków z tego dnia.")
            return
        for w in wyniki:
            print(f"Znaleziono: {w[0]} - {w[1]} zł - {w[2]}")
    #-Wyszukiwanie wydatków (kwota)-
    @staticmethod
    def wyszukaj_kwota():
        try:
            kwota = float(input("Podaj kwotę wydatku do wyszukania: "))
        except ValueError:
            print("Błędna kwota!")
            return
        cursor.execute("SELECT nazwa, kwota, data_zakupu FROM wydatki WHERE kwota = ?", (kwota,))
        wyniki = cursor.fetchall()
        if not wyniki:
            print("Nie znaleziono wydatków o tej kwocie.")
            return
        for w in wyniki:
            print(f"Znaleziono: {w[0]} - {w[1]} zł - {w[2]}")