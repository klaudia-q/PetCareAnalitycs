# PetCare Analytics

> 🇬🇧 [English version](README.md)

> Generator syntetycznych danych i środowisko do nauki analytics engineering w domenie SaaS dla branży weterynaryjnej.
> Dane generowane są w Pythonie z Faker, ładowane do DuckDB i modelowane w dbt (raw → staging → marts).

## Czym jest ten projekt

PetCare to projekt o **dwóch zastosowaniach**:

1. **Strona producenta** — generuje realistyczny, celowo wadliwy syntetyczny dataset dla platformy SaaS z branży weterynaryjnej (klienci, usługi, zamówienia, płatności, terminy, personel). Dataset jest zaprojektowany tak, aby **analitycy danych mogli ćwiczyć SQL, joiny, deduplikację i kontrolę jakości danych** na wielu powiązanych plikach CSV.

2. **Strona konsumenta** — ten sam dataset służy jako środowisko do nauki **analytics engineering** z DuckDB i dbt: modelowanie wymiarowe, testy, snapshoty, dokumentacja.

"Celowe błędy" są sercem projektu. Generator świadomie wprowadza:

- **~2% zduplikowanych transakcji** w tabeli płatności (do testowania unikalności)
- **~5% rozbieżności cenowych** między sumą zamówienia a sumą pozycji (do testowania integralności danych)
- Anulowane zamówienia, zwrócone płatności, niedostępne terminy — brudna rzeczywistość prowadzenia biznesu

## Stack

| Warstwa          | Narzędzie             | Dlaczego                                               |
|------------------|-----------------------|--------------------------------------------------------|
| Generowanie danych | Python + Faker      | Realistyczne dane syntetyczne, pełna kontrola nad anomaliami |
| Przechowywanie   | DuckDB                | Szybkie OLAP, jeden plik, zero infrastruktury          |
| Transformacje    | dbt-core + dbt-duckdb | Branżowy standard analytics engineering                |
| Dokumentacja     | dbt docs (generowane) | Automatyczny lineage i opisy kolumn                    |

## Struktura repozytorium

```
PetCareAnalitycs/
├── PetCareSaas.py           # Generator danych (Faker → CSV)
├── init_db.py               # Ładowanie CSV → DuckDB
├── petcare.db               # Plik DuckDB (nie w git)
├── *.csv                    # Wygenerowane dane (nie w git)
├── requirements.txt         # Zależności Python
├── profiles.yml.example     # Szablon profilu dbt
├── data_quality/            # (planowane) własne walidatory
├── utils/                   # (planowane) współdzielone helpery
└── petcare_transform/       # Projekt dbt
    ├── dbt_project.yml
    ├── models/
    │   ├── staging/         # 1 widok na tabelę źródłową — typowanie, nazwy, normalizacja
    │   └── marts/           # Wymiary i fakty (model gwiazdkowy)
    ├── tests/               # Własne testy singularne (np. integralność cen)
    ├── snapshots/           # (planowane) historia SCD Type 2
    └── macros/              # (planowane) makra Jinja
```

## Szybki start

**Wymagania:** Python 3.11+, Git.

```bash
# 1. Sklonuj repozytorium
git clone <repo-url> petcare-analytics
cd petcare-analytics

# 2. Utwórz środowisko wirtualne
python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # Linux/Mac

# 3. Zainstaluj zależności
pip install -r requirements.txt

# 4. Wygeneruj dataset (tworzy 7 plików CSV)
python PetCareSaas.py

# 5. Załaduj CSV do DuckDB (tworzy petcare.db)
python init_db.py

# 6. Skonfiguruj profil dbt
# Skopiuj profiles.yml.example do ~/.dbt/profiles.yml
# Zaktualizuj ścieżkę do lokalnego pliku petcare.db

# 7. Uruchom pipeline dbt
cd petcare_transform
dbt debug                          # sprawdź połączenie
dbt run                            # zbuduj wszystkie modele
dbt test                           # uruchom wszystkie testy
dbt docs generate && dbt docs serve  # przeglądaj lineage w przeglądarce
```

## Co otrzymujesz po `dbt run`

Trzy warstwy danych, wszystkie w `petcare.db`:

- **Raw** (7 tabel): `users`, `staff`, `services`, `orders`, `order_items`, `payments`, `appointments` — bezpośrednio z CSV, bez typowania, z polskimi etykietami.
- **Staging** (7 widoków, prefiks `stg_`): oczyszczone i otypowane, kolumny przemianowane, statusy znormalizowane do angielskiego. Materializowane jako widoki (zawsze świeże, zero kosztów storage).
- **Marts** (3 tabele): model wymiarowy — `dim_users`, `dim_services`, `fct_orders`. Materializowane jako tabele (szybkie zapytania).

## Zestaw testów

```
dbt test
```

38 testów łącznie:
- **36 przechodzi** — `not_null`, `unique`, `accepted_values` dla wszystkich modeli
- **2 celowo nie przechodzi** — własne testy singularne wykrywające zaszyте anomalie:
  - `assert_order_total_matches_items` — znajduje ~73 zamówienia z rozbieżnościami cenowymi (~6%)
  - `payments` — znajduje ~21 zduplikowanych ID transakcji (~2%)

## Od czego zacząć czytać kod

1. **Ten README** — co i dlaczego
2. **`PetCareSaas.py`** — jak generowane są dane (zwróć uwagę na logikę anomalii)
3. **`petcare_transform/models/staging/sources.yml`** — jakie tabele źródłowe istnieją
4. **`petcare_transform/models/staging/`** — zacznij od `stg_orders.sql`, potem `stg_payments.sql`
5. **`petcare_transform/models/marts/`** — najpierw `fct_orders.sql` (logika deduplikacji), potem wymiary

## Licencja i dane

Wszystkie dane są **syntetyczne**. Brak prawdziwych danych osobowych. Generator używa Faker z polską lokalizacją do tworzenia realistycznie wyglądających, ale fikcyjnych użytkowników, adresów i identyfikatorów podobnych do PESEL.
