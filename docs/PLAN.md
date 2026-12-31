# Niskowoda: plan moda MOBA 4v4 do Minecrafta

Stan na 31 grudnia 2026. Gra już istnieje, jak ją uruchomić: [niskowoda/README.md](../niskowoda/README.md).
Pełne opisy postaci są w [POSTACIE.md](POSTACIE.md).

Wszystkie liczby to punkt startowy do strojenia. Nikt jeszcze w to nie grał.

## 1. Co robimy

Strzelanka MOBA zza pleców bohatera, 4 na 4, dwie linie, po dwie osoby na linię.
Od Deadlocka bierzemy tylko gatunek. Postacie, mapa, waluta, budowle, nazwy i wygląd są własne.

Najbliższy istniejący mod to Lanecraft: widok z góry, 5v5, trzy linie, boty. Wygrywamy kamerą, modelami i mapą, nie liczbą bohaterów.

## 2. Mapa

![Schemat mapy](img/mapa.png)

**Motyw (polecany):** zatopione miasto dzwonów, z którego na jeden mecz cofnęło się morze. Morze wraca, więc mecz musi się skończyć i widać to w świecie, a nie tylko na liczniku.
Inne opcje: **Grzbiet** (miasto na grzbiecie idącego kolosa) i **Huta Gwiazd** (nocna odlewnia gwiazd).

| | Falochron | Kanał |
|---|---|---|
| Charakter | wysoko, otwarto | nisko, ciasno |
| Szerokość | 16 bloków | 26 bloków z osłonami |
| Linia strzału | do 50 bloków | 24–28 bloków |
| Pion | dolna półka do obejścia wroga | okna, balkony, wnętrze wraku |
| Zjawisko | Podmuch co 40 s: spycha w bok, wydłuża skoki | Cofka co 60 s: pas wody, który niesie szybciej |
| Budowle | Latarnie | Dźwigi |

- **Środek:** Zatopiony Rynek z katedrą bez dachu. Wieży nie ma, bo nosi ją na grzbiecie boss.
- **Krypta** pod rynkiem łączy linie skrytym przejściem.
- **Symetria:** odbicie lustrzane wschód–zachód. Dekoracje obu stron są różne, kolizje identyczne.
- **Transport:** żywe płaszczki (manty) nad liniami, po dwie osoby na jednej.
- **Własne zasoby:** ok. 80 bloków, ok. 84 rekwizyty, 16 animowanych modeli poza bohaterami, 8 punktów orientacyjnych.
- Bohaterowie mają odcinać się od tła. Kolory drużyn (indygo i koral) i złoty blask waluty nie występują nigdzie indziej na mapie.

## 3. Mecz

| Czas | Co się dzieje |
|---|---|
| 0:00–5:00 | Walki 2 na 2. Od 2:00 obozy, o 3:30 pierwszy Ślimak |
| 5:00–12:00 | Umiejętności ostateczne, przejścia między liniami, boss o 9:00 |
| 12:00–18:00 | Mocniejsze fale, walka o bramy i Dzwony |
| 18:00–22:00 | Morze wraca: obozy znikają, dolne przejścia zalane |
| 22:00 | Koniec. Liczą się kolejno: pęknięcia Dzwonu, jego zdrowie, budowle, bursztyn |

Cel: zwykły mecz trwa 16–18 minut.

**Bursztyn, czyli waluta.** Po dobiciu stwora 40% wartości wpada od razu do sojuszników w pobliżu. Reszta spada jako miękka żywica. Podniesiesz ją od razu, dostaniesz mniej. Poczekasz 2,5 s, aż zastygnie, dostaniesz całość, ale wróg może ją ukraść. Zarobek dzieli się po równo między osoby na linii.

**Budowle:**

| Budowla | Zdrowie | Atak |
|---|---|---|
| Mała Latarnia / mały Dźwig | 2 800 | Latarnia obraca światłem i oznacza trafionych, po chwili uderza w oznaczonych. Dźwig zrzuca kotwicę w oznaczone koło, a kotwica zostaje na chwilę jako osłona |
| Wielka Latarnia / wielki Dźwig | 6 000 | mocniejsza wersja |
| Brama | 5 000 | brak |
| Wielki Dzwon | 10 000 w czterech częściach | odrzut po każdym pęknięciu |

Przy średnich obrażeniach broni (ok. 58 na sekundę) duet niszczy małą budowlę w ok. 24 s, a cztery osoby Dzwon w ok. 36 s razem z przerwami. Pełne obrażenia działają tylko z odległości do 24 bloków, dalej 30%, żeby snajper nie rozbierał budowli bez ryzyka.

**Fale:** co 30 s, na każdej linii po 2 Tarczaków i 2 Procarzy na drużynę. Co trzecia fala ma Tarana, a od 12:00 każda.

**Wydarzenia:**
- **Ślimak:** ogromny ślimak morski z bursztynem w ciele. Prowadzisz go do swojej sadzawki, szybciej we dwoje.
- **Pustelnik:** krab wielkości domu z wieżą katedry na grzbiecie. Po pokonaniu trzeba zadzwonić jednym z dwóch dzwonów, a wróg może w tej chwili ukraść wezwanie.
- **Murena z krypty:** opcjonalna, pierwsza do wycięcia.

