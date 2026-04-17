#!/usr/bin/env python3
"""Docker Quiz Server - Lynx-compatible text browser quiz"""

from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import html

QUESTIONS = [
    {
        "chapter": "Grundlagen",
        "q": "Was ist ein wesentlicher Vorteil von Container-Virtualisierung gegenueber klassischen VMs?",
        "opts": [
            "Container benoetigen ein vollstaendiges Betriebssystem pro Instanz",
            "Container teilen sich den Kernel des Host-Systems und verbrauchen deutlich weniger RAM",
            "Container koennen nur unter Windows betrieben werden",
            "Container ersetzen physische Server vollstaendig",
        ],
        "ans": 1,
        "exp": "Container teilen den Host-Kernel und brauchen kein eigenes OS pro Instanz - das spart massiv RAM, besonders wenn viele Instanzen parallel laufen.",
    },
    {
        "chapter": "Grundlagen",
        "q": "Welche Aussage ueber Docker und Betriebssysteme ist korrekt?",
        "opts": [
            "Docker ist eine reine Windows-Technologie",
            "Docker laeuft nativ auf Linux; auf Windows funktioniert es eingeschraenkt ueber WSL2",
            "Docker benoetigt zwingend macOS",
            "Docker laeuft auf allen Betriebssystemen gleich gut",
        ],
        "ans": 1,
        "exp": "Docker ist urspruenglich eine Linux-Technologie. Auf Windows wird es ueber WSL2 oder eine Virtualisierungsschicht betrieben, was zu Einschraenkungen fuehrt.",
    },
    {
        "chapter": "Images & Container",
        "q": "Was ist der Unterschied zwischen einem Docker Image und einem Container?",
        "opts": [
            "Es gibt keinen Unterschied, beide Begriffe sind synonym",
            "Ein Image ist die schreibbare Laufzeitinstanz, ein Container die Vorlage",
            "Ein Image ist die unveraenderliche Vorlage; ein Container ist die laufende Instanz davon",
            "Images laufen im Vordergrund, Container immer im Hintergrund",
        ],
        "ans": 2,
        "exp": "Das Image ist die Vorlage (read-only). Wenn Docker ein Image startet, entsteht daraus ein Container - die laufende, schreibbare Instanz.",
    },
    {
        "chapter": "Commands",
        "q": "Was bewirkt der Befehl: docker ps -a",
        "opts": [
            "Zeigt nur aktuell laufende Container",
            "Loescht alle gestoppten Container",
            "Zeigt alle Container (laufend und gestoppt) mit ihrem Status",
            "Listet alle verfuegbaren Images auf",
        ],
        "ans": 2,
        "exp": "ps steht fuer 'process status'. Mit -a (all) werden auch gestoppte Container angezeigt, nicht nur die laufenden.",
    },
    {
        "chapter": "Commands",
        "q": "Welcher Befehl startet nginx im Hintergrund, benennt ihn 'my-nginx' und mappt Port 8080:80?",
        "opts": [
            "docker run nginx --name my-nginx -p 80:8080",
            "docker run -d --name my-nginx -p 8080:80 nginx:alpine",
            "docker start -d my-nginx nginx:alpine -p 8080",
            "docker pull -d my-nginx -p 8080:80 nginx",
        ],
        "ans": 1,
        "exp": "-d steht fuer 'detached' (Hintergrund), --name vergibt den Namen, -p HOST:CONTAINER mappt die Ports.",
    },
    {
        "chapter": "Commands",
        "q": "Was macht das Flag -it bei: docker run -it ubuntu",
        "opts": [
            "Startet den Container im Hintergrund und beendet ihn nach 1 Sekunde",
            "Aktiviert ein interaktives Terminal im Container",
            "Installiert Ubuntu automatisch auf dem Host",
            "Erstellt ein Image aus einem laufenden Container",
        ],
        "ans": 1,
        "exp": "-i steht fuer 'interactive' und -t fuer 'tty' (Terminal). Zusammen ermoeglichen sie die direkte Eingabe von Befehlen im Container.",
    },
    {
        "chapter": "Commands",
        "q": "Mit welchem Befehl laedt man ein Image herunter, ohne es sofort zu starten?",
        "opts": [
            "docker run <image>",
            "docker start <image>",
            "docker pull <image>",
            "docker fetch <image>",
        ],
        "ans": 2,
        "exp": "docker pull laedt das Image in den lokalen Cache, fuehrt es aber nicht aus. docker run wuerde es direkt starten.",
    },
    {
        "chapter": "Interaktion",
        "q": "Wie wechselt man interaktiv in einen bereits laufenden Container?",
        "opts": [
            "docker run -it <container_id>",
            "docker attach --terminal <container_id>",
            "docker exec -it <container_id> /bin/sh",
            "docker enter <container_id>",
        ],
        "ans": 2,
        "exp": "docker exec fuehrt einen Befehl in einem laufenden Container aus. Mit -it und /bin/sh bekommt man eine interaktive Shell.",
    },
    {
        "chapter": "Interaktion",
        "q": "Welche Tastenkombination verlaesst einen Container, ohne ihn zu stoppen?",
        "opts": [
            "Ctrl + C",
            "Ctrl + D",
            "Ctrl + Z",
            "Ctrl + X",
        ],
        "ans": 1,
        "exp": "Ctrl+D beendet die Shell-Sitzung im Container und bringt einen zurueck auf den Host, ohne den Container zu stoppen.",
    },
    {
        "chapter": "Logs & Diagnose",
        "q": "Was gibt 'docker inspect <container>' aus?",
        "opts": [
            "Nur die aktuellen Logs des Containers",
            "Detaillierte Informationen ueber den Container im JSON-Format",
            "Eine Liste aller installierten Pakete im Container",
            "Den aktuellen CPU- und RAM-Verbrauch",
        ],
        "ans": 1,
        "exp": "docker inspect liefert umfangreiche Metadaten als JSON - inklusive IP-Adresse, Mounts, Umgebungsvariablen und Restart-Policy.",
    },
    {
        "chapter": "Logs & Diagnose",
        "q": "Welcher Befehl zeigt die Logs eines Containers lesbar an?",
        "opts": [
            "docker status <container> | cat",
            "docker logs <container> | less",
            "docker inspect <container> --logs",
            "docker ps -l <container>",
        ],
        "ans": 1,
        "exp": "docker logs gibt die Ausgabe des Containers aus. Die Pipe zu less ermoeglicht bequemes Scrollen durch lange Logausgaben.",
    },
    {
        "chapter": "Systemd & Logs",
        "q": "Welcher Befehl prueft, ob der Docker-Dienst auf dem Host-System laeuft?",
        "opts": [
            "docker service check",
            "systemctl status docker.service",
            "journalctl --docker",
            "docker daemon status",
        ],
        "ans": 1,
        "exp": "systemctl ist der Befehl fuer systemd. Mit 'status docker.service' sieht man ob Docker laeuft und eventuelle Fehler.",
    },
    {
        "chapter": "Systemd & Logs",
        "q": "Was macht 'journalctl -u docker'?",
        "opts": [
            "Startet den Docker-Dienst neu",
            "Zeigt alle systemd-Logs der Docker-Unit an",
            "Loescht die Docker-Logs",
            "Exportiert die Logs in eine Datei",
        ],
        "ans": 1,
        "exp": "-u steht fuer 'unit'. Damit filtert journalctl alle Log-Eintraege, die von der docker.service-Unit stammen.",
    },
    {
        "chapter": "Volumes & Netzwerk",
        "q": "Wofuer werden Docker Volumes verwendet?",
        "opts": [
            "Zum Komprimieren von Docker Images",
            "Zur dauerhaften Speicherung von Daten, die den Container-Lebenszyklus ueberdauern",
            "Zur Verwaltung von Netzwerkports",
            "Zur Beschleunigung des Container-Starts",
        ],
        "ans": 1,
        "exp": "Volumes sind der empfohlene Weg um Daten persistent zu speichern. Sie existieren unabhaengig vom Container.",
    },
    {
        "chapter": "Volumes & Netzwerk",
        "q": "Welcher Befehl erstellt ein Docker-Netzwerk namens 'mysql-net'?",
        "opts": [
            "docker net new mysql-net",
            "docker network create mysql-net",
            "docker create --network mysql-net",
            "docker run --network=create mysql-net",
        ],
        "ans": 1,
        "exp": "Mit docker network create wird ein benutzerdefiniertes Netzwerk erstellt. Container im selben Netzwerk koennen sich ueber ihren Namen erreichen.",
    },
    {
        "chapter": "Restart & Wartung",
        "q": "Was bewirkt: docker update --restart unless-stopped <container>?",
        "opts": [
            "Der Container startet nur einmal und wird dann geloescht",
            "Der Container startet automatisch mit Docker und bei Abstuerzen, aber nicht wenn er manuell gestoppt wurde",
            "Der Container wird sofort neu gestartet und alle Daten werden zurueckgesetzt",
            "Der Container pausiert bis er manuell gestartet wird",
        ],
        "ans": 1,
        "exp": "'unless-stopped' ist die empfohlene Restart-Policy: automatischer Start beim Boot und nach Abstuerzen, aber kein Neustart nach manuellem docker stop.",
    },
    {
        "chapter": "Restart & Wartung",
        "q": "Wie entfernt man alle ungenutzten Docker-Ressourcen auf einmal?",
        "opts": [
            "docker rm --all",
            "docker rmi --force",
            "docker system prune",
            "docker clean --unused",
        ],
        "ans": 2,
        "exp": "docker system prune loescht alle nicht verwendeten Container, Images und Netzwerke - sehr nuetzlich um Speicherplatz freizugeben.",
    },
    {
        "chapter": "Images & Filter",
        "q": "Welcher Befehl sucht nach offiziellen Alpine-Images in der Docker Registry?",
        "opts": [
            "docker find --official alpine",
            "docker search --filter=is-official=true alpine",
            "docker images --search alpine:official",
            "docker pull --search alpine",
        ],
        "ans": 1,
        "exp": "docker search durchsucht Docker Hub. Mit --filter=is-official=true werden nur offizielle, von Docker verifizierte Images angezeigt.",
    },
    {
        "chapter": "Images & Filter",
        "q": "Was macht: docker tag old-image:latest new-image:v1.0",
        "opts": [
            "Loescht das alte Image und erstellt ein neues",
            "Erstellt einen neuen Tag-Alias fuer dasselbe Image",
            "Exportiert das Image in eine Datei",
            "Startet das Image unter neuem Namen",
        ],
        "ans": 1,
        "exp": "docker tag erstellt einen neuen Namen/Tag fuer ein bestehendes Image. Das Original bleibt erhalten - es ist wie ein Alias fuer dasselbe Layer-Set.",
    },
    {
        "chapter": "Alpine & Pakete",
        "q": "Was unterscheidet Alpine Linux von Ubuntu/Debian in Docker-Containern?",
        "opts": [
            "Alpine verwendet apt als Paketmanager und hat systemd",
            "Alpine ist besonders gross und fuer Enterprise gedacht",
            "Alpine verwendet apk als Paketmanager und hat kein systemd - ideal fuer schlanke Container",
            "Alpine laeuft nur in Docker Desktop, nicht in der CLI",
        ],
        "ans": 2,
        "exp": "Alpine Linux ist minimal: sehr klein, verwendet apk statt apt/yum, kein systemd. Perfekt fuer schlanke Container-Images.",
    },
]

