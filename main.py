import baza

#-----główna funkcja aplikacji-----
def aplikacja():
    while True:
        #--Wyświetlanie menu głównego z opcjami w zależności od statusu logowania--
        print("\n===============================")
        print("   ANALIZATOR WYDATKÓW v2.0")
        print("===============================")
        
        if baza.ZALOGOWANY_Uzytkownik:
            print(f"▶ Zalogowany jako użytkownik: {baza.ZALOGOWANY_Uzytkownik}")
        elif baza.ADMIN_ZALOGOWANY:
            print("▶ Zalogowany jako: Administrator")
        else:
            print("▶ Status: Niezalogowany")
        
        print("\n--- MENU GŁÓWNE ---")
        print("1. Zaloguj się na konto użytkownika")
        print("2. Zaloguj się jako Administrator")
        print("3. Wyloguj się")
        
        if baza.ZALOGOWANY_Uzytkownik:
            print("\n--- OPERACJE UŻYTKOWNIKA ---")
            print("4. Dodaj wydatek")
            print("5. Dodaj przychód")
            print("6. Sprawdź saldo swojego konta")
            print("7. Edytuj saldo swojego konta")
            print("8. Wyszukaj wydatki")
            print("9. Pokaż wykres historii salda (ostatni rok)")

        if baza.ADMIN_ZALOGOWANY:
            print("\n--- PANEL ADMINISTRATORA ---")
            print("10. Dodaj nowe konto użytkownika")
            print("11. Usuń konto użytkownika")
            print("12. Pokaż listę wszystkich kont")

        print("\n0. Zakończ program")
        print("-------------------------------")
        wybor = input("Wybierz opcję: ")

        #--Obsługa wyboru użytkownika z menu głównego--
        if wybor == '1':
            baza.Auth.login()
        elif wybor == '2':
            baza.Auth.admin_login()
        elif wybor == '3':
            baza.Auth.logout()
        elif wybor == '4' and baza.ZALOGOWANY_Uzytkownik:
            baza.Wydatki.dodaj_wydatek()
        elif wybor == '5' and baza.ZALOGOWANY_Uzytkownik:
            baza.Konta.dodaj_przychod()
        elif wybor == '6' and baza.ZALOGOWANY_Uzytkownik:
            baza.Konta.saldo_konta()
        elif wybor == '7' and baza.ZALOGOWANY_Uzytkownik:
            baza.Konta.edytuj_saldo()
        elif wybor == '8' and baza.ZALOGOWANY_Uzytkownik:
            print("Wyszukaj po: 1. Nazwie, 2. Dacie, 3. Kwocie")
            wybor2 = input("Wybór: ")
            if wybor2 == '1':
                baza.Wydatki.wyszukaj_nazwa()
            elif wybor2 == '2':
                baza.Wydatki.wyszukaj_data()
            elif wybor2 == '3':
                baza.Wydatki.wyszukaj_kwota()
        elif wybor == '9' and baza.ZALOGOWANY_Uzytkownik:
            baza.Konta.wykres_salda_w_czasie()
        elif wybor == '10' and baza.ADMIN_ZALOGOWANY:
            baza.Konta.dodaj()
        elif wybor == '11' and baza.ADMIN_ZALOGOWANY:
            baza.Konta.usun()
        elif wybor == '12' and baza.ADMIN_ZALOGOWANY:
            baza.Konta.lista_kont()
        elif wybor == '0':
            print("Do widzenia!")
            baza.conn.close()
            break
        else:
            print("\n(!) Nieprawidłowy wybór lub brak uprawnień. Spróbuj ponownie.")

#-----Uruchomienie aplikacji-----
if __name__ == "__main__":
    aplikacja()