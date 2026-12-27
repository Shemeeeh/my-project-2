# Niskowoda: plan moda MOBA 4v4 do Minecrafta

Nazwa robocza. Stan na 27 grudnia 2026. To plan, kodu jeszcze nie ma.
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
| **Hopsa** | jednonogie stworzenie, które myśli, że księżyc to skrzynia | odbija się | obrażenia z bliska |
| **Krynia** | ostatnia nosiwoda miasta, wiadro wody i wiadro żaru | odlewa teren | kontrola |
| **Kafel** | piec, któremu ciągle zimno | przekarmia | pierwsza linia, wsparcie |
| **Pomalu** | olbrzymi leniwiec morski | pożycza ziemię | pierwsza linia |
| Sir Kiel | cyrkiel z zatopionego galeonu | zakreśla | obrażenia z daleka |
| Zefka | latawiec z lękiem wysokości i kamień na sznurku | popuszcza linkę | obrażenia z powietrza |
| Ogonek | pięć paczek w kolejce | ustawia w kolejce | zakłócanie, wsparcie |
| Fasada | ścianka do zdjęć z molo | spłaszcza | zasadzka |

**Pierwsza czwórka jest pogrubiona.** Jest różnorodna, pokrywa wszystkie role i ma najmniejsze ryzyko techniczne. Cztery postacie wystarczą na pełne 4v4.

**Słabość tej ósemki:** pięć z ośmiu to ożywione przedmioty, a tylko Krynia jest człowiekiem. Dlatego miejsca 5–8 są propozycją. Polecam zostawić najwyżej dwa przedmioty i dodać jeszcze jednego człowieka oraz jednego naprawdę strasznego stwora.

## 6. Jak dochodzimy do jakości modeli

Pierwsza wersja każdego modelu zrobionego przez AI będzie przeciętna. Jakość bierze się z rund poprawek i Twojego oka.

1. Opis postaci → **Twoja zgoda**
2. Szara bryła i czarna sylwetka → **Twoja zgoda**
3. Tekstura malowana ręcznym cieniowaniem, bez losowego szumu → **Twoja zgoda**
4. Ok. 20 animacji z ruchem wtórnym (futro, łańcuchy, tkaniny) → **Twoja zgoda**

- Cel na bohatera: 90–150 kostek, 70–120 ruchomych kości, zwykła gęstość 16 pikseli na blok.
- Źródłem jest plik Blockbencha, więc każdy model możesz sam otworzyć i poprawić.
- Automat sprawdza rozciągnięte tekstury, migoczące ściany, kostki w powietrzu i brakujące animacje.
- **Bramka:** jeśli pierwsze dwie postacie po trzech rundach uwag nie mają u Ciebie 8/10, nie robimy kolejnych tą samą metodą. Wtedy szukamy grafika albo zmniejszamy skład.

## 7. Technika

| Temat | Decyzja | Powód |
|---|---|---|
| Wersja | Minecraft 26.4.1, zamrożona do 1.0 | potrzebne biblioteki już na niej działają |
| Loader | Fabric | NeoForge dla 26.4.1 jest jeszcze w becie, a Fabric ma testy robiące zrzuty z gry |
| Modele | GeckoLib 5.6 i Blockbench | standard dla animowanych modeli |
| Trafienia | rozstrzyga serwer z cofaniem czasu | uczciwe do ok. 150 ms pingu |
| Boty | od pierwszej grywalnej wersji | bez nich nie zagrasz sam ani w dwie osoby |
| Tymczasowe bloki | jeden wspólny system | korzystają z niego Krynia, Pomalu, boty, stwory i trafienia |
| Ciało postaci | osobno: rozmiar ruchu, kształt trafień, wygląd | duże i dziwne postacie muszą mieścić się w przejściach |
| Shadery | opcjonalne | gra ma wyglądać na skończoną bez nich |

Cel wydajności: 60 FPS w 1080p na średnim komputerze, w pełnej walce, bez shaderów.

## 8. Etapy

Każdy etap kończy się czymś, co uruchamiasz lub oglądasz.

