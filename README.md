# Secure IoT Devices Against Cyberattacks

A software-only smart home security platform. Virtual devices connect to one
virtual hub. The hub checks every message, AI models watch the traffic, and the
home owner chooses protective actions. The website has two sides: the **Attacker
side** launches simulated attacks and the **User side** detects and stops them. No hardware is needed.

## Start

Double-click `start_project.bat`. It installs the Python packages, asks you to
create the attacker (administrator) account the first time, and starts the website at
http://127.0.0.1:5000. The same steps in PowerShell, from this folder:

```powershell
py -m pip install -r requirements.txt
py backend\manage.py create-admin
py backend\app.py
```

## Demonstration

1. Open **User side**, create an account and try to log in. It is refused.
2. In a private browser window open **Attacker side**, log in with the attacker (administrator) account, and approve the new account under **Accounts**.
3. Log in on the User side and choose **Create demo home**.
4. In the attacker window open **Attack console**, choose a device and an attack, and press **Launch attack**.
5. The attacker sees the messages sent and whether the hub noticed. The user gets an alert under **Security** once the attack is detected.
6. The user presses the recommended protection on the alert, for example **Block the attacking connection**.
7. The user sees the attack stopped on the security map. The attacker sees "Blocked by the owner" under **Attack results**.
8. If the response isolated a device, the user presses **Reconnect** when it is safe. It returns with a new key.
9. Ask iChat "Check my home security", "What is my security score?" or "Explain the latest alert".

Three more things to show:

- **Live security map** (Security tab). Start *Repeated failed sign-in* and watch the attacker appear. After the user approves the block, the line is cut and the device keeps working. Compare it with *False sensor data*, where the device itself is isolated.
- **Two-step login** (Account security tab). Scan the QR code with an authenticator app such as Google Authenticator, enter the code and save the recovery codes. The next login asks for a code after the password.
- **Tamper check** (Attacker side, Manage, Audit log). Press **Check for tampering**: it passes. Now change a recent row in MySQL Workbench and press it again. It names the changed entry. Use a copy of the database for this, or put the old value back afterwards.

```sql
SET @n = (SELECT MAX(entry_number) FROM login_system.audit_logs);
SELECT action FROM login_system.audit_logs WHERE entry_number = @n;   -- note the old value
UPDATE login_system.audit_logs SET action = 'edited' WHERE entry_number = @n;
```

If Workbench refuses with error 1175, run `SET SQL_SAFE_UPDATES = 0;` first.

## How it works

| File in `backend/` | Job |
|---|---|
| `app.py` | Web server, public demo simulator, Ollama connection |
| `accounts.py` | Accounts, roles, sessions, CSRF protection, login locks |
| `two_step.py` | Two-step login codes (TOTP, RFC 6238) and recovery codes |
| `audit_chain.py` | Linked audit log and the tamper check |
| `home_simulation.py` | Homes and devices, each owned by one account |
| `gateway.py` | The virtual hub: signatures, replay, topic and reading checks, traffic counts |
| `attacks.py` | Ten laboratory scenarios |
| `detection.py` | Rules, Isolation Forest, Random Forest, risk score |
| `security.py` | Incidents, notifications, approved responses |
| `reports.py` | Security score and downloadable reports |
| `assistant_tools.py` | The fixed list of things the assistant may do |
| `home_mqtt.py` | Optional MQTT link |
| `database.py`, `manage.py` | MySQL or SQLite access, console commands |

**Identity.** Each device has a secret key. Every message carries an HMAC-SHA256
signature, a random number and a time. A wrong signature, a repeated number, an
old time or another device's topic is rejected.

**False data.** A stolen device can sign its messages correctly and still lie.
The hub compares each reading with what that device can physically measure, for
example a refrigerator cannot report 90 °C.

**Two-step login.** The app and the server compute the same six digit code from
a shared secret and the current 30 seconds. A stolen password alone is not
enough. A code works once. Five wrong attempts lock the login for five minutes
and warn the owner and the administrator.

**Website guard.** The website protects itself as well as the devices.

- The browser holds only a random ticket. The database holds its hash. Logging out or ending a login makes a copied cookie useless.
- A login ends after 15 minutes without use for administrators and 30 minutes for users, and always after 8 hours.
- **Account security** lists every place where you are logged in. A login from a new browser sends you a notification.
- Each address may send a limited number of requests in a minute.
- Requests that only an attacker sends, such as `/.env`, `/wp-login.php` or an SQL injection in the address, are refused, recorded and shown to the administrator. Try http://127.0.0.1:5000/.env and look at **Website guard** under Overview on the Attacker side.
- When no administrator exists, the terminal shows a one-time setup code. The Attacker side asks for it, so a visitor cannot make themselves an administrator.

**Audit log.** Each entry carries a keyed fingerprint of itself and of the entry
before it, like links in a chain. Editing or deleting a row breaks the chain.
Entries written before this feature existed cannot be checked, and the page says
how many there are.

**Detection.** Traffic is counted in five second windows with fourteen features.

