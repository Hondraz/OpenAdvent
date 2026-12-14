<p align="center">
  <img src="icon.svg" alt="OpenAdvent logo" width="120" height="120">
</p>

<h1 align="center">🎄 OpenAdvent</h1>

<p align="center">
  <em>A small self-hosted advent calendar — one surprise door per day, for someone you like.</em>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT License"></a>
  <a href="https://github.com/Hondraz/OpenAdvent/pkgs/container/openadvent"><img src="https://img.shields.io/badge/docker-ghcr.io%2Fhondraz%2Fopenadvent-blue.svg" alt="Docker image on GHCR"></a>
  <img src="https://img.shields.io/badge/python-3.12-blue.svg" alt="Python 3.12">
</p>

<p align="center">
  <a href="#english">🇬🇧 English</a> · <a href="#česky">🇨🇿 Česky</a> · <a href="https://hondrazlab.fun">🌐 Website / Web</a> · <a href="https://discord.gg/Asq8dr9Zqz">💬 Discord</a>
</p>

---

## English

### What is it?

OpenAdvent is a tiny, self-hosted advent calendar you run for one special
person. You fill each day with a little surprise; the recipient opens the
page and finds one new door unlocked every day — locked doors stay locked
until their date and unlock time arrive.

No account is needed for the recipient: they just open the link. Only the
admin area (`/admin`) is password-protected.

### Features

- 🎁 **Daily doors** that unlock automatically on their date, at the unlock
  time and in the timezone you choose