LETTERS = ["A", "B", "C", "D"]

def page(title, body, extra_style=""):
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>{title}</title>
<style>
body {{ font-family: monospace; max-width: 72ch; margin: 0 auto; padding: 1em; }}
hr {{ border: none; border-top: 1px solid #333; }}
pre {{ white-space: pre-wrap; }}
.box {{ border: 1px solid #333; padding: 0.5em; margin: 0.5em 0; }}
{extra_style}
</style>
</head>
<body>
{body}
</body>
</html>"""

def start_page():
    body = """<pre>
 ____             _             ___        _
|  _ \  ___   ___| | _____ _ _/ _ \ _   _(_)____
| | | |/ _ \ / __| |/ / _ \ '__| | | | | | |_  /
| |_| | (_) | (__|   <  __/ |  | |_| | |_| |/ /
|____/ \___/ \___|_|\_\___|_|   \__\_\\__,_|_/___|

         === DOCKER SCHULUNG QUIZ ===
</pre>
<hr>
<p>Willkommen zum Docker Multiple Choice Quiz!</p>
<p>20 Fragen aus der Docker-Schulung warten auf dich.</p>
<p>Themen: Container-Grundlagen, Commands, Logs, Volumes, Netzwerk und mehr.</p>
<hr>
<p>[<a href="/quiz?q=0&score=0&wrong=0">QUIZ STARTEN</a>]</p>
<hr>
<p>Bedienung in Lynx: Pfeiltasten zum Navigieren, ENTER zum Auswaehlen</p>
"""
    return page("Docker Quiz", body)

def question_page(q_idx, score, wrong, result=None, chosen=None):
    q = QUESTIONS[q_idx]
    total = len(QUESTIONS)
    progress_done = int((q_idx / total) * 40)
    progress_bar = "[" + "#" * progress_done + "-" * (40 - progress_done) + "]"

    body = f"""<pre>
 === DOCKER QUIZ === Frage {q_idx+1}/{total} === Punkte: {score}/{q_idx} ===
{progress_bar}
</pre>
<hr>
<p><b>Kapitel: {q['chapter']}</b></p>
<div class="box">
<p><b>Frage {q_idx+1}:</b> {html.escape(q['q'])}</p>
</div>
"""

    if result is not None:
        # Show result of answered question
        correct_idx = q['ans']
        if result == "correct":
            body += f"""<p>*** RICHTIG! Gut gemacht! ***</p>"""
        else:
            body += f"""<p>XXX FALSCH! Die richtige Antwort war {LETTERS[correct_idx]}: {html.escape(q['opts'][correct_idx])} XXX</p>"""
        body += f"""<div class="box"><p>Erklaerung: {html.escape(q['exp'])}</p></div>\n"""

        if q_idx + 1 < total:
            new_score = score + (1 if result == "correct" else 0)
            new_wrong = wrong + (0 if result == "correct" else 1)
            body += f"""<p>[<a href="/quiz?q={q_idx+1}&score={new_score}&wrong={new_wrong}">NAECHSTE FRAGE --&gt;</a>]</p>"""
        else:
            new_score = score + (1 if result == "correct" else 0)
            new_wrong = wrong + (0 if result == "correct" else 1)
            body += f"""<p>[<a href="/result?score={new_score}&wrong={new_wrong}">ERGEBNIS ANZEIGEN --&gt;</a>]</p>"""
    else:
        # Show answer options as links
        body += "<p>Waehle eine Antwort:</p>\n"
        for i, opt in enumerate(q['opts']):
            body += f"""<p>[<a href="/answer?q={q_idx}&choice={i}&score={score}&wrong={wrong}">{LETTERS[i]}) {html.escape(opt)}</a>]</p>\n"""

    body += "<hr>\n"
    body += f'<p>[<a href="/">Neustart</a>]</p>\n'
    return page(f"Frage {q_idx+1}/{total} - Docker Quiz", body)

def result_page(score, wrong):
    total = len(QUESTIONS)
    pct = int((score / total) * 100)
    skipped = total - score - wrong

    if pct >= 85:
        verdict = "AUSGEZEICHNET! Docker-Profi!"
        stars   = "*** *** ***"
    elif pct >= 65:
        verdict = "GUT GEMACHT! Solide Grundlagen!"
        stars   = "***  ***"
    else:
        verdict = "WEITER UEBEN! Nochmal die Unterlagen anschauen."
        stars   = "***"

    bar_done = int((score / total) * 40)
    bar = "[" + "#" * bar_done + "-" * (40 - bar_done) + "]"

    body = f"""<pre>
 === QUIZ ABGESCHLOSSEN ===

  Ergebnis:  {score} von {total} richtig  ({pct}%)
  Falsch:    {wrong}
  {bar}

  {stars}
  {verdict}
  {stars}
</pre>
<hr>
<p>Richtige Antworten:  {score}/{total}</p>
<p>Falsche Antworten:   {wrong}/{total}</p>
<p>Erreichter Score:    {pct}%</p>
<hr>
<p>[<a href="/quiz?q=0&score=0&wrong=0">NOCHMAL SPIELEN</a>]</p>
<p>[<a href="/">STARTSEITE</a>]</p>
"""
    return page("Ergebnis - Docker Quiz", body)

class QuizHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"[{self.address_string()}] {format % args}")

    def send_html(self, content, code=200):
        encoded = content.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)

        def geti(key, default=0):
            try:
                return int(qs.get(key, [default])[0])
            except:
                return default

        path = parsed.path.rstrip("/") or "/"

        if path == "/" or path == "":
            self.send_html(start_page())

        elif path == "/quiz":
            q_idx = geti("q", 0)
            score = geti("score", 0)
            wrong = geti("wrong", 0)
            if q_idx < 0 or q_idx >= len(QUESTIONS):
                self.send_html(start_page())
            else:
                self.send_html(question_page(q_idx, score, wrong))

        elif path == "/answer":
            q_idx  = geti("q", 0)
            choice = geti("choice", -1)
            score  = geti("score", 0)
            wrong  = geti("wrong", 0)
            if q_idx < 0 or q_idx >= len(QUESTIONS) or choice < 0:
                self.send_html(start_page())
            else:
                q = QUESTIONS[q_idx]
                result = "correct" if choice == q["ans"] else "wrong"
                self.send_html(question_page(q_idx, score, wrong, result=result, chosen=choice))

        elif path == "/result":
            score = geti("score", 0)
            wrong = geti("wrong", 0)
            self.send_html(result_page(score, wrong))

        else:
            self.send_html("<html><body><p>404 Not Found</p><p><a href='/'>Home</a></p></body></html>", 404)

if __name__ == "__main__":
    HOST = "0.0.0.0"
    PORT = 8083
    server = HTTPServer((HOST, PORT), QuizHandler)
    print(f"Docker Quiz Server laeuft auf http://{HOST}:{PORT}")
    print(f"Oeffne in Lynx: lynx http://192.168.2.81:{PORT}")
    print("Strg+C zum Beenden")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer gestoppt.")
