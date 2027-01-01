#!/usr/bin/env python3
"""Erzeugt alle Fixture-Dateien in fixtures/ und die Effektliste EFFEKTE.md.

Aufruf:  python build.py      (nur Python 3.9+, keine weiteren Pakete)
"""
import json
from pathlib import Path
from xml.sax.saxutils import quoteattr as q

HIER = Path(__file__).resolve().parent
DATEN = json.loads((HIER / "daten" / "wled-0.15.4.json").read_text(encoding="utf-8"))

# Dateiname -> (Name im dot2, Kurzname, 2D-Effekte, Musik-Effekte, Weißkanäle)
VARIANTEN = {
    "WLED_Effekt_alle": ("WLED Effekt alle", "WLED all", True, True, False),
    "WLED_Effekt_ohne-2D": ("WLED Effekt ohne 2D", "WLED 1D", False, True, False),
    "WLED_Effekt_ohne-2D_ohne-Musik": ("WLED Effekt Basis", "WLED Bas", False, False, False),
    "WLED_Effekt_RGBW_alle": ("WLED RGBW alle", "WLEDWall", True, True, True),
    "WLED_Effekt_RGBW_ohne-2D": ("WLED RGBW ohne 2D", "WLEDW 1D", False, True, True),
    "WLED_Effekt_RGBW_ohne-2D_ohne-Musik": ("WLED RGBW Basis", "WLEDWBas", False, False, True),
}

MINMAX = [("min", 0, 0), ("max", 255, 255)]
SPEED = [("Min", 0, 0), ("Langsam", 64, 64), ("Standard", 128, 128), ("Schnell", 192, 192), ("Max", 255, 255)]
INTENSITY = [("Min", 0, 0), ("Wenig", 64, 64), ("Standard", 128, 128), ("Viel", 192, 192), ("Max", 255, 255)]
RICHTUNG = [("Normal", 0, 63), ("Umgekehrt", 64, 127), ("Gespiegelt", 128, 191), ("Umgekehrt+Gespiegelt", 192, 255)]


def effektname(e):
    art = " ".join(t for t, an in (("2D", e["2d"]), ("M", e["musik"])) if an)
    return e["name"] + (f" [{art}]" if art else "") + (f": {e['kurz']}" if e["kurz"] else "")


def kanal(attribut, feature, preset, adresse, sets, default=None, rad=None, name=None, gruppe=None):
    """Ein DMX-Kanal. rad = Nummer des Auswahlrads (ab 1), name/gruppe = Anzeigenamen."""
    o = [f'        <ChannelType index="%d" attribute="{attribut}" feature="{feature}" preset="{preset}" coarse="{adresse}"'
         + (f' default="{default:.6f}"' if default is not None else "") + (' snap="true"' if rad else "") + ">"]
    anzeige = (f' subattribute_user_name="{name}" attribute_user_name="{name}"'
               f' feature_user_name="{gruppe or name}" preset_user_name="{preset.capitalize()}"') if name else ""
    o.append(f'          <ChannelFunction index="0" from="0" to="100" min_dmx_24="0" max_dmx_24="16777215" physfrom="0" physto="1"'
             f' subattribute="{attribut}" attribute="{attribut}" feature="{feature}" preset="{preset}"{anzeige}'
             + (f' wheel="{rad}"' if rad else "") + ">")
    for i, (n, von, bis) in enumerate(sets):
        slot = f' slot_index="{i}" slot_from="0" slot_to="0"' if rad else ""
        o.append(f'            <ChannelSet index="{i}" name={q(n)} from_dmx="{von}" to_dmx="{bis}"{slot}/>')
    return o + ["          </ChannelFunction>", "        </ChannelType>"]


def farbe(start, default, weiss=None):
    k = [kanal(f"COLORRGB{i + 1}", "COLORRGB", "COLOR", start + i, MINMAX, default) for i in range(3)]
    if weiss:
        k.append(kanal("COLORRGB5", "COLORRGB", "COLOR", weiss, MINMAX, 0))
    return k


def modul(index, name, kanaele):
    o = [f'      <Module index="{index}" name="{name}" class="LED" beamtype="Effect" beam_angle="19" beam_intensity="10000">',
         "        <Body>", '          <Size x="0.5" y="0.5" z="0.5"/>', "        </Body>"]
    for i, k in enumerate(kanaele):
        o += [k[0].replace("%d", str(i), 1)] + k[1:]
    return o + ["      </Module>"]