- Hub rules prove violations, for example an invalid signature.
- Isolation Forest learns normal traffic only. It says whether a window is unusual and cannot name an attack.
- Random Forest learns labelled examples and names the closest known attack.
- One odd window raises no alert. A model finding needs two suspicious windows out of three. An unnamed anomaly needs three in a row.

The models train on simulated traffic at each start, in a few seconds. They are
then measured on separately generated traffic, and the result is saved in
`reports/detection_metrics.json`. The training and test traffic come from the
same simulator, so the high scores do not predict performance on real networks.

**Man-in-the-middle and port scanning.** A message that repeats a known number with
other content was changed on the way, so the hub reports a man in the middle. Port
probes go to virtual ports of the hub only. No real port is opened or contacted.

**Attack path.** The Attack console draws each run as Attacker, Security Hub, IoT device,
with the counted messages on the way. The hub is the receiver of all messages. "Got through"
means that it accepted a message in the name of the device, not that it was sent on to it.

**Attack and response.** The Attack console shows each attack from both sides and counts
what the hub did with the attack messages: let through, refused by the hub, or blocked
after the owner decided. The status comes from these counts. Seven of the ten attacks
are refused automatically, a flood is refused partly, and two attacks that use a
valid key are only detected until the owner isolates the device. A test compares this
text with the behaviour of the hub.

**Technique list and standards.** The Attacker side lists 20 attack techniques in five
groups and says for each what this project protects and what it does not. Malware,
ransomware and phishing are never run. **IoT standards** compares the project with
NIST IR 8259A. Both pages read `frontend/src/iotKnowledge.json`. Change that file when
a protection is added or removed.

**Risk score.** Attack severity (25 to 70), plus up to 20 for how unusual the
traffic is, plus 10 for a camera or lock, plus up to 10 for duration. Below 50
is low, 50 to 79 is medium and 80 or more is critical. Medium and critical
incidents ask the home owner for a decision.

**Security score.** Starts at 100 and loses points for unresolved alerts (critical 25, medium 15, low 5 each, at most 50 per level), two-step
login being off (15), an unlocked door (10), isolated devices (10 each, at most
20), the hub being off (10) and AI models that are not ready (10). The page lists each reason and how
to fix it. The points are this project's own choice, not an industry standard.

**Privacy.** Only the owner can open a home. The attacker side sees homes only as a
reference and device types. Its menu has four buttons: Attack console, Attack results,
Learn and Manage. The Manage pages also show account names
and emails, platform totals and incidents. The database role is still called `admin`.

## Limits

- Devices, addresses and attacks are simulated. The hub's block applies inside the simulation, not to a real network.
- False data inside the normal range is not caught. A refrigerator that reports 5 °C instead of 4 °C looks honest.
- The tamper check shows that a change happened and does not prevent it. It cannot detect a complete older copy of the database being restored, or a change by someone who also has the server key.
- The server key is `SECRET_KEY` in `.env`, or `dataset/secret.key`. If it changes, everyone is logged out, two-step login must be set up again and older audit entries fail the check. Keep it private and keep a copy.
- The guard recognises common attack addresses only. It does not replace a real web firewall.
- The built-in web server is for one computer. Cloud hosting is not set up. See `cloud/deployment_notes.md`.
- Emails are not verified, and there is no password reset by email. Use `manage.py reset-password`.
- The refrigerator, television and camera on the Simulator page are a public shared demonstration.

## Console commands

```powershell
py backend\manage.py create-admin
py backend\manage.py reset-password you@example.com
py backend\manage.py disable-two-step you@example.com
py backend\manage.py claim-homes you@example.com
py backend\manage.py clear-activity
py backend\manage.py restore-activity dataset\cleared\FILE
```

**Reset buttons.** On the Security tab, the owner can clear the alerts, traffic and activity
of a home and lift its blocks and isolation. The last five backups of each home stay in
`dataset\cleared`. On the attacker side, Reset stops all attacks and clears only the
attacker's results: the owner's evidence stays. Both are recorded in the audit log.

`clear-activity` clears all homes at once. Close the website, then
double-click `clear_recent_data.bat`. It clears attack results, incidents, alerts,
traffic and device activity, after saving a backup in `dataset\cleared`.
Accounts, homes, devices, subscriptions, sensor readings and the audit log stay.
`restore-activity` brings a backup back.

`disable-two-step` helps after a lost phone with no recovery codes left.
`claim-homes` gives homes made before accounts existed to one account. Until
then they stay hidden.

## Optional MQTT broker

Without a broker, messages go straight to the hub and everything works. To use
Mosquitto, install it and run these from this folder. Choose two passwords when asked.

```powershell
& "C:\Program Files\mosquitto\mosquitto_passwd.exe" -c mqtt\passwords.txt devices
& "C:\Program Files\mosquitto\mosquitto_passwd.exe" mqtt\passwords.txt hub
& "C:\Program Files\mosquitto\mosquitto.exe" -c mqtt\mosquitto.conf
```

Copy the `HOME_MQTT_` lines from `.env.example` into `.env`, set
`HOME_MQTT_ENABLED=true` and the same two passwords, and restart the website.
The device account can only publish readings. The hub account can only read
them and publish alerts.

## Tests

```powershell
py -m unittest discover -s tests
```

