# awx-review
Das Programm dient dazu Changes von AWX-Templates entsprechend darzustellen.
Hauptsächlich geeignet für Jobs mit --check und --diff
Man sucht sich zuerst die Jobnr. in AWX und kann dann folgende Befehle ausführen
awx-review job Jobnr
awx-review changes Jobnr
awx-review events Jobnr
awx-review summary Jobnr

Vorraussetzung ist, dass awxkit installiert ist, also Befehle wie awx ping, awx config, müssen funktionieren.
Nach dem Klonen des Repos in den Ordner awx-review gehen und dort eingeben: pip install -e .
