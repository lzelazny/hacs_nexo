[![en](https://img.shields.io/badge/lang-en-red.svg)](https://github.com/lzelazny/home-assistant-nexo/blob/main/README.md)
[![pl](https://img.shields.io/badge/lang-pl-yellow.svg)](https://github.com/lzelazny/home-assistant-nexo/blob/main/README.pl.md)

# home-assistant-nexo – Nieoficjalna integracja Nexwell/Nexo dla Home Assistant

**Nieoficjalna integracja umożliwiająca udostępnienie urządzeń zarządzanych przez system Nexwell/Nexo za pośrednictwem Karty Multimedialnej.**

## Obsługiwane zasoby:

- **Oświetlenie i LED** – Włącz / Wyłącz oraz jasność zasobów ściemnianych
- **Ściemniacze i grupy oświetlenia** – Regulacja jasności, także grup LED
- **Przełączniki i grupy wyjść** – Włącz / Wyłącz
- **Czujniki binarne** – Włącz / Wyłącz  
- **Czujniki analogowe**  
- **Rolety** – Otwórz / Zamknij / Zatrzymaj / Ustaw pozycję  
- **Temperatura**  
- **Termostaty**  
- **Bramy**  
- **Strefy alarmowe**  
- **Lokalna stacja pogodowa** – Temperatura, wiatr i pomiary światła
- **Komendy zewnętrzne** – Przyciski uruchamiające automatykę Nexo

### Przyciski komend

Komendy zgłaszane przez mostek są dodawane automatycznie, również po uruchomieniu
integracji. Aby podać nazwy ręcznie, otwórz **Konfiguruj** w integracji Nexo i wpisz
nazwy oddzielone przecinkami w polu **External commands**. Zapis opcji przeładowuje
dany wpis integracji. Przyciski korzystają z aktualnego połączenia swojego mostka.

### Pogoda lokalna

Dane pochodzą z komunikatów `set_weather` Karty Multimedialnej. Encja pogody staje
się dostępna po otrzymaniu pomiarów. Temperatura jest przekazywana w °C, a prędkość
wiatru w m/s; Home Assistant przelicza jednostki zgodnie z ustawieniami.
Zewnętrzna usługa prognozy nie jest wymagana.

## Instalacja

Wymagany **Home Assistant 2026.11.0 lub nowszy** oraz Karta Multimedialna Nexwell dostępna w sieci.

### Marketplace / HACS (zalecane)

1. [Otwórz Nexo w Marketplace / HACS](https://my.home-assistant.io/redirect/hacs_repository/?owner=lzelazny&repository=home-assistant-nexo&category=integration) i dodaj repozytorium niestandardowe, jeśli pojawi się takie pytanie.
2. Pobierz integrację i uruchom ponownie Home Assistant, jeśli będzie to wymagane.
3. Otwórz **Ustawienia → Urządzenia i usługi → Dodaj integrację → nexo** i podaj adres IP oraz port karty (domyślnie 8766).

Do czasu przyjęcia do publicznego katalogu użyj powyższego linku lub dodaj `https://github.com/lzelazny/home-assistant-nexo` jako repozytorium niestandardowe typu **Integration**.

Nowe wydania pojawiają się w aktualizacjach Marketplace / HACS. Przeczytaj informacje o wydaniu, zainstaluj aktualizację i uruchom ponownie Home Assistant, gdy będzie to wymagane.

### Instalacja ręczna


Aby zainstalować integrację:

1. **Skopiuj folder `nexo`** do katalogu `custom_components` w Home Assistant.

   ![Struktura folderów](img/folder_structure.jpg)

2. **Zrestartuj Home Assistant.**  
3. Przejdź do **Ustawienia → Dodaj integrację → nexo**.

   ![Dodaj integrację](img/add_integration.jpg)

4. **Wprowadź adres IP** Karty Multimedialnej Nexwell.

   ![Kreator konfiguracji](img/config_wizard.jpg)

5. **Gotowe! Ciesz się integracją.**

   ![Ciesz się](img/enjoy.jpg)

## Licencja

Projekt jest objęty licencją [Apache 2.0 License](https://github.com/lzelazny/home-assistant-nexo/blob/main/LICENSE).
