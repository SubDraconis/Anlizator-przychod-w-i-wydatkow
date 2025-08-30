# Analizator Przychodów i Wydatków w Pythonie

## Opis projektu

Analizator Przychodów i Wydatków to aplikacja konsolowa napisana w Pythonie, która pozwala na ręczne zarządzanie finansami osobistymi lub małego projektu. Wszystkie dane są przechowywane w bazie SQLite, a obsługa odbywa się przez intuicyjne menu tekstowe.

Aplikacja umożliwia:
- Tworzenie i usuwanie kont użytkowników (tylko administrator)
- Logowanie użytkownika i administratora (z hasłem)
- Dodawanie przychodów i wydatków
- Sprawdzanie oraz edycję salda konta
- Wyszukiwanie wydatków według nazwy, daty lub kwoty
- Wyświetlanie historii salda w formie wykresu liniowego (ostatni rok)
- Bezpieczne zarządzanie dostępem (hasła, uprawnienia admina)

## Funkcje

- **Dodawanie i usuwanie kont** – tylko administrator może dodawać i usuwać konta użytkowników
- **Logowanie** – użytkownik loguje się na swoje konto, administrator na panel admina
- **Dodawanie przychodów i wydatków** – każda operacja aktualizuje saldo i historię
- **Edycja salda** – użytkownik może ręcznie zmienić saldo swojego konta
- **Wyszukiwanie wydatków** – według nazwy, daty lub kwoty
- **Wykres salda** – wykres liniowy salda z ostatniego roku (matplotlib)
- **Historia salda** – każda zmiana salda jest zapisywana w historii
- **Uprawnienia** – operacje administracyjne dostępne tylko po zalogowaniu jako admin

## Wymagania

- Python 3.8 lub nowszy
- matplotlib
- sqlite3 (wbudowana w Pythona)
- os (wbudowana w Pythona)

Aby zainstalować matplotlib:
```bash
pip install matplotlib
```

## Szybki start

1. Uruchom plik `main.py`:
   ```bash
   python main.py
   ```
2. Postępuj zgodnie z instrukcjami w menu.
3. Pierwsze konto administratora ma domyślne hasło: `admin` (możesz zmienić w kodzie).

## Struktura bazy danych

- **konta** – nazwa, saldo, hasło
- **wydatki** – nazwa, kwota, data zakupu, id_konta
- **historia_salda** – id_konta, saldo, data

## Przykładowe operacje

- Dodaj konto użytkownika (admin)
- Zaloguj się jako użytkownik
- Dodaj wydatek lub przychód
- Sprawdź saldo
- Wyświetl wykres historii salda
- Wyszukaj wydatki według nazwy, daty lub kwoty

## Bezpieczeństwo

- Hasła użytkowników są przechowywane w bazie (plaintext – do użytku lokalnego)
- Dostęp do operacji administracyjnych wymaga zalogowania jako admin

## Autor

Maciej Kubiczek

## Licencja

Projekt udostępniany na licencji GNU GENERAL PUBLIC LICENSE Version 3, 29 June 2007 (plik License.md).