def auswahlrad(index, attribut, slots):
    o = [f'      <Wheel index="{index}" subattribute="{attribut}" attribute="{attribut}" feature="{attribut}" preset="GOBO">']
    for i, (n, rgb) in enumerate(slots):
        f = ' r="%d" g="%d" b="%d"' % tuple(rgb) if rgb else ""
        o.append(f'        <Slot index="{i}" media_name={q(n)}{f}/>')
    return o + ["      </Wheel>"]


def fixture(name, kurz, mit_2d, mit_musik, rgbw):
    effekte = [(effektname(e), e["id"], e["id"]) for e in DATEN["effekte"]
               if (mit_2d or not e["2d"]) and (mit_musik or not e["musik"])]
    paletten = [(p["name"], p["id"], p["id"]) for p in DATEN["paletten"]]
    haupt = [
        kanal("DIM", "DIMMER", "DIMMER", 1, [("closed", 0, 0), ("open", 255, 255)]),
        kanal("GOBO1", "GOBO1", "GOBO", 2, effekte, 0, rad=1, name="Effekt"),
        kanal("FXSPEED", "WLED", "BEAM", 3, SPEED, 128, name="Speed", gruppe="WLED"),
        kanal("FXINTENS", "WLED", "BEAM", 4, INTENSITY, 128, name="Intensity", gruppe="WLED"),
        kanal("GOBO2", "GOBO2", "GOBO", 5, paletten, 0, rad=2, name="Palette"),
        kanal("GOBO3", "GOBO3", "GOBO", 6, RICHTUNG, 0, rad=3, name="Richtung"),
    ] + farbe(7, 255, 16 if rgbw else None)
    module = modul(0, "Main", haupt)
    if rgbw:  # Weiß 2 und 3 liegen auf 17 und 18, relativ zum Start der Instanz (10 bzw. 13)
        module += modul(1, "Color 2", farbe(1, 0, 8)) + modul(2, "Color 3", farbe(1, 0, 6))
    else:
        module += modul(1, "Color", farbe(1, 0))
    raeder = (auswahlrad(0, "GOBO1", [(n, None) for n, _, _ in effekte])
              + auswahlrad(1, "GOBO2", [(p["name"], p["farbe"]) for p in DATEN["paletten"]])
              + auswahlrad(2, "GOBO3", [(n, None) for n, _, _ in RICHTUNG]))
    return "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<MA xmlns:xml="http://www.w3.org/XML/1998/namespace" major_vers="3" minor_vers="2" stream_vers="2">',
        '  <Info datetime="2027-1-1T14:39:45" showfile="ma fixture builder"/>',
        f'  <FixtureType index="0" name="{name}">',
        "    <InfoItems>", "      <Info>Created using MA FixtureBuilder version v1.9.0</Info>", "    </InfoItems>",
        f"    <short_name>{kurz}</short_name>", "    <manufacturer>WLED</manufacturer>",
        "    <short_manufacturer>WLED</short_manufacturer>",
        '    <Modules index="0">', *module, "    </Modules>",
        '    <Instances index="1">',
        '      <Instance index="0" patch="1" module_index="0"/>',
        '      <Instance index="1" patch="10" module_index="1"/>',
        f'      <Instance index="2" patch="13" module_index="{2 if rgbw else 1}"/>',
        "    </Instances>",
        '    <Wheels index="2">', *raeder, "    </Wheels>",
        '    <FixtureMacroCollect index="5"/>', "  </FixtureType>", "</MA>", ""])


def effektliste():
    o = ["# Effektliste", "", f"Erzeugt mit `build.py` für WLED {DATEN['wled_version']}. "
         "„–“ heißt: Der Regler bewirkt bei diesem Effekt nichts.", "",
         "| DMX | Effekt | Art | Speed | Intensity |", "|---:|---|---|---|---|"]
    for e in DATEN["effekte"]:
        art = ", ".join(t for t, an in (("2D", e["2d"]), ("Musik", e["musik"])) if an)
        o.append(f"| {e['id']} | {e['name']} | {art} | {e['speed'] or '–'} | {e['intensity'] or '–'} |")
    return "\n".join(o) + "\n"


if __name__ == "__main__":
    (HIER / "fixtures").mkdir(exist_ok=True)
    for datei, werte in VARIANTEN.items():
        (HIER / "fixtures" / f"{datei}.xml").write_text(fixture(*werte), encoding="utf-8")
        print(datei + ".xml")
    (HIER / "EFFEKTE.md").write_text(effektliste(), encoding="utf-8")
