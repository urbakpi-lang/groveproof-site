/* EUDRzy — pagina per i produttori (supply.html): disegnare l'appezzamento sul telefono.
   - camminare lungo il confine con il GPS (si aggiunge un punto ogni pochi metri, schermo sempre acceso);
   - toccare gli angoli sulla mappa satellitare;
   - salvare la propria posizione come punto (appezzamenti sotto 4 ha).
   Funziona senza rete: bozze e invii restano sul telefono e partono da soli quando torna la connessione.
   Il poligono passa dal validatore TRACES (geojson-tool.js) prima di essere aggiunto. */
(function () {
  var GP = window.GP, $ = function (i) { return document.getElementById(i); }, esc = GP.esc;
  var S = {
    en: { h: "Draw or walk the plot", p: "On your phone you can walk along the boundary with GPS, or tap the corners on the satellite map.",
      walk: "Walk the boundary (GPS)", tap: "Tap the corners", here: "My position as a point", undo: "Undo", finish: "Finish", cancel: "Cancel",
      acc: "GPS accuracy ±%m m", pts: "%n points", area: "%a ha", wait_gps: "Waiting for GPS signal… stand outside, away from buildings.",
      walk_tip: "Walk slowly along the boundary. Keep this screen open. Press Finish when you are back at the start.",
      tap_tip: "Tap each corner of the plot on the map, in order.", weak: "Weak signal (±%m m): wait a moment before moving on.",
      no_gps: "GPS is not available. Allow location access in the browser settings, or tap the corners on the map.",
      few: "At least 3 points are needed for a plot.", name: "Plot name", country: "Country (ISO2)", add: "Add this plot", added: "Plot added: %s",
      point_big: "A point is accepted only for plots up to 4 ha. For larger plots, walk or tap the boundary.",
      list: "Plots drawn on this phone", remove: "Remove",
      off: "Works without internet: plots are saved on this phone and sent automatically when you are back online. The map imagery needs a connection (open it once with Wi‑Fi).",
      offline: "You are offline. Your plots are saved on this phone.", queued: "Saved on this phone. It will be sent automatically when you are back online.",
      flushed: "Sent: %n plot(s) that were waiting on this phone.", install: "Install as an app", ios: "To install: tap Share, then “Add to Home Screen”.",
      pv_wait: "Checking this plot with satellite data…", pv_ok: "Preliminary satellite check: no forest loss detected after 2020.", pv_nf: "Preliminary satellite check: this land was not forest in 2020.", pv_risk: "Preliminary satellite check: the satellite shows forest loss after 2020. Check that the boundary is right; your buyer will review it.", pv_na: "The satellite check is not available right now; your buyer will check this plot.", pv_note: "Each check is recorded and visible to your buyer.", ov_reg: "Warning: %p% of this plot overlaps a plot your buyer already has. Check the boundary.", ov_self: "Warning: this plot overlaps “%s”, drawn on this phone.", avg: "Stand still: averaging GPS readings… %s s", fast: "You are walking fast: slow down for an accurate boundary.", st_ok: "no loss", st_nf: "not forest 2020", st_risk: "to check", st_na: "not checked",
      sat: "Satellite", map: "Map" },
    de: { h: "Grundstück zeichnen oder ablaufen", p: "Auf dem Handy können Sie die Grenze mit GPS ablaufen oder die Ecken auf der Satellitenkarte antippen.",
      walk: "Grenze ablaufen (GPS)", tap: "Ecken antippen", here: "Mein Standort als Punkt", undo: "Rückgängig", finish: "Fertig", cancel: "Abbrechen",
      acc: "GPS-Genauigkeit ±%m m", pts: "%n Punkte", area: "%a ha", wait_gps: "Warte auf GPS-Signal… bitte im Freien, weg von Gebäuden.",
      walk_tip: "Gehen Sie langsam die Grenze entlang. Lassen Sie diesen Bildschirm offen. Tippen Sie auf Fertig, wenn Sie wieder am Start sind.",
      tap_tip: "Tippen Sie die Ecken des Grundstücks der Reihe nach auf der Karte an.", weak: "Schwaches Signal (±%m m): kurz warten, bevor Sie weitergehen.",
      no_gps: "GPS ist nicht verfügbar. Erlauben Sie den Standortzugriff in den Browser-Einstellungen oder tippen Sie die Ecken auf der Karte an.",
      few: "Für ein Grundstück sind mindestens 3 Punkte nötig.", name: "Name des Grundstücks", country: "Land (ISO2)", add: "Grundstück hinzufügen", added: "Grundstück hinzugefügt: %s",
      point_big: "Ein Punkt ist nur für Grundstücke bis 4 ha zulässig. Größere Grundstücke bitte ablaufen oder Ecken antippen.",
      list: "Auf diesem Handy gezeichnete Grundstücke", remove: "Entfernen",
      off: "Funktioniert ohne Internet: Grundstücke bleiben auf dem Handy gespeichert und werden automatisch gesendet, sobald wieder Verbindung besteht. Die Satellitenkarte braucht Verbindung (einmal mit WLAN öffnen).",
      offline: "Sie sind offline. Ihre Grundstücke sind auf diesem Handy gespeichert.", queued: "Auf diesem Handy gespeichert. Wird automatisch gesendet, sobald Sie wieder online sind.",
      flushed: "Gesendet: %n Grundstück(e), die auf diesem Handy gewartet haben.", install: "Als App installieren", ios: "Zum Installieren: Teilen antippen, dann „Zum Home-Bildschirm“.",
      pv_wait: "Grundstück wird mit Satellitendaten geprüft…", pv_ok: "Vorläufige Satellitenprüfung: kein Waldverlust nach 2020 erkannt.", pv_nf: "Vorläufige Satellitenprüfung: Diese Fläche war 2020 kein Wald.", pv_risk: "Vorläufige Satellitenprüfung: Der Satellit zeigt Waldverlust nach 2020. Prüfen Sie, ob die Grenze stimmt; Ihr Abnehmer sieht sich das an.", pv_na: "Die Satellitenprüfung ist gerade nicht verfügbar; Ihr Abnehmer prüft dieses Grundstück.", pv_note: "Jede Prüfung wird gespeichert und ist für Ihren Abnehmer sichtbar.", ov_reg: "Achtung: %p % dieses Grundstücks überschneiden sich mit einem Grundstück, das Ihr Abnehmer schon hat. Bitte Grenze prüfen.", ov_self: "Achtung: Dieses Grundstück überschneidet sich mit „%s“ auf diesem Handy.", avg: "Bitte stillstehen: GPS-Werte werden gemittelt… %s s", fast: "Sie gehen schnell: langsamer gehen für eine genaue Grenze.", st_ok: "kein Verlust", st_nf: "2020 kein Wald", st_risk: "prüfen", st_na: "nicht geprüft",
      sat: "Satellit", map: "Karte" },
    it: { h: "Disegna o percorri l'appezzamento", p: "Dal telefono puoi camminare lungo il confine con il GPS, oppure toccare gli angoli sulla mappa satellitare.",
      walk: "Percorri il confine (GPS)", tap: "Tocca gli angoli", here: "La mia posizione come punto", undo: "Annulla ultimo", finish: "Fine", cancel: "Annulla",
      acc: "Precisione GPS ±%m m", pts: "%n punti", area: "%a ha", wait_gps: "In attesa del segnale GPS… stai all'aperto, lontano dagli edifici.",
      walk_tip: "Cammina piano lungo il confine. Tieni aperta questa schermata. Premi Fine quando sei tornato al punto di partenza.",
      tap_tip: "Tocca in ordine gli angoli dell'appezzamento sulla mappa.", weak: "Segnale debole (±%m m): aspetta un momento prima di proseguire.",
      no_gps: "Il GPS non è disponibile. Consenti l'accesso alla posizione nelle impostazioni del browser, oppure tocca gli angoli sulla mappa.",
      few: "Servono almeno 3 punti per un appezzamento.", name: "Nome dell'appezzamento", country: "Paese (ISO2)", add: "Aggiungi l'appezzamento", added: "Appezzamento aggiunto: %s",
      point_big: "Un punto è accettato solo fino a 4 ha. Per appezzamenti più grandi percorri o tocca il confine.",
      list: "Appezzamenti disegnati su questo telefono", remove: "Rimuovi",
      off: "Funziona senza internet: gli appezzamenti restano salvati sul telefono e partono da soli quando torna la connessione. La mappa satellitare ha bisogno di rete (aprila una volta con il Wi‑Fi).",
      offline: "Sei offline. I tuoi appezzamenti sono salvati su questo telefono.", queued: "Salvato su questo telefono. Verrà inviato da solo quando tornerai online.",
      flushed: "Inviati: %n appezzamento/i che aspettavano su questo telefono.", install: "Installa come app", ios: "Per installare: tocca Condividi, poi «Aggiungi alla schermata Home».",
      pv_wait: "Verifica dell'appezzamento con i dati satellitari…", pv_ok: "Verifica satellitare preliminare: nessuna perdita di foresta rilevata dopo il 2020.", pv_nf: "Verifica satellitare preliminare: nel 2020 questo terreno non era foresta.", pv_risk: "Verifica satellitare preliminare: il satellite mostra una perdita di foresta dopo il 2020. Controlla che il confine sia giusto; il tuo cliente lo esaminerà.", pv_na: "La verifica satellitare ora non è disponibile; il tuo cliente controllerà questo appezzamento.", pv_note: "Ogni verifica viene registrata ed è visibile al tuo cliente.", ov_reg: "Attenzione: il %p% di questo appezzamento si sovrappone a uno che il tuo cliente ha già. Controlla il confine.", ov_self: "Attenzione: questo appezzamento si sovrappone a «%s», disegnato su questo telefono.", avg: "Resta fermo: media delle letture GPS… %s s", fast: "Stai camminando veloce: rallenta per un confine preciso.", st_ok: "nessuna perdita", st_nf: "non foresta 2020", st_risk: "da controllare", st_na: "non verificato",
      sat: "Satellite", map: "Mappa" },
    fr: { h: "Dessiner ou parcourir la parcelle", p: "Sur votre téléphone, vous pouvez marcher le long de la limite avec le GPS ou toucher les coins sur la carte satellite.",
      walk: "Parcourir la limite (GPS)", tap: "Toucher les coins", here: "Ma position comme point", undo: "Annuler", finish: "Terminer", cancel: "Annuler",
      acc: "Précision GPS ±%m m", pts: "%n points", area: "%a ha", wait_gps: "En attente du signal GPS… restez dehors, loin des bâtiments.",
      walk_tip: "Marchez lentement le long de la limite. Gardez cet écran ouvert. Touchez Terminer une fois revenu au départ.",
      tap_tip: "Touchez dans l'ordre les coins de la parcelle sur la carte.", weak: "Signal faible (±%m m) : attendez un instant avant de continuer.",
      no_gps: "Le GPS n'est pas disponible. Autorisez la localisation dans les réglages du navigateur, ou touchez les coins sur la carte.",
      few: "Il faut au moins 3 points pour une parcelle.", name: "Nom de la parcelle", country: "Pays (ISO2)", add: "Ajouter la parcelle", added: "Parcelle ajoutée : %s",
      point_big: "Un point n'est accepté que jusqu'à 4 ha. Pour les parcelles plus grandes, parcourez ou touchez la limite.",
      list: "Parcelles dessinées sur ce téléphone", remove: "Retirer",
      off: "Fonctionne sans internet : les parcelles restent enregistrées sur le téléphone et partent toutes seules au retour de la connexion. La carte satellite a besoin du réseau (ouvrez-la une fois en Wi‑Fi).",
      offline: "Vous êtes hors ligne. Vos parcelles sont enregistrées sur ce téléphone.", queued: "Enregistré sur ce téléphone. L'envoi se fera tout seul dès que vous serez en ligne.",
      flushed: "Envoyé : %n parcelle(s) qui attendaient sur ce téléphone.", install: "Installer comme application", ios: "Pour installer : touchez Partager, puis « Sur l'écran d'accueil ».",
      pv_wait: "Vérification de la parcelle avec les données satellite…", pv_ok: "Vérification satellite préliminaire : aucune perte de forêt détectée après 2020.", pv_nf: "Vérification satellite préliminaire : ce terrain n'était pas une forêt en 2020.", pv_risk: "Vérification satellite préliminaire : le satellite montre une perte de forêt après 2020. Vérifiez que la limite est juste ; votre acheteur l'examinera.", pv_na: "La vérification satellite n'est pas disponible pour le moment ; votre acheteur vérifiera cette parcelle.", pv_note: "Chaque vérification est enregistrée et visible par votre acheteur.", ov_reg: "Attention : %p % de cette parcelle chevauchent une parcelle que votre acheteur a déjà. Vérifiez la limite.", ov_self: "Attention : cette parcelle chevauche « %s », dessinée sur ce téléphone.", avg: "Ne bougez pas : moyenne des mesures GPS… %s s", fast: "Vous marchez vite : ralentissez pour une limite précise.", st_ok: "aucune perte", st_nf: "pas forêt 2020", st_risk: "à vérifier", st_na: "non vérifiée",
      sat: "Satellite", map: "Carte" },
    es: { h: "Dibuje o recorra la parcela", p: "Desde el teléfono puede caminar por el límite con el GPS o tocar las esquinas en el mapa satelital.",
      walk: "Recorrer el límite (GPS)", tap: "Tocar las esquinas", here: "Mi posición como punto", undo: "Deshacer", finish: "Terminar", cancel: "Cancelar",
      acc: "Precisión GPS ±%m m", pts: "%n puntos", area: "%a ha", wait_gps: "Esperando la señal GPS… quédese al aire libre, lejos de edificios.",
      walk_tip: "Camine despacio por el límite. Mantenga esta pantalla abierta. Toque Terminar cuando vuelva al punto de partida.",
      tap_tip: "Toque en orden las esquinas de la parcela en el mapa.", weak: "Señal débil (±%m m): espere un momento antes de seguir.",
      no_gps: "El GPS no está disponible. Permita el acceso a la ubicación en los ajustes del navegador o toque las esquinas en el mapa.",
      few: "Se necesitan al menos 3 puntos para una parcela.", name: "Nombre de la parcela", country: "País (ISO2)", add: "Añadir la parcela", added: "Parcela añadida: %s",
      point_big: "Un punto solo se acepta hasta 4 ha. Para parcelas más grandes, recorra o toque el límite.",
      list: "Parcelas dibujadas en este teléfono", remove: "Quitar",
      off: "Funciona sin internet: las parcelas se guardan en el teléfono y se envían solas cuando vuelve la conexión. El mapa satelital necesita conexión (ábralo una vez con Wi‑Fi).",
      offline: "Está sin conexión. Sus parcelas están guardadas en este teléfono.", queued: "Guardado en este teléfono. Se enviará solo cuando vuelva a tener conexión.",
      flushed: "Enviado: %n parcela(s) que esperaban en este teléfono.", install: "Instalar como aplicación", ios: "Para instalar: toque Compartir y luego «Añadir a pantalla de inicio».",
      pv_wait: "Verificando la parcela con datos satelitales…", pv_ok: "Verificación satelital preliminar: no se detectó pérdida de bosque después de 2020.", pv_nf: "Verificación satelital preliminar: este terreno no era bosque en 2020.", pv_risk: "Verificación satelital preliminar: el satélite muestra pérdida de bosque después de 2020. Compruebe que el límite sea correcto; su comprador lo revisará.", pv_na: "La verificación satelital no está disponible ahora; su comprador revisará esta parcela.", pv_note: "Cada verificación queda registrada y su comprador puede verla.", ov_reg: "Atención: el %p % de esta parcela se superpone con una que su comprador ya tiene. Revise el límite.", ov_self: "Atención: esta parcela se superpone con «%s», dibujada en este teléfono.", avg: "Quédese quieto: promediando lecturas GPS… %s s", fast: "Camina rápido: vaya más despacio para un límite preciso.", st_ok: "sin pérdida", st_nf: "no bosque 2020", st_risk: "revisar", st_na: "sin verificar",
      sat: "Satélite", map: "Mapa" },
    pl: { h: "Narysuj lub obejdź działkę", p: "Na telefonie możesz obejść granicę z GPS albo dotknąć narożników na mapie satelitarnej.",
      walk: "Obejdź granicę (GPS)", tap: "Dotknij narożników", here: "Moja pozycja jako punkt", undo: "Cofnij", finish: "Zakończ", cancel: "Anuluj",
      acc: "Dokładność GPS ±%m m", pts: "punkty: %n", area: "%a ha", wait_gps: "Czekam na sygnał GPS… stań na zewnątrz, z dala od budynków.",
      walk_tip: "Idź powoli wzdłuż granicy. Nie zamykaj tego ekranu. Dotknij Zakończ po powrocie do punktu startu.",
      tap_tip: "Dotknij po kolei narożników działki na mapie.", weak: "Słaby sygnał (±%m m): poczekaj chwilę przed dalszą drogą.",
      no_gps: "GPS jest niedostępny. Zezwól na dostęp do lokalizacji w ustawieniach przeglądarki albo dotknij narożników na mapie.",
      few: "Działka wymaga co najmniej 3 punktów.", name: "Nazwa działki", country: "Kraj (ISO2)", add: "Dodaj działkę", added: "Dodano działkę: %s",
      point_big: "Punkt jest dopuszczalny tylko do 4 ha. Większe działki obejdź lub zaznacz granicę.",
      list: "Działki narysowane na tym telefonie", remove: "Usuń",
      off: "Działa bez internetu: działki zostają zapisane w telefonie i wysyłają się same po powrocie połączenia. Mapa satelitarna wymaga połączenia (otwórz ją raz przez Wi‑Fi).",
      offline: "Jesteś offline. Twoje działki są zapisane w tym telefonie.", queued: "Zapisano w tym telefonie. Wyślemy automatycznie po powrocie połączenia.",
      flushed: "Wysłano działki czekające w tym telefonie: %n.", install: "Zainstaluj jako aplikację", ios: "Aby zainstalować: dotknij Udostępnij, potem „Do ekranu początkowego”.",
      pv_wait: "Sprawdzanie działki na danych satelitarnych…", pv_ok: "Wstępna weryfikacja satelitarna: nie wykryto utraty lasu po 2020 r.", pv_nf: "Wstępna weryfikacja satelitarna: w 2020 r. ten teren nie był lasem.", pv_risk: "Wstępna weryfikacja satelitarna: satelita pokazuje utratę lasu po 2020 r. Sprawdź, czy granica jest poprawna; kupujący to przejrzy.", pv_na: "Weryfikacja satelitarna jest teraz niedostępna; kupujący sprawdzi tę działkę.", pv_note: "Każda weryfikacja jest zapisywana i widoczna dla kupującego.", ov_reg: "Uwaga: %p% tej działki pokrywa się z działką, którą kupujący już ma. Sprawdź granicę.", ov_self: "Uwaga: ta działka pokrywa się z „%s” narysowaną na tym telefonie.", avg: "Stój w miejscu: uśrednianie odczytów GPS… %s s", fast: "Idziesz szybko: zwolnij, aby granica była dokładna.", st_ok: "bez utraty", st_nf: "nie las 2020", st_risk: "do sprawdzenia", st_na: "niesprawdzona",
      sat: "Satelita", map: "Mapa" },
    pt: { h: "Desenhe ou percorra a área", p: "No celular você pode caminhar pelo limite com o GPS ou tocar nos cantos no mapa de satélite.",
      walk: "Percorrer o limite (GPS)", tap: "Tocar nos cantos", here: "Minha posição como ponto", undo: "Desfazer", finish: "Concluir", cancel: "Cancelar",
      acc: "Precisão do GPS ±%m m", pts: "%n pontos", area: "%a ha", wait_gps: "Aguardando sinal de GPS… fique ao ar livre, longe de construções.",
      walk_tip: "Caminhe devagar pelo limite. Mantenha esta tela aberta. Toque em Concluir quando voltar ao ponto de partida.",
      tap_tip: "Toque nos cantos da área no mapa, em ordem.", weak: "Sinal fraco (±%m m): espere um pouco antes de seguir.",
      no_gps: "O GPS não está disponível. Permita o acesso à localização nas configurações do navegador ou toque nos cantos no mapa.",
      few: "São necessários pelo menos 3 pontos para uma área.", name: "Nome da área", country: "País (ISO2)", add: "Adicionar esta área", added: "Área adicionada: %s",
      point_big: "Um ponto só é aceito para áreas de até 4 ha. Para áreas maiores, percorra ou toque no limite.",
      list: "Áreas desenhadas neste celular", remove: "Remover",
      off: "Funciona sem internet: as áreas ficam salvas no celular e são enviadas sozinhas quando a conexão voltar. O mapa de satélite precisa de conexão (abra uma vez com Wi‑Fi).",
      offline: "Você está sem internet. Suas áreas estão salvas neste celular.", queued: "Salvo neste celular. Será enviado automaticamente quando você voltar a ficar online.",
      flushed: "Enviado: %n área(s) que estavam esperando neste celular.", install: "Instalar como aplicativo", ios: "Para instalar: toque em Compartilhar e depois em “Adicionar à Tela de Início”.",
      pv_wait: "Verificando a área com dados de satélite…", pv_ok: "Verificação preliminar por satélite: nenhuma perda de floresta detectada após 2020.", pv_nf: "Verificação preliminar por satélite: esta terra não era floresta em 2020.", pv_risk: "Verificação preliminar por satélite: o satélite mostra perda de floresta após 2020. Confira se o limite está correto; seu comprador vai analisar.", pv_na: "A verificação por satélite não está disponível agora; seu comprador vai verificar esta área.", pv_note: "Cada verificação fica registrada e é visível para o seu comprador.", ov_reg: "Atenção: %p% desta área se sobrepõe a uma área que seu comprador já tem. Confira o limite.", ov_self: "Atenção: esta área se sobrepõe a “%s”, desenhada neste celular.", avg: "Fique parado: calculando a média das leituras de GPS… %s s", fast: "Você está andando rápido: vá mais devagar para um limite preciso.", st_ok: "sem perda", st_nf: "não floresta 2020", st_risk: "verificar", st_na: "não verificada",
      sat: "Satélite", map: "Mapa" }
  };
  function T(k, o) { var d = S[GP.lang] || S.en, s = d[k] != null ? d[k] : S.en[k]; Object.keys(o || {}).forEach(function (x) { s = s.split("%" + x).join(o[x]); }); return s; }

  var token = new URLSearchParams(location.search).get("t") || "";
  var KEY = "gp_field_" + token, lastFix = null, plots = [], mode = null, pts = [], watch = null, lastAcc = null, wake = null, map, layer, live, me, defaultCountry = "";
  function store(k, v) { try { if (v === undefined) return JSON.parse(localStorage.getItem(k) || "null"); localStorage.setItem(k, JSON.stringify(v)); } catch (e) { return null; } }
  plots = store(KEY) || [];
  var F = window.GPField = { plots: function () { return plots.slice(); }, onChange: null, clear: function () { plots = []; save(); } };
  function save() { store(KEY, plots); renderList(); if (F.onChange) F.onChange(); }

  // ---------- geometria ----------
  function areaHa(ring) {
    if (ring.length < 3) return 0;
    var lat0 = ring[0][1] * Math.PI / 180, kx = 111320 * Math.cos(lat0), ky = 110540, a = 0;
    for (var i = 0; i < ring.length; i++) { var p = ring[i], q = ring[(i + 1) % ring.length]; a += p[0] * kx * q[1] * ky - q[0] * kx * p[1] * ky; }
    return Math.abs(a) / 2 / 10000;
  }
  function dist(a, b) { var kx = 111320 * Math.cos(a[1] * Math.PI / 180); return Math.hypot((a[0] - b[0]) * kx, (a[1] - b[1]) * 110540); }
  function r6(v) { return Math.round(v * 1e6) / 1e6; }

  // ---------- mappa ----------
  function loadLeaflet() {
    if (window.L) return Promise.resolve();
    function add(tag, attrs) { return new Promise(function (ok, ko) { var e = document.createElement(tag); Object.keys(attrs).forEach(function (k) { e[k] = attrs[k]; }); e.onload = ok; e.onerror = ko; document.head.appendChild(e); }); }
    return Promise.all([add("link", { rel: "stylesheet", href: "/assets/leaflet/leaflet.css" }), add("script", { src: "/assets/leaflet/leaflet.js" })]);
  }
  function showMap() { $("fmap").classList.remove("idle"); initMap(); setTimeout(function () { map.invalidateSize(); }, 30); }
  function initMap() {
    if (map) return;
    var L = window.L;
    map = L.map("fmap", { tap: true }).setView([4, -40], 2);
    var sat = L.tileLayer("https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg", { maxZoom: 19, maxNativeZoom: 15,
      attribution: '<a href="https://s2maps.eu">Sentinel-2 cloudless</a> by EOX (Contains modified Copernicus Sentinel data 2016 &amp; 2017)' }).addTo(map);
    var osm = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19, attribution: "© OpenStreetMap contributors" });
    var base = {}; base[T("sat")] = sat; base[T("map")] = osm; L.control.layers(base, null, { collapsed: true }).addTo(map);
    layer = L.layerGroup().addTo(map); live = L.layerGroup().addTo(map);
    map.on("click", function (e) { if (mode !== "tap") return; pts.push([r6(e.latlng.lng), r6(e.latlng.lat)]); draw(); });
    drawSaved();
    if (plots.length) { try { map.fitBounds(layer.getBounds(), { padding: [20, 20], maxZoom: 17 }); } catch (e) { } }
    else if (navigator.geolocation) navigator.geolocation.getCurrentPosition(function (p) { map.setView([p.coords.latitude, p.coords.longitude], 16); }, function () { }, { timeout: 8000, maximumAge: 600000 });
  }
  function drawSaved() {
    if (!layer) return; var L = window.L; layer.clearLayers();
    plots.forEach(function (p) {
      var g = p.geometry ? L.geoJSON(p.geometry, { style: { color: "#F0B44C", weight: 3, fillOpacity: .15 } }) : L.circleMarker([p.lat, p.lng], { radius: 7, color: "#fff", weight: 2, fillColor: "#F0B44C", fillOpacity: 1 });
      g.bindTooltip(String(p.ref), { permanent: true, direction: "center", className: "plot-label" }).addTo(layer);
    });
  }
  function draw() {
    var L = window.L; live.clearLayers();
    var ll = pts.map(function (p) { return [p[1], p[0]]; });
    if (ll.length >= 3) L.polygon(ll, { color: "#fff", weight: 5, fill: false }).addTo(live);
    if (ll.length >= 2) L.polyline(ll.length >= 3 ? ll.concat([ll[0]]) : ll, { color: "#1E6A48", weight: 3, dashArray: ll.length >= 3 ? null : "6 6" }).addTo(live);
    ll.forEach(function (x) { L.circleMarker(x, { radius: 4, color: "#fff", weight: 2, fillColor: "#1E6A48", fillOpacity: 1 }).addTo(live); });
    if (me) me.addTo(live);
    stat();
  }
  function stat() {
    var parts = [];
    if (mode === "walk") parts.push(lastAcc == null ? T("wait_gps") : T("acc", { m: Math.round(lastAcc) }));
    parts.push(T("pts", { n: pts.length }));
    if (pts.length >= 3) parts.push(T("area", { a: areaHa(pts).toFixed(2) }));
    $("fstat").textContent = parts.join(" · ");
    $("fFinish").disabled = pts.length < 3; $("fUndo").disabled = !pts.length;
  }

  // ---------- modalità ----------
  function setMode(m) {
    mode = m; pts = []; me = null; lastAcc = null;
    $("fmodes").classList.toggle("hide", !!m); $("fctl").classList.toggle("hide", !m); $("fsave").classList.add("hide"); $("fmsg").innerHTML = "";
    $("ftip").textContent = m === "walk" ? T("walk_tip") : m === "tap" ? T("tap_tip") : "";
    $("fmap").classList.toggle("tapping", m === "tap");
    if (live) live.clearLayers();
    if (m) { stat(); setTimeout(function () { try { $("fmap").scrollIntoView({ block: "start", behavior: "smooth" }); } catch (e) { } }, 60); }
  }
  async function keepAwake(on) {
    try { if (on && navigator.wakeLock) wake = await navigator.wakeLock.request("screen"); else if (!on && wake) { wake.release(); wake = null; } } catch (e) { }
  }
  function startWalk() {
    if (!navigator.geolocation) { $("fmsg").innerHTML = '<div class="notice err">' + esc(T("no_gps")) + '</div>'; return; }
    setMode("walk"); keepAwake(true);
    watch = navigator.geolocation.watchPosition(function (pos) {
      var c = pos.coords, p = [r6(c.longitude), r6(c.latitude)], L = window.L; lastAcc = c.accuracy;
      me = L.circle([c.latitude, c.longitude], { radius: c.accuracy, color: "#2a7de1", weight: 1, fillOpacity: .12 });
      if (c.accuracy > 25) { $("fmsg").innerHTML = '<div class="notice">' + esc(T("weak", { m: Math.round(c.accuracy) })) + '</div>'; draw(); return; }
      // velocità: dal GPS se c'è, altrimenti dalla distanza dall'ultima lettura
      var now = Date.now(), v = (c.speed != null && !isNaN(c.speed)) ? c.speed : (lastFix ? dist(lastFix.p, p) / Math.max(.5, (now - lastFix.t) / 1000) : 0);
      lastFix = { p: p, t: now };
      $("fmsg").innerHTML = v > 1.8 ? '<div class="notice">' + esc(T("fast")) + '</div>' : "";
      if (!pts.length || dist(pts[pts.length - 1], p) >= Math.max(4, c.accuracy / 2)) pts.push(p);
      if (pts.length === 1) map.setView([c.latitude, c.longitude], 18);
      else map.panTo([c.latitude, c.longitude], { animate: true });
      draw();
    }, function (err) {
      // sotto gli alberi il segnale va e viene: si continua; ci si ferma solo se l'accesso alla posizione è negato
      if (err && err.code === 1) { stopWalk(); setMode(null); $("fmsg").innerHTML = '<div class="notice err">' + esc(T("no_gps")) + '</div>'; return; }
      $("fmsg").innerHTML = '<div class="notice">' + esc(T("wait_gps")) + '</div>';
    },
    { enableHighAccuracy: true, maximumAge: 0, timeout: 30000 });
    stat();
  }
  function stopWalk() { if (watch != null) { navigator.geolocation.clearWatch(watch); watch = null; } keepAwake(false); }
  function here() {
    // media pesata delle letture GPS per ~20 s (o meno, se 8 letture sono già precise): sotto gli alberi una sola lettura sbaglia di 10-20 m
    if (!navigator.geolocation) { $("fmsg").innerHTML = '<div class="notice err">' + esc(T("no_gps")) + '</div>'; return; }
    $("fmsg").innerHTML = '<div class="notice">' + esc(T("wait_gps")) + '</div>';
    var reads = [], t0 = Date.now(), SECS = 20, tick, w, ended = false;
    function done() {
      if (ended) return; ended = true;
      clearInterval(tick); navigator.geolocation.clearWatch(w);
      if (!reads.length) { $("fmsg").innerHTML = '<div class="notice err">' + esc(T("no_gps")) + '</div>'; return; }
      var sw = 0, sx = 0, sy = 0, best = 1e9;
      reads.forEach(function (r) { var k = 1 / Math.max(1, r.a * r.a); sw += k; sx += r.x * k; sy += r.y * k; best = Math.min(best, r.a); });
      var lon = r6(sx / sw), lat = r6(sy / sw), acc = Math.max(1, best / Math.sqrt(reads.length));
      mode = "point"; pts = [[lon, lat]]; lastAcc = acc;
      $("fmsg").innerHTML = '<div class="notice">' + esc(T("acc", { m: Math.round(acc) }) + " · " + T("point_big")) + '</div>';
      map.setView([lat, lon], 17); live.clearLayers(); window.L.circleMarker([lat, lon], { radius: 8, color: "#fff", weight: 2, fillColor: "#1E6A48", fillOpacity: 1 }).addTo(live);
      askSave();
    }
    w = navigator.geolocation.watchPosition(function (pos) {
      var c = pos.coords; if (c.accuracy > 30) return;
      reads.push({ x: c.longitude, y: c.latitude, a: c.accuracy });
      if (reads.length >= 8 && reads.filter(function (r) { return r.a <= 6; }).length >= 8) done();
    }, function (err) { if (err && err.code === 1) { clearInterval(tick); navigator.geolocation.clearWatch(w); $("fmsg").innerHTML = '<div class="notice err">' + esc(T("no_gps")) + '</div>'; } },
    { enableHighAccuracy: true, maximumAge: 0, timeout: 30000 });
    tick = setInterval(function () {
      var left = SECS - Math.floor((Date.now() - t0) / 1000);
      if (left <= 0) return done();
      $("fmsg").innerHTML = '<div class="notice">' + esc(T("avg", { s: left })) + '</div>';
    }, 1000);
  }
  function finish() {
    if (pts.length < 3) { $("fmsg").innerHTML = '<div class="notice err">' + esc(T("few")) + '</div>'; return; }
    stopWalk(); askSave();
  }
  function askSave() {
    $("fctl").classList.add("hide"); $("fsave").classList.remove("hide");
    $("fName").value = "Plot " + (plots.length + 1); $("fCountry").value = defaultCountry; $("fName").focus(); $("fName").select();
  }
  function addPlot() {
    var name = $("fName").value.trim() || ("Plot " + (plots.length + 1)), cc = $("fCountry").value.trim().toUpperCase().slice(0, 2), feat;
    if (mode === "point") feat = { type: "Feature", properties: { ProductionPlace: name }, geometry: { type: "Point", coordinates: pts[0] } };
    else feat = { type: "Feature", properties: { ProductionPlace: name }, geometry: { type: "Polygon", coordinates: [pts.concat([pts[0]])] } };
    if (cc) feat.properties.ProducerCountry = cc;
    var v = window.GPV.validate({ type: "FeatureCollection", features: [feat] }, 0, []);
    var errs = v.issues.filter(function (x) { return x.sev === "error" && !x.fixed; });
    if (errs.length) { $("fmsg").innerHTML = '<div class="notice err">' + errs.map(function (x) { return esc(window.GPField.msg ? window.GPField.msg(x.code, x.p) : x.code); }).join("<br>") + '</div>'; return; }
    var f = v.fc.features[0], g = f.geometry, p;
    if (g.type === "Point") p = { ref: name, country: cc, lat: g.coordinates[1], lng: g.coordinates[0], area_ha: null, geometry: null };
    else { var ring = g.coordinates[0], x = 0, y = 0, n = ring.length - 1; for (var i = 0; i < n; i++) { x += ring[i][0]; y += ring[i][1]; }
      p = { ref: name, country: cc, lat: r6(y / n), lng: r6(x / n), area_ha: +areaHa(ring.slice(0, -1)).toFixed(2), geometry: g }; }
    var self = p.geometry ? plots.filter(function (o) { return overlaps(p, o); }).map(function (o) { return o.ref; }) : [];
    p.at = new Date().toISOString(); plots.push(p); defaultCountry = cc; save(); drawSaved();
    $("fsave").classList.add("hide"); setMode(null);
    var msg = '<div class="notice ok">' + esc(T("added", { s: name })) + '</div>';
    self.forEach(function (r) { msg += '<div class="notice">' + esc(T("ov_self", { s: r })) + '</div>'; });
    $("fmsg").innerHTML = msg;
    previewPlot(p);
  }
  // ---------- sovrapposizioni tra gli appezzamenti del telefono (vertice dentro l'altro poligono o lati che si incrociano) ----------
  function inRing(pt, ring) {
    var x = pt[0], y = pt[1], ins = false;
    for (var i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      var xi = ring[i][0], yi = ring[i][1], xj = ring[j][0], yj = ring[j][1];
      if (((yi > y) !== (yj > y)) && (x < (xj - xi) * (y - yi) / ((yj - yi) || 1e-12) + xi)) ins = !ins;
    }
    return ins;
  }
  function cross(a, b, c, d) {
    function o(p, q, r) { return Math.sign((q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])); }
    return o(a, b, c) * o(a, b, d) < 0 && o(c, d, a) * o(c, d, b) < 0;
  }
  function overlaps(a, b) {
    if (!a.geometry) return false;
    var A = a.geometry.coordinates[0];
    if (!b.geometry) return inRing([b.lng, b.lat], A);
    var B = b.geometry.coordinates[0];
    if (A.some(function (p) { return inRing(p, B); }) || B.some(function (p) { return inRing(p, A); })) return true;
    for (var i = 0; i < A.length - 1; i++) for (var j = 0; j < B.length - 1; j++) if (cross(A[i], A[i + 1], B[j], B[j + 1])) return true;
    return false;
  }
  // ---------- anteprima satellitare (solo con rete; registrata e visibile al cliente) ----------
  function previewPlot(p) {
    if (!token || !navigator.onLine) return;
    var box = document.createElement("div"); box.className = "notice"; box.textContent = T("pv_wait"); $("fmsg").appendChild(box);
    var body = { ref: p.ref, country: p.country, lang: GP.lang };
    if (p.geometry) body.geometry = p.geometry; else { body.lat = p.lat; body.lng = p.lng; }
    GP.api("/public/data-requests/" + encodeURIComponent(token) + "/preview", { method: "POST", body: body, retry: false }).then(function (d) {
      var v = d.verdict, k = v === "OK" ? "pv_ok" : v === "OK_NO_FOREST_2020" ? "pv_nf" : v === "A_RISCHIO" ? "pv_risk" : "pv_na";
      p.pv = v === "OK" ? "ok" : v === "OK_NO_FOREST_2020" ? "nf" : v === "A_RISCHIO" ? "risk" : "na"; save();
      var h = esc(T(k));
      if (d.overlap && d.overlap.plots) h += '<br>' + esc(T("ov_reg", { p: Math.round(d.overlap.max_pct) }));
      h += '<br><span class="faint">' + esc(T("pv_note")) + '</span>';
      box.className = "notice" + (p.pv === "risk" || (d.overlap && d.overlap.plots) ? " err" : p.pv === "na" ? "" : " ok"); box.innerHTML = h;
    }).catch(function () { box.textContent = T("pv_na"); });
  }
  function renderList() {
    var ul = $("flist"); if (!ul) return;
    $("flistH").classList.toggle("hide", !plots.length);
    ul.innerHTML = plots.map(function (p, i) {
      return '<li><b>' + esc(p.ref) + '</b> <span class="faint">' + (p.geometry ? esc(T("area", { a: p.area_ha })) : esc(p.lat + ", " + p.lng)) + (p.country ? " · " + esc(p.country) : "") +
        (p.pv ? ' · <span class="pv pv-' + p.pv + '">' + esc(T("st_" + p.pv)) + '</span>' : "") +
        '</span> <button type="button" class="btn sm ghost" data-i="' + i + '">' + esc(T("remove")) + '</button></li>';
    }).join("");
    ul.querySelectorAll("button").forEach(function (b) { b.onclick = function () { plots.splice(+b.getAttribute("data-i"), 1); save(); drawSaved(); }; });
  }

  // ---------- installazione e rete ----------
  var deferred = null;
  window.addEventListener("beforeinstallprompt", function (e) { e.preventDefault(); deferred = e; $("fInstall").classList.remove("hide"); });
  function netState() { $("fnet").classList.toggle("hide", navigator.onLine); $("fnet").textContent = T("offline"); }
  window.addEventListener("online", netState); window.addEventListener("offline", netState);

  function labels() {
    document.querySelectorAll("[data-f]").forEach(function (el) { el.textContent = T(el.getAttribute("data-f")); });
    document.querySelectorAll("[data-fp]").forEach(function (el) { el.setAttribute("placeholder", T(el.getAttribute("data-fp"))); });
    var ios = /iphone|ipad|ipod/i.test(navigator.userAgent) && !window.navigator.standalone;
    $("fIos").classList.toggle("hide", !ios); $("fIos").textContent = T("ios");
    renderList(); netState(); if (mode) stat();
  }
  F.labels = labels;
  F.T = T;

  $("fWalk").onclick = function () { loadLeaflet().then(function () { showMap(); startWalk(); }); };
  $("fTap").onclick = function () { loadLeaflet().then(function () { showMap(); setMode("tap"); }); };
  $("fHere").onclick = function () { loadLeaflet().then(function () { showMap(); here(); }); };
  $("fUndo").onclick = function () { pts.pop(); draw(); };
  $("fFinish").onclick = finish;
  $("fCancel").onclick = function () { stopWalk(); setMode(null); };
  $("fAdd").onclick = addPlot;
  $("fNo").onclick = function () { setMode(null); };
  $("fInstall").onclick = function () { if (deferred) { deferred.prompt(); deferred = null; $("fInstall").classList.add("hide"); } };
  labels();
  // la mappa si apre subito se ci sono già appezzamenti salvati o se lo schermo è largo
  if (plots.length || window.matchMedia("(min-width: 700px)").matches) loadLeaflet().then(initMap).catch(function () { });
  else { $("fmap").classList.add("idle"); }
})();
