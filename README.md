# wled-dot2-fixture

Fixture-Dateien, um [WLED](https://kno.wled.ge/) mit einem MA Lighting **dot2** über sACN (E1.31) oder Art-Net zu steuern. Effekte und Paletten wählst du auf dem Pult mit Namen aus, statt DMX-Werte nachzuschlagen.

## Welche Datei brauche ich?

| Datei in `fixtures/` | Name im dot2 | Kanäle | Effekte |
|---|---|---:|---:|
| `WLED_Effekt_ohne-2D.xml` | WLED Effekt ohne 2D | 15 | 143 |
| `WLED_Effekt_alle.xml` | WLED Effekt alle | 15 | 180 |
| `WLED_Effekt_ohne-2D_ohne-Musik.xml` | WLED Effekt Basis | 15 | 119 |
| `WLED_Effekt_RGBW_ohne-2D.xml` | WLED RGBW ohne 2D | 18 | 143 |
| `WLED_Effekt_RGBW_alle.xml` | WLED RGBW alle | 18 | 180 |
| `WLED_Effekt_RGBW_ohne-2D_ohne-Musik.xml` | WLED RGBW Basis | 18 | 119 |

- **LED-Streifen:** `WLED_Effekt_ohne-2D.xml`
- **LED-Matrix:** `WLED_Effekt_alle.xml`
- **Controller ohne Mikrofon:** die Variante `ohne-Musik`
- **Streifen mit eigenem Weißkanal:** die passende `RGBW`-Datei

## WLED einstellen

Unter **Config → Sync Interfaces**:

1. Protokoll wählen: E1.31 (sACN) oder Art-Net. Nach dem Wechsel WLED einmal neu starten.
2. Universum und DMX-Startadresse so eintragen wie im Patch des dot2.
3. Als DMX-Modus **Effect** wählen, für die RGBW-Dateien **Effect + White**.

**Mehrere Segmente getrennt steuern:** **Effect Segment** bzw. **Effect Segment + White** wählen und das Fixture einmal pro Segment patchen. Bei DMX-Segment-Abstand 0 liegen die Adressen 15 bzw. 18 Kanäle auseinander.

## Ins dot2 importieren

**dot2 onPC:** Die XML-Datei in den Ordner `library` der installierten Version kopieren, normalerweise

```
C:\ProgramData\MA Lighting Technologies\dot2\dot2_V_1.9\library
```

**Pult:** Die Datei auf einem USB-Stick in den Ordner `dot2\library` legen.

Danach im dot2:

1. **Setup → Patch & Fixture Schedule → Add New Fixtures → Select other...**
2. Laufwerk wählen (**Internal** oder USB-Stick), dann Hersteller **WLED** und die gewünschte Variante.

**Variante später wechseln:** Den Typ des vorhandenen Fixtures tauschen, statt neu zu patchen. Attribute und DMX-Werte sind in allen Varianten gleich. Vorher die Show sichern.

## Bedienung

| Ansicht im dot2 | Funktion |
|---|---|
| Dimmer | Helligkeit |
| Gobo → Gobowheel 1 | Effekt |
| Gobo → Gobowheel 2 | Palette, mit der auffälligsten Farbe als Vorschau |
| Gobo → Gobo 3 | Richtung: Normal, Umgekehrt, Gespiegelt, Umgekehrt+Gespiegelt |
| Beam → WLED | Speed und Intensity |
| Color | Farbe 1 auf der ersten Instanz (x.1), Farbe 2 auf x.2, Farbe 3 auf x.3 |

### So liest du die Effektnamen

Intensity bewirkt bei jedem Effekt etwas anderes. Deshalb steht die Bedeutung hinter dem Doppelpunkt:

| Beispiel | Bedeutung |
|---|---|
| `Meteor: Schweif` | Intensity regelt die Schweiflänge |
| `Breathe: -` | Intensity bewirkt nichts |
| `Wipe` | Intensity regelt allgemein die Intensität |
| `Gravcenter [M]: Empfindl.` | `[M]`: reagiert auf Musik |
| `Blobs [2D]: Anzahl` | `[2D]`: braucht eine Matrix |
| `GEQ [2D M]: Abklingen` | beides |

Auch Speed hat bei einigen Effekten eine andere Bedeutung, zum Beispiel Abkühlung bei Fire 2012. Die ausführliche Liste steht in [EFFEKTE.md](EFFEKTE.md).

## DMX-Kanäle

| Kanal | Funktion | Attribut im dot2 | Standard |
|---:|---|---|---:|
| 1 | Dimmer | DIM | 0 |
| 2 | Effekt | GOBO1 | 0 |
| 3 | Speed | FXSPEED | 128 |
| 4 | Intensity | FXINTENS | 128 |
| 5 | Palette | GOBO2 | 0 |
| 6 | Richtung | GOBO3 | 0 |
| 7–9 | Farbe 1 (R, G, B) | COLORRGB1–3 | 255 |
| 10–12 | Farbe 2 (R, G, B) | COLORRGB1–3 | 0 |
| 13–15 | Farbe 3 (R, G, B) | COLORRGB1–3 | 0 |
| 16–18 | Weiß 1, 2, 3 (nur RGBW) | COLORRGB5 | 0 |

## Stand der Tests

- **Aufbau im dot2 onPC ausprobiert:** Import, Auswahl von Effekten und Paletten sowie Speed und Intensity, mit Vorversionen von `WLED_Effekt_alle.xml`.
- **Noch nicht im dot2 getestet:** die Dateien in genau dieser Form, besonders die RGBW-Varianten.

## Bekannte Grenzen

- **WLED-Version:** Effekte und Paletten stammen aus WLED 0.15.4. Bei anderen Versionen können Einträge fehlen oder anders heißen. Was dein Controller kann, zeigen `http://<WLED-IP>/json/eff` und `/json/pal`, gezählt wird ab 0.
- **Kanalbelegung:** Die Dateien passen zur Belegung ab WLED 0.14, ältere Versionen nutzen eine andere.
- **Überschriften:** „Gobowheel 1“ und „Gobowheel 2“ ließen sich über die Fixture-Datei nicht umbenennen.
- **Beschriftung der Regler:** Speed und Intensity können ihren Namen nicht passend zum Effekt wechseln. Über die Mode-Abhängigkeit im Fixture hat das im dot2 nicht funktioniert.
- **Lange Namen:** Auf den Kacheln werden sie teilweise abgeschnitten.
- **2D-Optionen:** Die 2D-Einstellungen von Kanal 6 (Transpose, Mirror Y usw.) sind nicht enthalten.

## Dateien anpassen

Alle Fixtures und die Effektliste entstehen aus einem Skript. Es braucht nur Python ab 3.9:

```
python build.py
```

- `daten/wled-0.15.4.json`: Effekte, Paletten, Farben und Beschriftungen. Der Text hinter dem Doppelpunkt steht im Feld `kurz`.
- `build.py`: Kanalaufbau und Varianten, siehe `VARIANTEN` oben im Skript.

Änderungen direkt in `fixtures/` oder `EFFEKTE.md` gehen beim nächsten Lauf verloren.

## Hinweis

Privates Projekt ohne Verbindung zu MA Lighting oder WLED. Die Namen der Effekte und Paletten stammen aus dem WLED-Projekt.