- ⭐ **Bonus doors** in their own section, separate from the regular days
- 🧩 **Content blocks** — mix several in one door:
  - ✉️ **Letter** — a message for the day
  - 🔍 **Clue** — a hint to a physical hiding place ("look behind the books…")
  - 🎟️ **Voucher** — a redeemable treat ("one evening without phones")
  - ❓ **Riddle** — a question with an answer field, checked by the server
    (the correct answer is never sent to the recipient's browser)
  - 🖼️ **Photo / video** — link an image (shown inline) or a video
    (shown as an open button)
- 🌍 **English / Czech interface** with a language switcher; defaults to the
  browser language (Czech/Slovak → Czech, otherwise English)
- 🔒 **Locked content stays on the server** — locked doors expose no title
  or content, riddle answers are never exposed
- 🐳 **One small Docker container**, Python + Argon2 password hashing,
  no external CDNs, no tracking
- 📱 Responsive, dark festive design

### Quick start (Docker Compose)

```yaml
services:
  openadvent:
    image: ghcr.io/hondraz/openadvent:latest
    container_name: openadvent
    restart: unless-stopped
    ports:
      - "8090:8090"
    environment:
      COOKIE_SECURE: "0"   # set to "1" when serving over HTTPS
    volumes:
      - ./data:/data
```

```bash
docker compose up -d
```

Then open <http://localhost:8090> — and continue with
[first-time setup](#first-time-setup) below.

To build from source instead of pulling the image, clone this repository
and use the included `compose.yaml` (it has a `build: .` section):

```bash
git clone https://github.com/Hondraz/OpenAdvent.git
cd OpenAdvent
docker compose up -d --build
```

### First-time setup

1. On first start the container generates a **one-time setup token**. Find it
   in the container log (`docker compose logs`) or in the `setup-token.txt` file
   inside your data directory (`./data/setup-token.txt`).
2. Open `http://localhost:8090/admin`.
3. Enter the setup token and choose an **admin password** (at least
   12 characters). The token is invalidated after setup.
4. Set the calendar title, recipient, date range, unlock time and timezone.
5. Add doors: pick a date, give it a title, add content blocks, and mark it
   as a bonus door if it should appear in the bonus section.
6. Share the main page link with your recipient. 🎄

> Tip: to test how a door looks before its day comes, temporarily move its
> date to today (or earlier), open the calendar, then move it back.

### Unraid

A ready-made template is included in
[`unraid/openadvent.xml`](unraid/openadvent.xml).

- **Community Applications:** search for **OpenAdvent** and install.
- **Manual template:** in the Unraid web UI go to *Docker → Add Container*
  and paste this Template URL, then apply:

  ```
  https://raw.githubusercontent.com/Hondraz/OpenAdvent/main/unraid/openadvent.xml
  ```

Defaults: WebUI port `8090`, appdata at `/mnt/user/appdata/openadvent`
(mapped to `/data` in the container). After starting the container, read the
setup token from the container log (or `setup-token.txt` in the appdata folder)
and finish setup at `http://<your-server>:8090/admin`.

### Configuration

Configuration is via environment variables (see also
[`.env.example`](.env.example)):

| Variable        | Default | Description |
|-----------------|---------|-------------|
| `PORT`          | `8090`  | Port the app listens on inside the container. |
| `DATA_DIR`      | `/data` | Directory for the database and the one-time setup token. Mount a volume here so data survives updates. |
| `COOKIE_SECURE` | `0`     | Set to `1` when OpenAdvent is served over HTTPS (e.g. behind a reverse proxy) so the admin session cookie is only sent over secure connections. Leave `0` for plain-HTTP local/LAN access, otherwise the login won't stick. |
| `TRUST_PROXY`   | `0`     | Set to `1` only behind a trusted reverse proxy, so the login rate limit uses `X-Forwarded-For`. |

### Security notes

- The recipient view is public by design — anyone with the link can open
  unlocked doors. Share the link only with the intended recipient, and put
  the app behind your reverse proxy's access control / VPN if you want more.
- Locked door content and riddle answers are never sent to the browser;
  unlocking is decided by the server clock, date, unlock time and timezone.
- The admin area is protected by your password; the one-time setup token
  prevents a stranger from claiming a fresh instance before you do — finish
  setup promptly after first start, especially on a public server.
- Serve over HTTPS (reverse proxy) and set `COOKIE_SECURE=1` if the calendar
  is reachable from the internet.
- Back up your data directory (`/data`); it contains the whole calendar.

### License

[MIT](LICENSE) © 2026 Hondraz

---

## Česky

### Co to je?

OpenAdvent je malý self-hosted adventní kalendář, který provozuješ pro
jednoho konkrétního člověka. Každý den naplníš malým překvapením; obdarovaný
otevře stránku a každý den najde jedno nově odemčené políčko — zamčená
políčka zůstanou zamčená, dokud nenastane jejich datum a čas odemčení.

Obdarovaný nepotřebuje žádný účet, stačí mu odkaz. Heslem je chráněná jen
administrace (`/admin`).

### Funkce

- 🎁 **Denní políčka**, která se sama odemykají podle data, času odemykání
  a zvoleného časového pásma
- ⭐ **Bonusová políčka** ve vlastní sekci, oddělená od běžných dnů
- 🧩 **Bloky obsahu** — v jednom políčku jich může být víc:
  - ✉️ **Dopis** — zpráva na daný den
  - 🔍 **Nápověda ke schovce** — třeba „podívej se za knihy…“
  - 🎟️ **Poukaz** — třeba „jeden večer bez mobilů“
  - ❓ **Hádanka** — otázka s polem na odpověď, ověřuje server
    (správná odpověď se do prohlížeče obdarovaného nikdy neposílá)
  - 🖼️ **Fotka / video** — odkaz na obrázek (zobrazí se přímo) nebo video
    (zobrazí se jako tlačítko)
- 🌍 **Rozhraní v češtině a angličtině** s přepínačem; výchozí jazyk podle
  prohlížeče (čeština/slovenština → čeština, jinak angličtina)
- 🔒 **Zamčený obsah zůstává na serveru** — zamčená políčka neprozradí
  nadpis ani obsah, odpovědi hádanek se nikdy neposílají ven
- 🐳 **Jeden malý Docker kontejner**, Python + hashování hesla Argon2,
  žádné externí CDN, žádné sledování
- 📱 Responzivní tmavý vánoční design

### Rychlý start (Docker Compose)

```yaml
services:
  openadvent:
    image: ghcr.io/hondraz/openadvent:latest
    container_name: openadvent
    restart: unless-stopped
    ports:
      - "8090:8090"
    environment:
      COOKIE_SECURE: "0"   # při HTTPS nastav "1"
    volumes:
      - ./data:/data
```

```bash
docker compose up -d
```

Pak otevři <http://localhost:8090> a pokračuj
[prvním nastavením](#první-nastavení) níže.

Pokud chceš image postavit ze zdrojáků místo stažení, naklonuj repozitář
a použij přiložený `compose.yaml` (má sekci `build: .`):

```bash
git clone https://github.com/Hondraz/OpenAdvent.git
cd OpenAdvent
docker compose up -d --build
```

### První nastavení

1. Při prvním spuštění kontejner vygeneruje **jednorázový setup token**.
   Najdeš ho v logu kontejneru (`docker compose logs`) nebo v souboru
   `setup-token.txt` v datovém adresáři (`./data/setup-token.txt`).
2. Otevři `http://localhost:8090/admin`.
3. Zadej setup token a zvol si **heslo správce** (aspoň 12 znaků).
   Token po nastavení přestane platit.
4. Nastav název kalendáře, pro koho je, rozsah dat, čas odemykání
   a časové pásmo.
5. Přidej políčka: vyber datum, nadpis, bloky obsahu a případně označ
   políčko jako bonusové, aby se ukázalo v bonusové sekci.
6. Pošli obdarovanému odkaz na hlavní stránku. 🎄

> Tip: jak políčko vypadá, otestuješ tak, že mu dočasně posuneš datum
> na dnešek (nebo dřív), otevřeš kalendář a datum pak vrátíš zpět.

### Unraid

Hotová šablona je v [`unraid/openadvent.xml`](unraid/openadvent.xml).

- **Community Applications:** vyhledej **OpenAdvent** a nainstaluj.
- **Ruční šablona:** v Unraid web UI jdi na *Docker → Add Container*,
  vlož tuhle Template URL a potvrď:

  ```
  https://raw.githubusercontent.com/Hondraz/OpenAdvent/main/unraid/openadvent.xml
  ```

Výchozí hodnoty: port WebUI `8090`, appdata v
`/mnt/user/appdata/openadvent` (v kontejneru `/data`). Po spuštění kontejneru
přečti setup token z logu kontejneru (nebo ze souboru `setup-token.txt`
v appdata složce) a dokonči nastavení na `http://<tvůj-server>:8090/admin`.

### Konfigurace

Nastavuje se proměnnými prostředí (viz také [`.env.example`](.env.example)):

| Proměnná        | Výchozí | Popis |
|-----------------|---------|-------|
| `PORT`          | `8090`  | Port, na kterém aplikace uvnitř kontejneru poslouchá. |
| `DATA_DIR`      | `/data` | Adresář pro databázi a jednorázový setup token. Připoj sem volume, aby data přežila aktualizace. |
| `COOKIE_SECURE` | `0`     | Nastav na `1`, když OpenAdvent běží přes HTTPS (třeba za reverzní proxy), aby se cookie správce posílala jen přes zabezpečené spojení. Pro prosté HTTP v lokální síti nech `0`, jinak přihlášení nebude držet. |
| `TRUST_PROXY`   | `0`     | Nastav na `1` jen za důvěryhodnou reverzní proxy, aby rate limit přihlašování používal `X-Forwarded-For`. |

### Bezpečnost

- Pohled obdarovaného je záměrně veřejný — odemčená políčka otevře každý,
  kdo má odkaz. Odkaz posílej jen tomu, komu kalendář patří, a případně
  aplikaci schovej za přístupovou kontrolu reverzní proxy / VPN.
- Obsah zamčených políček ani odpovědi hádanek se do prohlížeče nikdy
  neposílají; o odemčení rozhoduje server podle data, času odemykání
  a časového pásma.
- Administraci chrání tvoje heslo; jednorázový setup token brání tomu, aby
  si čerstvou instanci přivlastnil někdo cizí dřív než ty — nastavení proto
  dokonči hned po prvním spuštění, zvlášť na veřejném serveru.
- Pokud je kalendář dostupný z internetu, provozuj ho přes HTTPS (reverzní
  proxy) a nastav `COOKIE_SECURE=1`.
- Zálohuj datový adresář (`/data`) — je v něm celý kalendář.

### Licence

[MIT](LICENSE) © 2026 Hondraz
