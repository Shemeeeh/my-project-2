# Niskowoda

Strzelanka MOBA zza pleców bohatera do Minecrafta: 4 na 4, dwie linie, po dwie osoby na linii.
Zatopione miasto dzwonów, z którego na jeden mecz cofnęło się morze. Puste miejsca zajmują boty, więc da się grać samemu.

*(English below)*

## Instalacja

1. Minecraft Java **26.4.1** i [Fabric Loader](https://fabricmc.net/use/installer/) 0.20.1 lub nowszy.
2. Plik `niskowoda-….jar` wrzuć do folderu `mods`. Niczego więcej nie trzeba, Fabric API jest w środku.
3. W menu głównym kliknij kafelek **Niskowoda**, wybierz bohatera i naciśnij **Gotowe**.

Świat areny tworzy się od nowa przy każdym wejściu, więc nic w nim nie zapisuj. Twoich innych światów mod nie rusza.

## Gra ze znajomymi

Każdy potrzebuje tego samego pliku moda.

- **Jedna sieć domowa:** w wyborze bohatera kliknij **Zaproś**. Pokaże się adres, który znajomi wpisują w „Tryb wieloosobowy → Bezpośrednie połączenie”.
- **Przez internet:** potrzebna jest wspólna sieć (na przykład VPN dla graczy) albo serwer.
- **Serwer:** serwer Fabric 26.4.1, plik moda w `mods`, a w `server.properties` przed pierwszym startem:

  ```
  level-type=niskowoda:arena
  gamemode=adventure
  spawn-protection=0
  ```

Mieści się 8 graczy. Kto dołączy w trakcie meczu, przejmuje jednego z botów. Dziewiąta osoba ogląda.

## Sterowanie

| | |
|---|---|
| lewy / prawy przycisk myszy | atak / drugi atak |
| Q, E, F | umiejętności |
| R | umiejętność ostateczna, od poziomu 5 |
| lewy Shift | zryw |
| B | stragan (w bazie i przy budkach na rynku) |
| Tab / M | tabela wyników / duża mapa |
| G / H / V | wskaż miejsce / gest / kamera znad drugiego ramienia |
| N | zasady gry na jednej stronie |

Wszystko można zmienić w ustawieniach klawiszy, w sekcji Niskowoda.

## Dla ciekawych

- Opisy bohaterów: [docs/POSTACIE.md](../docs/POSTACIE.md), zasady meczu: [docs/PLAN.md](../docs/PLAN.md), kod: [docs/DEV.md](../docs/DEV.md).
- Budowanie: `./gradlew build` (Java 25), wynik w `build/libs`.
- Modele, tekstury, mapa i dźwięki powstają ze skryptów w `art/` i `tools/`. Kod i zasoby zrobiła w większości sztuczna inteligencja (Claude) według zleceń właściciela projektu.
- Komendy dla właściciela serwera: `/nk …`, lista w [tools/README.md](tools/README.md).

---

## English

Third-person 4v4 MOBA shooter for Minecraft: two lanes, two players each, eight original heroes, bots fill empty seats.

**Install:** Minecraft Java 26.4.1, Fabric Loader 0.20.1+, drop the jar into `mods` (Fabric API is included). Click the **Niskowoda** tile on the title screen.
**Friends:** everybody needs the same jar. Same home network: press **Invite** in hero select. Over the internet: a shared network or a Fabric server with `level-type=niskowoda:arena`, `gamemode=adventure` and `spawn-protection=0` in `server.properties`.
**Made with AI:** most of the code and assets were made by an AI (Claude) at the project owner's request.