The tests use a temporary database.

# Earlier simulator guide

A software-only device dashboard with a React frontend and a Python Flask backend. It shows illustrated CCTV, refrigerator and environmental sensor devices. The backend generates simulated readings every five seconds. MySQL is supported for persistent sensor storage. CSV mode is available without a database password.

The CCTV scene is an illustration, not a live camera feed. Refrigerator and camera details are simulated in memory. Sensor temperature and humidity history is stored in CSV or MySQL.

## Prerequisites

- Python 3 with pip
- Node.js with npm
- MySQL Server and a database account for MySQL mode

## 1. Install dependencies

Open the `iot_simulation` folder in VS Code. In its PowerShell terminal run

```powershell
py -m pip install -r requirements.txt
cd frontend
npm.cmd install
cd ..
```

You can install the Python packages in a virtual environment instead if one is already working. Use that environment's Python to start the backend.

## 2. Configure MySQL

In MySQL Workbench, open a query tab and run the contents of `database.sql`. Then copy the example settings

```powershell
Copy-Item .env.example .env
```

Edit `.env` with your MySQL username and password. The database name is `login_system` and the setup script includes the `users` table. The backend creates the readings table on startup. Keep the `.env` file on your computer.

For a quick preview without MySQL, skip this step and set `STORAGE_MODE=csv` in `.env`. If no `.env` exists, CSV is the default. MySQL mode requires credentials accepted by your MySQL server.

## 3. Start the website

In the first VS Code terminal, from `iot_simulation` run

```powershell
py backend\app.py
```

Open a second terminal in the same folder and run

```powershell
cd frontend
npm.cmd run dev
```

Open the local URL printed by Vite, usually http://127.0.0.1:5173. Keep both terminals running. Press Ctrl+C in each terminal to stop.

The backend generates readings automatically. Do not run `virtual_device.py` at the same time. The dashboard refreshes every three seconds. Pause and Resume control the browser's refresh, while the backend continues generating readings.

## Data

### Home device records

The home inventory API stores a home name, device name and description for the logged-in account. The records are stored in the MySQL `home_inventory` table. The table is created when first accessed.

The MySQL server and `login_system` database must exist. Run `database.sql` in MySQL Workbench and set the connection values in `.env` as described above. Home records use MySQL even when sensor storage is set to CSV.

MySQL mode stores new readings in the `sensor_readings` table. CSV mode appends to `dataset/sensor_readings.csv` and displays its recent readings. Existing CSV records are not imported into MySQL automatically.

The virtual device produces synthetic readings. The dashboard currently displays sensor telemetry and history.

The Activity page shows the latest 100 simulated device updates. Full activity is appended to `dataset/device_activity.jsonl` in both storage modes. Camera previews remain illustrated.

## Run with one terminal

Build the frontend after making frontend changes

```powershell
cd frontend
npm.cmd run build
cd ..
py backend\app.py
```

Open http://127.0.0.1:5000. The Python server serves the built dashboard and API together. Keep it running. Restart Python after backend changes.

## Optional local AI assistant

Install [Ollama for Windows](https://ollama.com/download/windows), then open a new PowerShell terminal and run

```powershell
ollama pull qwen3:1.7b
```

The download is about 1.4 GB. On a slow computer use `qwen3:0.6b` (523 MB), which is faster and makes more mistakes. When both are installed, iChat uses `qwen3:1.7b`. Ollama runs locally on port 11434. Start the Python backend and open **Assistant** in the simulator. Select **Check again** if the page initially reports the model unavailable.

Press the robot button at the bottom right to open iChat. It greets you. Its eyes follow the mouse and its mouth moves while it speaks. Browsers allow sound only after your first click or key. Try these

- `Hi chat`
- `What time is it?`, `time in London`, `what is 15% of 2400?`
- `What is a replay attack?` and other security words, from a glossary in the project
- `Scroll down`, `stop`, `scroll up`, `go to the top`
- `Open attacker side and close`, `open user side then open simulator`, `open youtube`, `close chat`
- After login: `Check my home security`, `What is my security score?`, `Explain the latest alert`

These work without Ollama. Every other question goes to the Ollama model on your computer. Each answer shows what iChat did and when.

To speak, press **Mic off** at the top of the chat so that it shows **Mic on**, and allow the microphone. `Stop` ends scrolling or speaking. `Stop listening` turns the microphone off. Typing always works.

Limits

- Speech recognition needs Chrome or Edge and an internet connection.
- A small model makes mistakes. In our test `qwen3:0.6b` said that every month has 31 days and named the wrong author of the Ramayana. `qwen3:1.7b` answered both correctly but also made a mistake in another answer. Check important answers with the Google link under them.
- The small models write poor Hindi and Kannada, so iChat offers Google links for translation and for general questions in Kannada.
- The model has no internet access, so iChat offers a Google link for news, weather and prices.
- iChat opens the Attacker side but never logs in. You type the password.
- iChat can close only tabs that it opened itself, and some websites block even that.
- The model can only write text. Switching a device needs your click on Confirm.

To use another locally installed Ollama model, set `OLLAMA_MODEL` in `.env` and restart the backend.