| Etap | Co zobaczysz | Kiedy gotowe |
|---|---|---|
| **0. Strzelnica** | testowa postać o nieludzkiej budowie, kamera zza ramienia, ruchome cele | podmiana modelu gracza jest stabilna, strzały uczciwe, 60 FPS w scenie obciążeniowej |
| **1. Szara linia** | mecz 2v2 z botami w Kanale: Hopsa i Krynia jako szare bryły | ruch i strzelanie oceniasz na min. 7/10 |
| **2. Finalna próbka** | Hopsa i Krynia w pełnej jakości, stwór, budowla i narożnik rynku 32 × 32 | Twoje min. 8/10, czyli bramka z punktu 6 |
| **3. Cała mapa na szaro** | pełne 4v4 z botami na dwóch liniach | mecze trwają 15–19 min, strony wygrywają po równo, układ zamrożony |
| **4. Wersja z czterema postaciami** | Kafel i Pomalu gotowi, pierwsze pełne 4v4 bez szarych bohaterów | gra naprawdę bawi |
| **5. Finalna mapa** | strefa po strefie: linie, środek, bazy | każda strefa min. 8/10 |
| **6. Postacie 5–8** | po dwie na raz | ta sama bramka |
| **7. Pełna gra** | sklep, trening, muzyka, trzy poziomy botów | obca osoba instaluje i gra bez pomocy |
| **8. Beta i wydanie** | wersja 1.0 | 10 pełnych meczów z ludźmi bez awarii |

Bezpieczne miejsca, żeby się zatrzymać: po etapie 2 (ładna próbka 2v2) i po etapie 5 (cała gra z czterema postaciami).

## 9. Największe ryzyka

1. **Za duży zakres.** Osiem postaci to ok. 56 zasad umiejętności i broni oraz 16–32 tysiące klatek animacji. Dlatego najpierw cztery.
2. **Modele poprawne, ale bez charakteru.** Po to jest bramka po dwóch postaciach.
3. **Podmiana modelu gracza.** Fabric nie ma do tego gotowego mechanizmu. Plan awaryjny: osobna postać podążająca za niewidzialnym graczem.
4. **Przegrana jednej linii przesądza mecz.** Sprawdzamy to na szarej mapie.
5. **Publikacja.** Od 13 sierpnia 2026 Modrinth nie przyjmuje projektów zrobionych głównie przez AI i wymaga oznaczania dużego udziału AI. Zasadę znam z ich ogłoszenia czytanego przez wyszukiwarkę, więc trzeba ją przeczytać w całości przed wydaniem.
6. **Zbytnie podobieństwo do Deadlocka.** Lista kontrolna przy każdej postaci, budowli i ekranie.

## 10. Co sprawdzono, a czego nie

**Sprawdzone 27 grudnia 2026 na projekcie testowym poza repozytorium:**
- Pusty mod na Minecraft 26.4.1 z Fabric API 0.170.1 i GeckoLib 5.6 kompiluje się w tym środowisku na Javie 25.
- Gra uruchamia się bez monitora na OpenGL, tworzy świat i sama robi zrzuty ekranu. Cały test trwa ok. 40 s. Potrzebne ustawienie: `SDL_VIDEO_FORCE_EGL=1` i `SDL_VIDEO_X11_FORCE_EGL=1` (sprawdzone tylko razem).

**Niesprawdzone:**
- Vulkan. Gra odrzuca tu procesor jako urządzenie graficzne, więc Vulkana trzeba testować na Twoim komputerze.
- Podmiana modelu gracza. Wynika z czytania kodu, nie z testu. To pierwsze zadanie etapu 0.
- Płynność, czucie broni i dźwięk. Ocenisz je tylko u siebie.
- Nazwy postaci sprawdzono zwykłym wyszukiwaniem, nie w rejestrach znaków towarowych.

## 11. Źródła

- [Minecraft 26.4.1](https://mcreference.com/latest)
- [GeckoLib](https://www.curseforge.com/minecraft/mc-mods/geckolib)
- [Fabric API, testy klienta](https://github.com/FabricMC/fabric-api/tree/26.4.1/fabric-client-gametest-api-v1)
- [NeoForge](https://github.com/neoforged/NeoForge)
- [Lanecraft](https://www.curseforge.com/minecraft/mc-mods/lanecraft)
- [Zasady AI na Modrinth](https://modrinth.com/news/article/ai-policy-and-disclosures/)