**Rozwój:** wspólny poziom drużyny 1–12, 24 przedmioty w wersji 1.0, ceny 600 / 1 500 / 3 300, 6 miejsc na przedmioty.

## 4. Wspólne zasady walki

- Każdy bohater ma własną prędkość biegu, od 4,6 do 5,6 bloku na sekundę.
- Jeden wspólny unik: 5 bloków, co 6 s, u każdego wygląda inaczej. Kafel i Pomalu go nie mają.
- Brak osobnego ciosu wręcz.
- Każdy bohater ma widoczny słaby punkt, trafienie w niego zadaje 1,4 raza więcej.
- Unieruchomienie i ogłuszenie trwają najwyżej 1,5 s.
- Wróg jest na minimapie tylko wtedy, gdy ktoś z drużyny go widzi (do 45 bloków), i jeszcze 1,5 s później.
- Teren zmieniają tylko Pomalu i Krynia. Wszystko samo wraca do poprzedniego stanu.
- W drużynie postacie się nie powtarzają, ale obie drużyny mogą mieć tę samą.

## 5. Postacie

![Sylwetki](img/sylwetki.png)

Każda ma inną budowę ciała, inny ruch, inny rytm broni i jeden czasownik, którego nie ma nikt inny.

| Postać | Kim jest | Czasownik | Rola |
|---|---|---|---|
| Hopsa | jednonogie stworzenie, które myśli, że księżyc to skrzynia | odbija się | obrażenia z bliska |
| Krynia | ostatnia nosiwoda miasta, wiadro wody i wiadro żaru | odlewa teren | kontrola |
| Kafel | piec, któremu ciągle zimno | przekarmia | pierwsza linia, wsparcie |
| Pomalu | olbrzymi leniwiec morski | pożycza ziemię | pierwsza linia |
| Sir Kiel | cyrkiel z zatopionego galeonu | zakreśla | obrażenia z daleka |
| Zefka | latawiec z lękiem wysokości i kamień na sznurku | popuszcza linkę | obrażenia z powietrza |
| Bolko | gadatliwy czeladnik szklarza | wstrzymuje oddech | obrażenia, wsparcie |
| Głusza | utopiony dzwon, który nie znosi, gdy się na niego patrzy | znika z oczu | polowanie |

## 6. Jak dochodzimy do jakości modeli

Pierwsza wersja każdego modelu zrobionego przez AI jest przeciętna. Jakość bierze się z rund poprawek i Twojego oka.

1. Czarna sylwetka, potem bryła, potem twarz.
2. Tekstura cieniowana ręcznie rozstawionymi pikselami, bez losowego szumu.
3. Ok. 25 animacji na bohatera z ruchem wtórnym (futro, łańcuchy, tkaniny).
4. Podgląd po każdej rundzie, trzy najbrzydsze rzeczy do poprawy, od nowa.

- Bohater ma 120–270 kostek, zwykła gęstość 16 pikseli na blok.
- Pliki geometrii otworzysz w Blockbenchu. Źródłem jest skrypt w `niskowoda/art/models`.
- Automat sprawdza rozciągnięte tekstury, migoczące ściany, kostki w powietrzu i brakujące animacje.

## 7. Technika

| Temat | Decyzja | Powód |
|---|---|---|
| Wersja | Minecraft 26.4.1, Fabric | NeoForge dla 26.4.1 jest jeszcze w becie |
| Modele i animacje | własny silnik na plikach w formacie Blockbencha | sprężyny, mieszanie ruchów, nic do doinstalowania |
| Trafienia | rozstrzyga serwer z cofaniem czasu | uczciwe do ok. 150 ms pingu |
| Boty | trzy poziomy, grają każdym bohaterem | bez nich nie zagrasz sam ani w dwie osoby |
| Tymczasowe bloki | jeden wspólny system | korzystają z niego Krynia, Pomalu, boty, stwory i trafienia |
| Mapa | program w Pythonie, który zapisuje gotową arenę | łatwa do poprawiania i zawsze symetryczna |
| Sodium | tylko zwykłe modele bloków i zwykłe sposoby rysowania z gry | żadnych własnych shaderów |

Cel wydajności: 60 FPS w 1080p na średnim komputerze, w pełnej walce.

## 8. Największe ryzyka

1. **Balans.** Liczby stroiły boty, nie ludzie.
2. **Czucie broni i dźwięk.** Tego nie da się ocenić bez grania.
3. **Płynność na słabszych komputerach.** Zmierzona tylko na maszynie bez karty graficznej.
4. **Przegrana jednej linii przesądza mecz.** Sprawdzamy to na szarej mapie.
5. **Publikacja.** Od 13 sierpnia 2026 Modrinth nie przyjmuje projektów zrobionych głównie przez AI i wymaga oznaczania dużego udziału AI. Zasadę znam z ich ogłoszenia czytanego przez wyszukiwarkę, więc trzeba ją przeczytać w całości przed wydaniem.
6. **Zbytnie podobieństwo do Deadlocka.** Lista kontrolna przy każdej postaci, budowli i ekranie.
