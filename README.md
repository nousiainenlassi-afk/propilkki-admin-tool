# Pro Pilkki 2 · Admin tool

Graafinen etähallintatyökalu Pro Pilkki 2 -hostille. Valitse vesistö, vuodenaika,
vuorokaudenaika, kesto, pelimuoto, aloituspaikka, vieheet ja väliaikatulokset, ja
lähetä ne hostille suoraan IP-osoitteen ja portin kautta. Ulkoasu ja vesistödata
perustuvat [Pro Pilkki 2 Tulospalvelun autoscript-työkaluun](https://propilkkitulospalvelu.fi/autoscript/).

Epävirallinen työkalu. Ei liity Procyon Productsiin.

## Lataa

Lataa uusin `ProPilkki2-AdminTool.exe` [Releases-sivulta](../../releases/latest) ja käynnistä se.
Asennusta tai Pythonia ei tarvita.

Windows voi näyttää SmartScreen-varoituksen, koska exeä ei ole allekirjoitettu:
valitse *Lisätietoja → Suorita kuitenkin*.

## Käyttö

Otsikon vieressä olevasta **? Ohje** -painikkeesta aukeaa sama ohje ohjelman sisällä. Kielen (Suomi / English) voi vaihtaa vieressä olevalla painikkeella.

1. Kirjoita hostin **IP-osoite** ja **portti** (sama portti, jolla hostin info-sivu aukeaa selaimessa).
2. Kirjoita **admin-salasana**. Sitä ei tallenneta levylle.
3. Valitse vesistö ja asetukset ja paina **Lähetä hostille**.

Muut painikkeet: **Käynnistä** (`/start`), **Pysäytä** (`/stop`), **Autohost ON/OFF**
(`/autohost on|off`) sekä **Lähetä vieheet ja väliajat** (`/lures`, `/results`).
Komennot näkyvät ruudussa ennen lähetystä, ja **Kopioi** vie ne leikepöydälle.

## Pelaajat, chat ja hallinta

- **Pelaajat-välilehti:** yksityisviesti, mykistys, peliin/pois pelistä, potkaisu ja botit.
- **Hallinta-välilehti:** julkinen chat, nimet jäällä, tervehdykset, taukoajastin,
  pelaajamäärä, odotusaika, pelin salasana ja autoban.
- **Lokin alla oleva kenttä:** viesti chattiin; kauttaviivalla alkava teksti on komento.
  Kaikki komennot: [pp2.propilkki.net/komennot](https://pp2.propilkki.net/komennot/).

## Seuranta

Oikealla näkyy hostin tila (julkinen `/info.json`): onko kisa käynnissä ja kuinka paljon aikaa on jäljellä, vai onko host lobbyssa odottamassa seuraavan kisan alkua, sekä vesistö, pelimuoto ja pelaajat. Hostin loki näyttää lähetetyt komennot ja kun admin-salasana on annettu, hostin chatin tapahtumat (esim. vastaus komentoon). Chatin seurannan voi kytkeä pois.

Työkalu käyttää hostin omaa web-admin-sivua (`/Admin.html`, HTTP Basic -tunnistus).
Host voi estää selainkäytön asetuksistaan, jolloin yhteys ei toimi.

Vesistökuvat haetaan pelin omalta sivulta ensimmäisellä käynnistyksellä ja tallennetaan
kansioon `%LOCALAPPDATA%\ProPilkkiAdminTool`. Siellä on myös `asetukset.json`
(vieheiden ja väliaikatulosten valinta).

## Komennot

| Komento | Merkitys |
|---|---|
| `/lake <koodi>,<vuodenaika 1-3>,<aika 1-4>,<kesto 1-6>` | seuraavan kisan vesistö |
| `/game <pelimuoto>,<aloituspaikka>` | pelimuoto ja aloituspaikka |
| `/lures all\|off\|on\|custom <48 bittiä>` | vieheet |
| `/results off\|2\|5\|8\|10\|15` | väliaikatulokset |
| `/start`, `/stop`, `/autohost on\|off` | kisan ja autohostin ohjaus |

## Kehittäjälle

```
python admin_tool.py                    # ajaa suoraan (Python 3.10+, ei lisäpaketteja)
python lataa_kuvat.py                   # lataa kuvat kehityskäyttöön
python -m PyInstaller --noconfirm --onefile --noconsole --name ProPilkki2-AdminTool ^
  --icon ikoni.ico --add-data "kuvat/vieheet;kuvat/vieheet" --add-data "kuvat/tausta.jpg;kuvat" ^
  --add-data "fontit;fontit" --add-data "ikoni.ico;." admin_tool.py
```

## English

Graphical remote control for a Pro Pilkki 2 host. Select the lake, season, day time, game
duration, game type, start place, lures and intermediate results and send them straight to the
host by IP address and port. The UI can be switched between **Suomi** and **English** with the
button next to the title; the English terms are taken from the game itself.

**Download:** get the latest `ProPilkki2-AdminTool.exe` from the
[Releases page](../../releases/latest). No installation needed. Windows SmartScreen may warn about
the unsigned exe: choose *More info -> Run anyway*.

**Use:** enter the host IP and port (the port the host info page opens on in a browser) and the
admin password (never saved to disk), pick the settings and press *Send to host*. The
*Start* / *Stop* and *Autohost ON/OFF* buttons send `/start`, `/stop` and `/autohost on|off`. The
monitoring panel on the right shows whether a competition is running (time left) or the host is
in a game break, plus the players and the host chat. The **? Help** button opens the full
instructions inside the program.

Unofficial tool, not affiliated with Procyon Products.

## Ulkoasu ja fontti / Look and font

Ulkoasu seuraa Pro Pilkki 2 Tulospalvelun työkaluja (yläpalkki, värit, kortit). Mukana tuleva
Hanken Grotesk -fontti on lisensoitu SIL Open Font License 1.1 -lisenssillä (`fontit/OFL.txt`).
The look follows the Pro Pilkki 2 Tulospalvelu tools. The bundled Hanken Grotesk font is licensed
under the SIL Open Font License 1.1 (`fontit/OFL.txt`).
