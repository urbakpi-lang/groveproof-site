/* EUDRzy — verifica rapida nella home.
   Il file (GeoJSON, KML, CSV, Excel) o le coordinate incollate vengono letti e corretti nel browser
   con il validatore TRACES (geojson-tool.js); poi gli appezzamenti senza errori vanno al motore
   (/quick/check). Senza account: 5 file ogni 30 giorni, fino a 25 appezzamenti per file.
   Per ogni appezzamento: immagine Sentinel-2 del 2020 e di oggi con un cursore (/quick/imagery).
   Sotto la testata: tabella completa, GeoJSON corretto per TRACES, CSV e report PDF con QR. */
(function () {
  var GP = window.GP, $ = function (i) { return document.getElementById(i); }, esc = GP.esc;
  var S = {
    en: {
      title: "Check your plots now", sub: "Drop a file here or paste coordinates. Results in about a minute.",
      choose: "Choose file", paste: "Paste coordinates", example: "Try an example",
      formats: "GeoJSON, KML, CSV or Excel. The file is read in your browser; only the plots go to the satellite check.",
      com: "Product", coffee: "Coffee", cocoa: "Cocoa", wood: "Wood",
      q_left: "%n of %t free checks left without an account", q_none: "No free checks left", q_user: "Signed in: unlimited checks",
      q_more: "More with a free account", drop: "Drop the file to check it",
      p_h: "Paste coordinates", p_help: "One plot per line: name (optional), latitude, longitude. Or paste GeoJSON.",
      p_ph: "Finca La Esperanza, 4.531234, -75.681234\nSidama 07; 6,733300; 38,416700", p_go: "Check", cancel: "Cancel",
      s_read: "Reading the file", s_read_ok: "%n plot(s) read · %f fixed automatically · %e with errors",
      s_sat: "Satellite check (2020 baseline and forest loss since)", s_wake: "The server is starting up, this can take up to a minute…",
      prog: "%d of %t plots checked", prog0: "Starting the satellite check…", busy: "Check in progress", 
      s_sat_ok: "Done", res_h: "Results", res_all: "Full table and downloads", res_new: "Check another file",
      res_more: "+%n more in the table", see: "2020 vs today",
      err_file: "The file could not be read:", err_none: "No plot with valid coordinates was found.",
      err_net: "The satellite check is not responding. Please try again in a minute.",
      err_cap: "Without an account you can check up to %m plots per file. This file has %n.", cap_first: "Check the first %m",
      quota_h: "You have used your %t free checks", quota_p: "Create a free account to keep checking: no payment data, no subscription.",
      quota_btn: "Create a free account", quota_when: "Or wait: a check is freed 30 days after it was used.",
      signup: "Create a free account",
      t_h: "All plots", t_plot: "Plot", t_country: "Country", t_area: "Area (ha)", t_type: "Geometry", t_file: "File check", t_sat: "Satellite",
      t_point: "point", t_poly: "polygon", f_ok: "OK", f_fixed: "%n fixed", f_err: "error", f_skip: "not checked (file error)",
      sum_ok: "no loss detected", sum_risk: "at risk", sum_miss: "data needed", sum_err: "file errors",
      dl_geo: "GeoJSON for TRACES (corrected)", dl_geo_part: "GeoJSON for TRACES (%n plots without errors)", dl_csv: "Results as CSV",
      dl_pdf: "PDF report with QR code", pdf_wait: "Creating the report…", pdf_ok: "Report created:", pdf_page: "open the page", pdf_err: "The report could not be created. Please try again.",
      geo_note: "Fixed: closed polygons, swapped coordinates, ISO2 country codes, 6 decimals, property names. Files with errors: see the File check column or open them in the",
      validator: "GeoJSON validator",
      cmp_h: "Satellite images of the plot", cmp_load: "Looking for cloud-free Sentinel-2 images…", cmp_before: "2020", cmp_after: "Today",
      cmp_none_b: "No cloud-free image from 2020 found for this plot.", cmp_none_a: "No recent cloud-free image found.",
      cmp_err: "The images could not be loaded. Please try again.", cmp_tip: "Drag the slider to compare. Yellow line: plot boundary (or centre for points).",
      cmp_slider: "Compare 2020 and today", close: "Close",
      cmp_note: "Sentinel-2, 10 m per pixel: good for clearings, not for single trees. The result above uses the official forest maps, not these images.",
      disc: "Automated satellite screening to support due diligence. Not a certificate and not legal advice."
    },
    de: {
      title: "Prüfen Sie Ihre Grundstücke jetzt", sub: "Datei hier ablegen oder Koordinaten einfügen. Ergebnis in etwa einer Minute.",
      choose: "Datei wählen", paste: "Koordinaten einfügen", example: "Beispiel ausprobieren",
      formats: "GeoJSON, KML, CSV oder Excel. Die Datei wird in Ihrem Browser gelesen; nur die Grundstücke gehen zur Satellitenprüfung.",
      com: "Rohstoff", coffee: "Kaffee", cocoa: "Kakao", wood: "Holz",
      q_left: "Noch %n von %t kostenlosen Prüfungen ohne Konto", q_none: "Keine kostenlosen Prüfungen mehr", q_user: "Angemeldet: unbegrenzte Prüfungen",
      q_more: "Mehr mit einem kostenlosen Konto", drop: "Datei ablegen, um sie zu prüfen",
      p_h: "Koordinaten einfügen", p_help: "Ein Grundstück pro Zeile: Name (optional), Breitengrad, Längengrad. Oder GeoJSON einfügen.",
      p_ph: "Finca La Esperanza, 4.531234, -75.681234\nSidama 07; 6,733300; 38,416700", p_go: "Prüfen", cancel: "Abbrechen",
      s_read: "Datei wird gelesen", s_read_ok: "%n Grundstück(e) gelesen · %f automatisch korrigiert · %e mit Fehlern",
      s_sat: "Satellitenprüfung (Stand 2020 und Waldverlust seitdem)", s_wake: "Der Server startet, das kann bis zu einer Minute dauern…",
      prog: "%d von %t Grundstücken geprüft", prog0: "Satellitenprüfung startet…", busy: "Prüfung läuft", 
      s_sat_ok: "Fertig", res_h: "Ergebnis", res_all: "Ganze Tabelle und Downloads", res_new: "Weitere Datei prüfen",
      res_more: "+%n weitere in der Tabelle", see: "2020 vs. heute",
      err_file: "Die Datei konnte nicht gelesen werden:", err_none: "Kein Grundstück mit gültigen Koordinaten gefunden.",
      err_net: "Die Satellitenprüfung antwortet nicht. Bitte in einer Minute erneut versuchen.",
      err_cap: "Ohne Konto können Sie bis zu %m Grundstücke pro Datei prüfen. Diese Datei hat %n.", cap_first: "Die ersten %m prüfen",
      quota_h: "Sie haben Ihre %t kostenlosen Prüfungen genutzt", quota_p: "Mit einem kostenlosen Konto prüfen Sie weiter: keine Zahlungsdaten, kein Abo.",
      quota_btn: "Kostenloses Konto anlegen", quota_when: "Oder warten: eine Prüfung wird 30 Tage nach der Nutzung wieder frei.",
      signup: "Kostenloses Konto anlegen",
      t_h: "Alle Grundstücke", t_plot: "Grundstück", t_country: "Land", t_area: "Fläche (ha)", t_type: "Geometrie", t_file: "Dateiprüfung", t_sat: "Satellit",
      t_point: "Punkt", t_poly: "Polygon", f_ok: "OK", f_fixed: "%n korrigiert", f_err: "Fehler", f_skip: "nicht geprüft (Dateifehler)",
      sum_ok: "kein Verlust erkannt", sum_risk: "Risiko", sum_miss: "Daten fehlen", sum_err: "Dateifehler",
      dl_geo: "GeoJSON für TRACES (korrigiert)", dl_geo_part: "GeoJSON für TRACES (%n Grundstücke ohne Fehler)", dl_csv: "Ergebnis als CSV",
      dl_pdf: "PDF-Bericht mit QR-Code", pdf_wait: "Bericht wird erstellt…", pdf_ok: "Bericht erstellt:", pdf_page: "Seite öffnen", pdf_err: "Der Bericht konnte nicht erstellt werden. Bitte erneut versuchen.",
      geo_note: "Korrigiert: geschlossene Polygone, vertauschte Koordinaten, ISO2-Ländercodes, 6 Nachkommastellen, Eigenschaftsnamen. Dateien mit Fehlern: siehe Spalte Dateiprüfung oder öffnen Sie sie in der",
      validator: "GeoJSON-Prüfung",
      cmp_h: "Satellitenbilder des Grundstücks", cmp_load: "Suche wolkenfreie Sentinel-2-Bilder…", cmp_before: "2020", cmp_after: "Heute",
      cmp_none_b: "Kein wolkenfreies Bild von 2020 für dieses Grundstück gefunden.", cmp_none_a: "Kein aktuelles wolkenfreies Bild gefunden.",
      cmp_err: "Die Bilder konnten nicht geladen werden. Bitte erneut versuchen.", cmp_tip: "Schieberegler ziehen zum Vergleichen. Gelbe Linie: Grundstücksgrenze (bei Punkten die Mitte).",
      cmp_slider: "2020 und heute vergleichen", close: "Schließen",
      cmp_note: "Sentinel-2, 10 m pro Pixel: gut für Rodungen, nicht für einzelne Bäume. Das Ergebnis oben beruht auf den amtlichen Waldkarten, nicht auf diesen Bildern.",
      disc: "Automatisches Satelliten-Screening zur Unterstützung der Sorgfaltspflicht. Kein Zertifikat und keine Rechtsberatung."
    },
    it: {
      title: "Verifica subito i tuoi appezzamenti", sub: "Trascina qui un file o incolla le coordinate. Il risultato arriva in circa un minuto.",
      choose: "Scegli un file", paste: "Incolla coordinate", example: "Prova con un esempio",
      formats: "GeoJSON, KML, CSV o Excel. Il file viene letto nel tuo browser; solo gli appezzamenti vanno alla verifica satellitare.",
      com: "Materia prima", coffee: "Caffè", cocoa: "Cacao", wood: "Legno",
      q_left: "Ti restano %n verifiche gratuite su %t senza account", q_none: "Verifiche gratuite esaurite", q_user: "Accesso effettuato: verifiche illimitate",
      q_more: "Di più con un account gratuito", drop: "Rilascia il file per verificarlo",
      p_h: "Incolla coordinate", p_help: "Un appezzamento per riga: nome (facoltativo), latitudine, longitudine. Oppure incolla un GeoJSON.",
      p_ph: "Finca La Esperanza, 4.531234, -75.681234\nSidama 07; 6,733300; 38,416700", p_go: "Verifica", cancel: "Annulla",
      s_read: "Lettura del file", s_read_ok: "%n appezzamento/i letti · %f corretti in automatico · %e con errori",
      s_sat: "Verifica satellitare (situazione 2020 e perdita di foresta da allora)", s_wake: "Il server si sta avviando, può servire fino a un minuto…",
      prog: "%d di %t appezzamenti verificati", prog0: "Avvio della verifica satellitare…", busy: "Verifica in corso", 
      s_sat_ok: "Fatto", res_h: "Risultati", res_all: "Tabella completa e download", res_new: "Verifica un altro file",
      res_more: "+%n altri nella tabella", see: "2020 e oggi",
      err_file: "Il file non si può leggere:", err_none: "Nessun appezzamento con coordinate valide.",
      err_net: "La verifica satellitare non risponde. Riprova tra un minuto.",
      err_cap: "Senza account puoi verificare fino a %m appezzamenti per file. Questo file ne ha %n.", cap_first: "Verifica i primi %m",
      quota_h: "Hai usato le tue %t verifiche gratuite", quota_p: "Crea un account gratuito per continuare: nessun dato di pagamento, nessun abbonamento.",
      quota_btn: "Crea un account gratuito", quota_when: "Oppure aspetta: ogni verifica torna disponibile 30 giorni dopo l'uso.",
      signup: "Crea un account gratuito",
      t_h: "Tutti gli appezzamenti", t_plot: "Appezzamento", t_country: "Paese", t_area: "Superficie (ha)", t_type: "Geometria", t_file: "Controllo file", t_sat: "Satellite",
      t_point: "punto", t_poly: "poligono", f_ok: "OK", f_fixed: "%n corretti", f_err: "errore", f_skip: "non verificato (errore nel file)",
      sum_ok: "nessuna perdita rilevata", sum_risk: "a rischio", sum_miss: "dati mancanti", sum_err: "errori nel file",
      dl_geo: "GeoJSON per TRACES (corretto)", dl_geo_part: "GeoJSON per TRACES (%n appezzamenti senza errori)", dl_csv: "Risultati in CSV",
      dl_pdf: "Report PDF con codice QR", pdf_wait: "Creo il report…", pdf_ok: "Report creato:", pdf_page: "apri la pagina", pdf_err: "Non è stato possibile creare il report. Riprova.",
      geo_note: "Corretti: poligoni chiusi, coordinate invertite, codici paese ISO2, 6 decimali, nomi delle proprietà. Per i file con errori guarda la colonna Controllo file o aprili nel",
      validator: "validatore GeoJSON",
      cmp_h: "Immagini satellitari dell'appezzamento", cmp_load: "Cerco immagini Sentinel-2 senza nuvole…", cmp_before: "2020", cmp_after: "Oggi",
      cmp_none_b: "Nessuna immagine del 2020 senza nuvole per questo appezzamento.", cmp_none_a: "Nessuna immagine recente senza nuvole.",
      cmp_err: "Non è stato possibile caricare le immagini. Riprova.", cmp_tip: "Trascina il cursore per confrontare. Linea gialla: confine dell'appezzamento (per i punti, il centro).",
      cmp_slider: "Confronta 2020 e oggi", close: "Chiudi",
      cmp_note: "Sentinel-2, 10 m per pixel: utile per vedere disboscamenti, non singoli alberi. Il risultato sopra si basa sulle mappe forestali ufficiali, non su queste immagini.",
      disc: "Screening satellitare automatico a supporto della dovuta diligenza. Non è un certificato né una consulenza legale."
    },
    fr: {
      title: "Vérifiez vos parcelles maintenant", sub: "Déposez un fichier ici ou collez des coordonnées. Résultat en une minute environ.",
      choose: "Choisir un fichier", paste: "Coller des coordonnées", example: "Essayer un exemple",
      formats: "GeoJSON, KML, CSV ou Excel. Le fichier est lu dans votre navigateur ; seules les parcelles partent à la vérification satellite.",
      com: "Produit", coffee: "Café", cocoa: "Cacao", wood: "Bois",
      q_left: "Encore %n vérifications gratuites sur %t sans compte", q_none: "Plus de vérifications gratuites", q_user: "Connecté : vérifications illimitées",
      q_more: "Plus avec un compte gratuit", drop: "Déposez le fichier pour le vérifier",
      p_h: "Coller des coordonnées", p_help: "Une parcelle par ligne : nom (facultatif), latitude, longitude. Ou collez du GeoJSON.",
      p_ph: "Finca La Esperanza, 4.531234, -75.681234\nSidama 07; 6,733300; 38,416700", p_go: "Vérifier", cancel: "Annuler",
      s_read: "Lecture du fichier", s_read_ok: "%n parcelle(s) lue(s) · %f corrigée(s) automatiquement · %e avec erreurs",
      s_sat: "Vérification satellite (situation 2020 et perte de forêt depuis)", s_wake: "Le serveur démarre, cela peut prendre jusqu'à une minute…",
      prog: "%d parcelles vérifiées sur %t", prog0: "Démarrage de la vérification satellite…", busy: "Vérification en cours", 
      s_sat_ok: "Terminé", res_h: "Résultats", res_all: "Tableau complet et téléchargements", res_new: "Vérifier un autre fichier",
      res_more: "+%n autres dans le tableau", see: "2020 et aujourd'hui",
      err_file: "Le fichier n'a pas pu être lu :", err_none: "Aucune parcelle avec des coordonnées valides.",
      err_net: "La vérification satellite ne répond pas. Réessayez dans une minute.",
      err_cap: "Sans compte, vous pouvez vérifier jusqu'à %m parcelles par fichier. Ce fichier en a %n.", cap_first: "Vérifier les %m premières",
      quota_h: "Vous avez utilisé vos %t vérifications gratuites", quota_p: "Créez un compte gratuit pour continuer : sans données de paiement, sans abonnement.",
      quota_btn: "Créer un compte gratuit", quota_when: "Ou attendez : une vérification se libère 30 jours après son utilisation.",
      signup: "Créer un compte gratuit",
      t_h: "Toutes les parcelles", t_plot: "Parcelle", t_country: "Pays", t_area: "Surface (ha)", t_type: "Géométrie", t_file: "Contrôle du fichier", t_sat: "Satellite",
      t_point: "point", t_poly: "polygone", f_ok: "OK", f_fixed: "%n corrigé(s)", f_err: "erreur", f_skip: "non vérifiée (erreur de fichier)",
      sum_ok: "aucune perte détectée", sum_risk: "à risque", sum_miss: "données manquantes", sum_err: "erreurs de fichier",
      dl_geo: "GeoJSON pour TRACES (corrigé)", dl_geo_part: "GeoJSON pour TRACES (%n parcelles sans erreur)", dl_csv: "Résultats en CSV",
      dl_pdf: "Rapport PDF avec code QR", pdf_wait: "Création du rapport…", pdf_ok: "Rapport créé :", pdf_page: "ouvrir la page", pdf_err: "Le rapport n'a pas pu être créé. Réessayez.",
      geo_note: "Corrigé : polygones fermés, coordonnées inversées, codes pays ISO2, 6 décimales, noms des propriétés. Fichiers avec erreurs : voir la colonne Contrôle du fichier ou ouvrez-les dans le",
      validator: "validateur GeoJSON",
      cmp_h: "Images satellite de la parcelle", cmp_load: "Recherche d'images Sentinel-2 sans nuages…", cmp_before: "2020", cmp_after: "Aujourd'hui",
      cmp_none_b: "Aucune image de 2020 sans nuages pour cette parcelle.", cmp_none_a: "Aucune image récente sans nuages.",
      cmp_err: "Les images n'ont pas pu être chargées. Réessayez.", cmp_tip: "Faites glisser le curseur pour comparer. Ligne jaune : limite de la parcelle (centre pour les points).",
      cmp_slider: "Comparer 2020 et aujourd'hui", close: "Fermer",
      cmp_note: "Sentinel-2, 10 m par pixel : utile pour voir les défrichements, pas les arbres isolés. Le résultat ci-dessus repose sur les cartes forestières officielles, pas sur ces images.",
      disc: "Analyse satellite automatique à l'appui de la diligence raisonnée. Ni certificat ni conseil juridique."
    },
    es: {
      title: "Compruebe sus parcelas ahora", sub: "Suelte aquí un archivo o pegue coordenadas. Resultado en un minuto aproximadamente.",
      choose: "Elegir archivo", paste: "Pegar coordenadas", example: "Probar un ejemplo",
      formats: "GeoJSON, KML, CSV o Excel. El archivo se lee en su navegador; solo las parcelas van a la verificación satelital.",
      com: "Producto", coffee: "Café", cocoa: "Cacao", wood: "Madera",
      q_left: "Le quedan %n de %t verificaciones gratuitas sin cuenta", q_none: "Sin verificaciones gratuitas", q_user: "Sesión iniciada: verificaciones ilimitadas",
      q_more: "Más con una cuenta gratuita", drop: "Suelte el archivo para verificarlo",
      p_h: "Pegar coordenadas", p_help: "Una parcela por línea: nombre (opcional), latitud, longitud. O pegue GeoJSON.",
      p_ph: "Finca La Esperanza, 4.531234, -75.681234\nSidama 07; 6,733300; 38,416700", p_go: "Verificar", cancel: "Cancelar",
      s_read: "Lectura del archivo", s_read_ok: "%n parcela(s) leída(s) · %f corregida(s) automáticamente · %e con errores",
      s_sat: "Verificación satelital (situación 2020 y pérdida de bosque desde entonces)", s_wake: "El servidor se está iniciando, puede tardar hasta un minuto…",
      prog: "%d de %t parcelas verificadas", prog0: "Iniciando la verificación satelital…", busy: "Verificación en curso", 
      s_sat_ok: "Hecho", res_h: "Resultados", res_all: "Tabla completa y descargas", res_new: "Verificar otro archivo",
      res_more: "+%n más en la tabla", see: "2020 y hoy",
      err_file: "No se pudo leer el archivo:", err_none: "No se encontró ninguna parcela con coordenadas válidas.",
      err_net: "La verificación satelital no responde. Inténtelo de nuevo en un minuto.",
      err_cap: "Sin cuenta puede verificar hasta %m parcelas por archivo. Este archivo tiene %n.", cap_first: "Verificar las primeras %m",
      quota_h: "Ha usado sus %t verificaciones gratuitas", quota_p: "Cree una cuenta gratuita para seguir: sin datos de pago, sin suscripción.",
      quota_btn: "Crear una cuenta gratuita", quota_when: "O espere: cada verificación se libera 30 días después de usarla.",
      signup: "Crear una cuenta gratuita",
      t_h: "Todas las parcelas", t_plot: "Parcela", t_country: "País", t_area: "Superficie (ha)", t_type: "Geometría", t_file: "Control del archivo", t_sat: "Satélite",
      t_point: "punto", t_poly: "polígono", f_ok: "OK", f_fixed: "%n corregido(s)", f_err: "error", f_skip: "no verificada (error de archivo)",
      sum_ok: "sin pérdida detectada", sum_risk: "en riesgo", sum_miss: "faltan datos", sum_err: "errores de archivo",
      dl_geo: "GeoJSON para TRACES (corregido)", dl_geo_part: "GeoJSON para TRACES (%n parcelas sin errores)", dl_csv: "Resultados en CSV",
      dl_pdf: "Informe PDF con código QR", pdf_wait: "Creando el informe…", pdf_ok: "Informe creado:", pdf_page: "abrir la página", pdf_err: "No se pudo crear el informe. Inténtelo de nuevo.",
      geo_note: "Corregido: polígonos cerrados, coordenadas invertidas, códigos de país ISO2, 6 decimales, nombres de propiedades. Archivos con errores: vea la columna Control del archivo o ábralos en el",
      validator: "validador GeoJSON",
      cmp_h: "Imágenes satelitales de la parcela", cmp_load: "Buscando imágenes Sentinel-2 sin nubes…", cmp_before: "2020", cmp_after: "Hoy",
      cmp_none_b: "No hay imagen de 2020 sin nubes para esta parcela.", cmp_none_a: "No hay imagen reciente sin nubes.",
      cmp_err: "No se pudieron cargar las imágenes. Inténtelo de nuevo.", cmp_tip: "Arrastre el control para comparar. Línea amarilla: límite de la parcela (centro para los puntos).",
      cmp_slider: "Comparar 2020 y hoy", close: "Cerrar",
      cmp_note: "Sentinel-2, 10 m por píxel: sirve para ver desmontes, no árboles sueltos. El resultado de arriba se basa en los mapas forestales oficiales, no en estas imágenes.",
      disc: "Análisis satelital automático para apoyar la diligencia debida. No es un certificado ni asesoramiento jurídico."
    },
    pl: {
      title: "Sprawdź swoje działki teraz", sub: "Upuść tu plik lub wklej współrzędne. Wynik po około minucie.",
      choose: "Wybierz plik", paste: "Wklej współrzędne", example: "Wypróbuj przykład",
      formats: "GeoJSON, KML, CSV lub Excel. Plik jest czytany w przeglądarce; do weryfikacji satelitarnej trafiają tylko działki.",
      com: "Surowiec", coffee: "Kawa", cocoa: "Kakao", wood: "Drewno",
      q_left: "Pozostało %n z %t bezpłatnych weryfikacji bez konta", q_none: "Brak bezpłatnych weryfikacji", q_user: "Zalogowano: weryfikacje bez limitu",
      q_more: "Więcej z bezpłatnym kontem", drop: "Upuść plik, aby go sprawdzić",
      p_h: "Wklej współrzędne", p_help: "Jedna działka w wierszu: nazwa (opcjonalnie), szerokość, długość. Albo wklej GeoJSON.",
      p_ph: "Finca La Esperanza, 4.531234, -75.681234\nSidama 07; 6,733300; 38,416700", p_go: "Sprawdź", cancel: "Anuluj",
      s_read: "Odczyt pliku", s_read_ok: "Odczytano działki: %n · poprawiono automatycznie: %f · z błędami: %e",
      s_sat: "Weryfikacja satelitarna (stan z 2020 r. i utrata lasu od tego czasu)", s_wake: "Serwer się uruchamia, to może potrwać do minuty…",
      prog: "Sprawdzono %d z %t działek", prog0: "Uruchamianie weryfikacji satelitarnej…", busy: "Weryfikacja w toku", 
      s_sat_ok: "Gotowe", res_h: "Wyniki", res_all: "Pełna tabela i pliki do pobrania", res_new: "Sprawdź inny plik",
      res_more: "+%n w tabeli", see: "2020 i dziś",
      err_file: "Nie udało się odczytać pliku:", err_none: "Nie znaleziono działki z prawidłowymi współrzędnymi.",
      err_net: "Weryfikacja satelitarna nie odpowiada. Spróbuj ponownie za minutę.",
      err_cap: "Bez konta możesz sprawdzić do %m działek na plik. Ten plik ma %n.", cap_first: "Sprawdź pierwsze %m",
      quota_h: "Wykorzystano %t bezpłatnych weryfikacji", quota_p: "Załóż bezpłatne konto, aby kontynuować: bez danych płatniczych i abonamentu.",
      quota_btn: "Załóż bezpłatne konto", quota_when: "Albo poczekaj: weryfikacja zwalnia się 30 dni po użyciu.",
      signup: "Załóż bezpłatne konto",
      t_h: "Wszystkie działki", t_plot: "Działka", t_country: "Kraj", t_area: "Powierzchnia (ha)", t_type: "Geometria", t_file: "Kontrola pliku", t_sat: "Satelita",
      t_point: "punkt", t_poly: "wielokąt", f_ok: "OK", f_fixed: "poprawiono: %n", f_err: "błąd", f_skip: "niesprawdzona (błąd pliku)",
      sum_ok: "brak utraty lasu", sum_risk: "ryzyko", sum_miss: "brak danych", sum_err: "błędy pliku",
      dl_geo: "GeoJSON dla TRACES (poprawiony)", dl_geo_part: "GeoJSON dla TRACES (działki bez błędów: %n)", dl_csv: "Wyniki w CSV",
      dl_pdf: "Raport PDF z kodem QR", pdf_wait: "Tworzenie raportu…", pdf_ok: "Raport utworzony:", pdf_page: "otwórz stronę", pdf_err: "Nie udało się utworzyć raportu. Spróbuj ponownie.",
      geo_note: "Poprawiono: zamknięte wielokąty, zamienione współrzędne, kody krajów ISO2, 6 miejsc po przecinku, nazwy właściwości. Pliki z błędami: zobacz kolumnę Kontrola pliku lub otwórz je w",
      validator: "walidatorze GeoJSON",
      cmp_h: "Zdjęcia satelitarne działki", cmp_load: "Szukam bezchmurnych zdjęć Sentinel-2…", cmp_before: "2020", cmp_after: "Dziś",
      cmp_none_b: "Brak bezchmurnego zdjęcia z 2020 r. dla tej działki.", cmp_none_a: "Brak aktualnego bezchmurnego zdjęcia.",
      cmp_err: "Nie udało się wczytać zdjęć. Spróbuj ponownie.", cmp_tip: "Przeciągnij suwak, aby porównać. Żółta linia: granica działki (dla punktów środek).",
      cmp_slider: "Porównaj 2020 i dziś", close: "Zamknij",
      cmp_note: "Sentinel-2, 10 m na piksel: widać wycinki, nie pojedyncze drzewa. Wynik powyżej opiera się na oficjalnych mapach lasów, nie na tych zdjęciach.",
      disc: "Automatyczna analiza satelitarna wspierająca należytą staranność. Nie jest certyfikatem ani poradą prawną."
    }
  };
  function T(k) { var d = S[GP.lang] || S.en; return d[k] != null ? d[k] : S.en[k]; }
  function F(k, o) { var s = T(k); Object.keys(o || {}).forEach(function (x) { s = s.split("%" + x).join(o[x]); }); return s; }
  function M(code, p) { var d = (window.GPVMSG || {})[GP.lang] || (window.GPVMSG || {}).en || {}; var s = d[code] || code; Object.keys(p || {}).forEach(function (x) { s = s.split("%" + x).join(p[x]); }); return s; }

  var card = $("qc"); if (!card) return;
  var st = { quota: null, commodity: "coffee", file: "", v: null, plots: [], results: [], example: false, isoReady: null };
  var EXAMPLE = { type: "FeatureCollection", features: [
    { type: "Feature", properties: { ProductionPlace: "Finca La Esperanza", ProducerCountry: "COL", Area: "12.5" },
      geometry: { type: "Polygon", coordinates: [[[-75.681234, 4.531234], [-75.678101, 4.53119], [-75.678055, 4.528012], [-75.681301, 4.528044]]] } },
    { type: "Feature", properties: { ProductionPlace: "Sidama 07", ProducerCountry: "ET", Area: 3 }, geometry: { type: "Point", coordinates: [38.4167, 6.7333] } },
    { type: "Feature", properties: { ProductionPlace: "Fazenda Boa Vista", ProducerCountry: "BR", Area: 24 },
      geometry: { type: "Polygon", coordinates: [[[-45.433, -21.552], [-45.421, -21.552], [-45.421, -21.54], [-45.433, -21.54], [-45.433, -21.552]]] } },
    { type: "Feature", properties: { ProductionPlace: "Copán 12", ProducerCountry: "HN", Area: 1.8 }, geometry: { type: "Point", coordinates: [-88.778912, 14.762451] } }
  ] };

  // ---------- interfaccia ----------
  function panel(name) { ["qcIdle", "qcPaste", "qcWork", "qcRes", "qcQuota"].forEach(function (p) { $(p).classList.toggle("hide", p !== name); }); }
  function quotaLine() {
    var q = st.quota, el = $("qcQuota1"); if (!el) return;
    if (!q) { el.innerHTML = ""; return; }
    if (q.logged_in) { el.innerHTML = '<span class="qdot on"></span>' + esc(T("q_user")); return; }
    var dots = ""; for (var i = 0; i < q.limit; i++) dots += '<span class="qdot' + (i < q.left ? " on" : "") + '"></span>';
    el.innerHTML = '<span class="qdots" aria-hidden="true">' + dots + '</span>' + esc(q.left > 0 ? F("q_left", { n: q.left, t: q.limit }) : T("q_none")) +
      ' <a href="/app.html">' + esc(T("q_more")) + '</a>';
  }
  function labels() {
    card.querySelectorAll("[data-q]").forEach(function (el) { el.textContent = T(el.getAttribute("data-q")); });
    card.querySelectorAll("[data-qp]").forEach(function (el) { el.setAttribute("placeholder", T(el.getAttribute("data-qp"))); });
    $("qcCmp") && $("qcCmp").querySelectorAll("[data-q]").forEach(function (el) { el.textContent = T(el.getAttribute("data-q")); });
    $("qres") && $("qres").querySelectorAll("[data-q]").forEach(function (el) { el.textContent = T(el.getAttribute("data-q")); });
    $("qcSlider") && $("qcSlider").setAttribute("aria-label", T("cmp_slider"));
    quotaLine(); if (st.results.length) { renderList(); renderTable(); }
  }

  function loadQuota() {
    return GP.api("/quick/quota", { retry: false }).then(function (q) { st.quota = q; quotaLine(); }).catch(function () { });
  }

  // ---------- lettura ----------
  function isoReady() { if (!st.isoReady) st.isoReady = window.GPV.loadIso("/").catch(function () { }); return st.isoReady; }

  function pasteToCsv(txt) {
    var out = ["ProductionPlace\tlat\tlon"], n = 0;
    txt.replace(/\r/g, "").split("\n").forEach(function (line) {
      line = line.trim(); if (!line) return;
      var nums, name;
      if (/[;\t]/.test(line)) {
        var parts = line.split(/[;\t]/).map(function (s) { return s.trim(); });
        nums = parts.filter(function (s) { return /^[-+]?\d+(?:[.,]\d+)?$/.test(s); }).map(function (s) { return s.replace(",", "."); });
        name = parts.filter(function (s) { return s && !/^[-+]?\d+(?:[.,]\d+)?$/.test(s); }).join(" ");
      } else {
        var re = /[-+]?\d+\.\d+|[-+]?\d+(?=\s*(?:,|$|\s))/g, m, found = [];
        while ((m = re.exec(line))) found.push({ v: m[0], a: m.index, b: m.index + m[0].length });
        var last = found.slice(-2); nums = last.map(function (x) { return x.v; });
        name = (last.length === 2 ? line.slice(0, last[0].a) + line.slice(last[0].b, last[1].a) + line.slice(last[1].b) : line).replace(/[,\s]+/g, " ").trim();
      }
      if (nums.length < 2) return;
      n++;
      out.push((name || ("Plot " + n)).replace(/\t/g, " ") + "\t" + nums[nums.length - 2] + "\t" + nums[nums.length - 1]);
    });
    return n ? out.join("\n") : "";
  }

  async function readInput(name, content) {
    await isoReady();
    var r = null;
    if (/\.(csv|txt|tsv)$/i.test(name) && window.GPTables) {
      var tb = window.GPTables.toFc(content);
      if (tb) r = { fc: tb.fc, notes: tb.notes };
    }
    if (!r) r = window.GPV.read(name, content);
    if (r.fatal) return { fatal: r.fatal };
    var bytes = new Blob([typeof content === "string" ? content : ""]).size;
    return window.GPV.validate(r.fc, bytes, r.notes);
  }

  function toPlots(v) {
    var byF = {};
    v.issues.forEach(function (x) { if (x.f >= 0) (byF[x.f] = byF[x.f] || []).push(x); });
    return v.fc.features.map(function (f, i) {
      var iss = byF[i] || [], g = f && f.geometry, pr = (f && f.properties) || {};
      var blocking = iss.filter(function (x) { return x.sev === "error" && !x.fixed; });
      var fixed = iss.filter(function (x) { return x.fixed && x.sev !== "info"; });
      var p = { i: i, plot_id: String(pr.ProductionPlace || pr.ProducerName || ("Plot " + (i + 1))).slice(0, 80), origine: pr.ProducerCountry || "",
        area_ha: typeof pr.Area === "number" ? pr.Area : null, issues: iss, errors: blocking, fixed: fixed, kind: g && /Polygon/.test(g.type) ? "poly" : "point" };
      if (g && g.type === "Point") { p.lat = g.coordinates[1]; p.lng = g.coordinates[0]; }
      else if (g && g.type === "MultiPoint" && g.coordinates.length) { p.lat = g.coordinates[0][1]; p.lng = g.coordinates[0][0]; }
      else if (g && /Polygon/.test(g.type)) { p.geometry = g; var c = centroid(g); p.lat = c[1]; p.lng = c[0]; }
      if (p.lat == null || isNaN(p.lat) || isNaN(p.lng)) { if (!blocking.length) p.errors = [{ code: "bad_coords", sev: "error", p: {} }]; }
      return p;
    });
  }
  function centroid(g) {
    var ring = g.type === "Polygon" ? g.coordinates[0] : g.coordinates[0][0], x = 0, y = 0, n = Math.max(1, ring.length - 1);
    for (var i = 0; i < n; i++) { x += ring[i][0]; y += ring[i][1]; }
    return [+(x / n).toFixed(6), +(y / n).toFixed(6)];
  }

  // ---------- flusso ----------
  function step(id, state, text) {
    var li = $(id); li.className = state; if (text != null) li.querySelector(".d").textContent = text;
  }
  async function start(name, content, opts) {
    opts = opts || {};
    st.file = name; st.example = !!opts.example; st.results = []; $("qres").classList.add("hide"); $("qPdfMsg").innerHTML = "";
    panel("qcWork"); $("qcWorkErr").innerHTML = "";
    step("qs1", "run", ""); step("qs2", "", ""); $("qs1").querySelector(".l").textContent = T("s_read"); $("qs2").querySelector(".l").textContent = T("s_sat");
    var v;
    try { v = await readInput(name, content); }
    catch (e) { return fail(T("err_file") + " " + (e.message || e)); }
    if (v.fatal) return fail(T("err_file") + " " + M(v.fatal.code, v.fatal.p));
    st.v = v; st.plots = toPlots(v);
    var ok = st.plots.filter(function (p) { return !p.errors.length; });
    var nfix = st.plots.filter(function (p) { return p.fixed.length; }).length;
    step("qs1", "done", F("s_read_ok", { n: st.plots.length, f: nfix, e: st.plots.length - ok.length }));
    if (!ok.length) { renderTable(); $("qres").classList.remove("hide"); return fail(T("err_none")); }
    var q = st.quota, cap = q ? q.max_plots : 25;
    if (!opts.example && q && !q.logged_in && q.left <= 0) return showQuota();
    if (!opts.example && ok.length > cap && !opts.capped) {
      $("qcWorkErr").innerHTML = '<p class="qerr">' + esc(F("err_cap", { m: cap, n: ok.length })) + '</p><div class="qacts"><button class="btn sm" id="qcCap">' +
        esc(F("cap_first", { m: cap })) + '</button><a class="btn sm ghost" href="/app.html">' + esc(T("signup")) + '</a></div>';
      step("qs2", "", "");
      $("qcCap").onclick = function () { $("qcWorkErr").innerHTML = ""; opts.capped = true; runSat(ok.slice(0, cap), opts); };
      return;
    }
    runSat(ok, opts);
  }
  function fail(msg) { $("qcWorkErr").innerHTML = '<p class="qerr">' + esc(msg) + '</p><button class="btn sm ghost" id="qcBack">' + esc(T("res_new")) + '</button>'; $("qcBack").onclick = reset; step("qs2", "", ""); }

  async function runSat(ok, opts) {
    if (st.busy) return;                       // un solo invio per file: un doppio clic non consuma due verifiche
    st.busy = true;
    try { await runSat2(ok, opts); } finally { st.busy = false; }
  }
  function busy(on, done, total, text) {
    card.classList.toggle("busy", !!on); $("qcBusy").hidden = !on;
    if (!on) return;
    $("qcBusyN").textContent = total ? done + " / " + total : "";
    $("qcBusyL").textContent = text || T("busy");
    var pct = total ? Math.round(100 * done / total) : 0;
    $("qcBusyBar").style.width = Math.max(3, pct) + "%";
    $("qcBusyBar").parentNode.setAttribute("aria-valuenow", pct);
  }
  async function runSat2(ok, opts) {
    step("qs2", "run", T("prog0")); busy(true, 0, ok.length, T("prog0"));
    var body = { plots: ok.map(function (p) { var o = { plot_id: p.plot_id, origine: p.origine, lat: p.lat, lng: p.lng, area_ha: p.area_ha }; if (p.geometry) o.geometry = p.geometry; return o; }),
      lang: GP.lang, commodity: st.commodity };
    var path = opts.example ? "/check" : "/quick/check";
    if (opts.example) body.example = true;
    var hd = {}; var s = GP.session(); if (s) hd.Authorization = "Bearer " + s;
    try { var adm = sessionStorage.getItem("gp_admin"); if (adm) hd["X-Admin-Token"] = adm; } catch (e) { }
    var res;
    try {
      res = await window.GPStream.check(GP.API + path, body, hd, {
        onWaking: function () { step("qs2", "run", T("s_wake")); busy(true, 0, ok.length, T("s_wake")); },
        onItem: function (d, n) { var m = F("prog", { d: d, t: n }); step("qs2", "run", m); busy(true, d, n, m); }
      });
    } catch (e) { busy(false); return fail(T("err_net")); }
    busy(false);
    var r = res, data = res.data;
    if (r.status === 429 && data && data.detail && data.detail.code === "quota") { if (st.quota) st.quota.left = 0; quotaLine(); return showQuota(); }
    if (r.status === 413 && data && data.detail && data.detail.max) { if (st.quota) st.quota.max_plots = data.detail.max; return start(st.file, st._content, opts); }
    if (!r.ok || !data || !data.results) return fail(T("err_net"));
    if (data.quota) { st.quota = data.quota; quotaLine(); }
    ok.forEach(function (p, k) { p.res = data.results[k]; });
    st.results = data.results;
    step("qs2", "done", T("s_sat_ok"));
    showResults();
  }

  function showQuota() {
    var q = st.quota || { limit: 5 };
    $("qcQuotaH").textContent = F("quota_h", { t: q.limit || 5 });
    panel("qcQuota");
  }
  function reset() { panel("qcIdle"); $("qcFile").value = ""; $("qcMapBox").classList.remove("live"); }

  // ---------- risultati nella scheda ----------
  var mapObj = null;
  function loadLeaflet() {
    if (window.L && window.GPMap) return Promise.resolve();
    function add(tag, attrs) { return new Promise(function (ok, ko) { var e = document.createElement(tag); Object.keys(attrs).forEach(function (k) { e[k] = attrs[k]; }); e.onload = ok; e.onerror = ko; document.head.appendChild(e); }); }
    return Promise.all([add("link", { rel: "stylesheet", href: "/assets/leaflet/leaflet.css" }), add("script", { src: "/assets/leaflet/leaflet.js" })])
      .then(function () { return add("script", { src: "/assets/map.js" }); });
  }
  function checked() { return st.plots.filter(function (p) { return p.res; }); }
  function renderList() {
    var list = checked(), max = 5;
    $("qcList").innerHTML = list.slice(0, max).map(function (p) {
      return '<li><button type="button" class="qrow" data-i="' + p.i + '" aria-label="' + esc(p.plot_id + " — " + T("see")) + '"><i style="background:' + GP.color(p.res.verdict) + '"></i><span class="nm">' + esc(p.plot_id) +
        '</span><span class="vd">' + esc(GP.vtext(p.res.verdict)) + '</span><span class="see">' + esc(T("see")) + ' ›</span></button></li>';
    }).join("") + (list.length > max ? '<li class="more"><a href="#qres">' + esc(F("res_more", { n: list.length - max })) + '</a></li>' : "");
    $("qcList").querySelectorAll(".qrow").forEach(function (b) { b.onclick = function () { openCmp(+b.getAttribute("data-i")); }; });
  }
  function showResults() {
    panel("qcRes"); renderList(); renderTable(); $("qres").classList.remove("hide");
    loadLeaflet().then(function () {
      $("qcMapBox").classList.add("live");
      if (!mapObj) mapObj = GP.map("qcMap");
      mapObj.draw(checked().map(function (p) { return { lat: p.lat, lng: p.lng, geometry: p.geometry, verdict: p.res.verdict, label: checked().length <= 6 ? p.plot_id : "" }; }));
    }).catch(function () { });
  }

  // ---------- tabella completa e download ----------
  function fileCell(p) {
    if (p.errors.length) return '<span class="chip risk">' + esc(T("f_err")) + '</span><ul class="qiss">' + p.errors.map(function (x) { return "<li>" + esc(M(x.code, x.p)) + "</li>"; }).join("") + "</ul>";
    if (p.fixed.length) return '<span class="chip">' + esc(F("f_fixed", { n: p.fixed.length })) + '</span><ul class="qiss">' + p.fixed.map(function (x) { return "<li>" + esc(M(x.code, x.p)) + "</li>"; }).join("") + "</ul>";
    return '<span class="chip ok">' + esc(T("f_ok")) + '</span>';
  }
  function renderTable() {
    var ps = st.plots, c = { ok: 0, risk: 0, miss: 0, err: 0 };
    ps.forEach(function (p) { if (p.errors.length) c.err++; else if (p.res) c[GP.vclass(p.res.verdict)]++; });
    $("qSum").innerHTML = [["ok", c.ok, "sum_ok"], ["risk", c.risk, "sum_risk"], ["miss", c.miss, "sum_miss"], ["err", c.err, "sum_err"]].map(function (x) {
      return '<div class="qs ' + x[0] + '"><b>' + x[1] + '</b><span>' + esc(T(x[2])) + '</span></div>'; }).join("");
    $("qBody").innerHTML = ps.map(function (p, k) {
      var sat = p.res ? GP.vchip(p.res.verdict, p.res.confidence) : '<span class="faint">' + esc(p.errors.length ? T("f_skip") : "—") + '</span>';
      var area = p.res && p.res.area_ha != null ? p.res.area_ha : p.area_ha;
      return "<tr><td class='n'>" + (k + 1) + "</td><td><b>" + esc(p.plot_id) + "</b></td><td>" + esc(p.origine || "") + "</td><td class='num'>" + (area != null ? esc(area) : "") +
        "</td><td>" + esc(T(p.kind === "poly" ? "t_poly" : "t_point")) + "</td><td>" + fileCell(p) + "</td><td>" + sat +
        (p.res ? ' <button class="btn sm ghost qsee" data-i="' + p.i + '">' + esc(T("see")) + '</button>' : "") + "</td></tr>";
    }).join("");
    $("qBody").querySelectorAll(".qsee").forEach(function (b) { b.onclick = function () { openCmp(+b.getAttribute("data-i")); }; });
    var good = ps.filter(function (p) { return !p.errors.length; }).length;
    $("qGeo").textContent = good === ps.length ? T("dl_geo") : F("dl_geo_part", { n: good });
    $("qGeo").disabled = !good;
    $("qPdf").disabled = !st.results.some(function (r) { return r && r.sig; });
  }
  function save(name, text, type) {
    var a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([text], { type: type })); a.download = name;
    document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  }
  function base() { return (st.file || "plots").replace(/\.[a-z0-9]+$/i, "").replace(/[^\w.-]+/g, "-").slice(0, 60) || "plots"; }
  function dlGeo() {
    // solo le 4 proprietà del formato TRACES (ProducerName, ProducerCountry, ProductionPlace, Area)
    var KEEP = ["ProducerName", "ProducerCountry", "ProductionPlace", "Area"];
    var feats = st.plots.filter(function (p) { return !p.errors.length; }).map(function (p) {
      var f = st.v.fc.features[p.i], pr = {};
      KEEP.forEach(function (k) { if (f.properties && f.properties[k] != null && f.properties[k] !== "") pr[k] = f.properties[k]; });
      return { type: "Feature", properties: pr, geometry: f.geometry };
    });
    save(base() + "-traces.geojson", JSON.stringify({ type: "FeatureCollection", features: feats }), "application/geo+json");
  }
  function csvCell(v) { v = v == null ? "" : String(v); return /[",;\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; }
  function dlCsv() {
    var rows = [["plot", "country", "lat", "lng", "geometry", "file_check", "result", "confidence", "forest_2020_ha", "loss_after_2020_ha", "checked_on"]];
    st.plots.forEach(function (p) {
      var r = p.res || {};
      rows.push([p.plot_id, p.origine, p.lat, p.lng, p.kind === "poly" ? "polygon" : "point",
        p.errors.length ? "error: " + p.errors.map(function (x) { return M(x.code, x.p); }).join(" | ") : (p.fixed.length ? "fixed: " + p.fixed.map(function (x) { return M(x.code, x.p); }).join(" | ") : "ok"),
        r.verdict ? GP.vtext(r.verdict) : "", r.confidence ? GP.vtext(r.confidence) : "", r.forest_ha_2020, r.disturb_ha_post2020, r.checked_on]);
    });
    save(base() + "-eudrzy.csv", "﻿" + rows.map(function (r) { return r.map(csvCell).join(","); }).join("\n"), "text/csv");
  }
  async function dlPdf() {
    var msg = $("qPdfMsg"); msg.textContent = T("pdf_wait"); $("qPdf").disabled = true;
    try {
      var r = await GP.api("/reports", { method: "POST", body: { results: st.results.filter(function (x) { return x && x.sig; }), lang: GP.lang, title: "EUDR screening" + (st.file && !st.example && !/^pasted\./.test(st.file) ? " — " + base() : "") } });
      var pdf = GP.API + r.pdf, page = "/r.html?id=" + encodeURIComponent(r.id);
      msg.innerHTML = esc(T("pdf_ok")) + ' <a href="' + esc(pdf) + '" target="_blank" rel="noopener">PDF</a> · <a href="' + esc(page) + '" target="_blank" rel="noopener">' + esc(T("pdf_page")) + '</a>';
      window.open(pdf, "_blank", "noopener");
    } catch (e) { msg.textContent = T("pdf_err"); }
    $("qPdf").disabled = false;
  }

  // ---------- prima e dopo ----------
  var cmpReq = 0;
  function setSplit(v) { $("qcCmpWrap").style.setProperty("--x", v + "%"); }
  async function openCmp(i) {
    var p = st.plots.filter(function (x) { return x.i === i; })[0]; if (!p) return;
    var dlg = $("qcCmp"), id = ++cmpReq;
    $("qcCmpT").textContent = p.plot_id; $("qcCmpV").innerHTML = p.res ? GP.vchip(p.res.verdict, p.res.confidence) : "";
    $("qcCmpWrap").classList.add("loading"); $("qcCmpMsg").textContent = T("cmp_load");
    ["qcImgB", "qcImgA"].forEach(function (k) { $(k).removeAttribute("src"); });
    $("qcDateB").textContent = T("cmp_before"); $("qcDateA").textContent = T("cmp_after");
    $("qcSlider").value = 50; setSplit(50);
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute("open", "");
    try {
      var body = { lat: p.lat, lng: p.lng }; if (p.geometry) body.geometry = p.geometry;
      var r = await GP.api("/quick/imagery", { method: "POST", body: body });
      if (id !== cmpReq) return;
      var miss = [];
      if (r.before) { $("qcImgB").src = r.before.src; $("qcDateB").textContent = T("cmp_before") + " · " + r.before.date; } else miss.push(T("cmp_none_b"));
      if (r.after) { $("qcImgA").src = r.after.src; $("qcDateA").textContent = T("cmp_after") + " · " + r.after.date; } else miss.push(T("cmp_none_a"));
      $("qcCmpWrap").classList.remove("loading");
      $("qcCmpWrap").classList.toggle("one", !(r.before && r.after));
      $("qcCmpMsg").textContent = miss.join(" ");
    } catch (e) { if (id === cmpReq) { $("qcCmpMsg").textContent = T("cmp_err"); $("qcCmpWrap").classList.remove("loading"); } }
  }

  // ---------- eventi ----------
  async function fromFile(f) {
    if (!f) return;
    try {
      if (/\.xlsx$/i.test(f.name)) {
        var tsv = await window.GPXLSX.toTsv(await f.arrayBuffer());
        st._content = tsv; return start(f.name.replace(/\.xlsx$/i, ".csv"), tsv);
      }
      if (/\.xls$/i.test(f.name)) { panel("qcWork"); step("qs1", "", ""); return fail(T("err_file") + " " + M("format")); }
      var txt = await f.text(); st._content = txt; start(f.name, txt);
    } catch (e) { panel("qcWork"); fail(T("err_file") + " " + (e && e.message || "")); }
  }
  $("qcFile").addEventListener("change", function () { fromFile(this.files[0]); });
  $("qcPick").onclick = function () { $("qcFile").click(); };
  $("qcPasteBtn").onclick = function () { panel("qcPaste"); $("qcTxt").focus(); };
  $("qcPasteNo").onclick = reset;
  $("qcPasteGo").onclick = function () {
    var t = $("qcTxt").value.trim(); if (!t) return;
    if (/^[\[{]/.test(t)) { st._content = t; return start("pasted.geojson", t); }
    var csv = pasteToCsv(t); if (!csv) { panel("qcWork"); step("qs1", "", ""); return fail(T("err_none")); }
    st._content = csv; start("pasted.csv", csv);
  };
  $("qcEx").onclick = function () { var t = JSON.stringify(EXAMPLE); st._content = t; start("example.geojson", t, { example: true }); };
  $("qcAgain").onclick = reset; $("qcQuotaBack").onclick = reset;
  card.querySelectorAll(".qcom button").forEach(function (b) {
    b.onclick = function () { st.commodity = b.getAttribute("data-c"); card.querySelectorAll(".qcom button").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); }); };
  });
  var depth = 0;
  card.addEventListener("dragenter", function (e) { e.preventDefault(); depth++; card.classList.add("over"); });
  card.addEventListener("dragover", function (e) { e.preventDefault(); });
  card.addEventListener("dragleave", function () { if (--depth <= 0) { depth = 0; card.classList.remove("over"); } });
  card.addEventListener("drop", function (e) { e.preventDefault(); depth = 0; card.classList.remove("over"); var f = e.dataTransfer.files && e.dataTransfer.files[0]; if (f) fromFile(f); });
  $("qcSlider").addEventListener("input", function () { setSplit(this.value); });
  $("qcCmpX").onclick = function () { var d = $("qcCmp"); if (d.close) d.close(); else d.removeAttribute("open"); };
  $("qcCmp").addEventListener("click", function (e) { if (e.target === this && this.close) this.close(); });
  $("qGeo").onclick = dlGeo; $("qCsv").onclick = dlCsv; $("qPdf").onclick = dlPdf;

  var prevOnLang = GP.onLang;
  GP.onLang = function (l) { if (prevOnLang) prevOnLang(l); labels(); };
  labels(); loadQuota(); isoReady();

  // «Verifica gratis i tuoi appezzamenti» e il pulsante in alto portano qui: su schermi larghi il riquadro è già
  // accanto al titolo e il semplice salto di ancora non si vedeva. Ora lo portiamo in vista, lo evidenziamo
  // e mettiamo in primo piano «Scegli file».
  function showQc(smooth) {
    var box = $("qc"); if (!box) return;
    var r = box.getBoundingClientRect(), vh = window.innerHeight || 800;
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (r.top < 70 || r.bottom > vh) box.scrollIntoView({ behavior: smooth && !reduce ? "smooth" : "auto", block: r.height < vh - 90 ? "center" : "start" });
    box.classList.remove("qflash"); void box.offsetWidth; box.classList.add("qflash");
    setTimeout(function () { box.classList.remove("qflash"); }, 1700);
    var idle = $("qcIdle"), pick = $("qcPick");
    if (pick && idle && !idle.classList.contains("hide")) setTimeout(function () { try { pick.focus({ preventScroll: true }); } catch (e) { pick.focus(); } }, smooth ? 350 : 0);
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href]'); if (!a) return;
    var h = a.getAttribute("href") || "";
    var same = h === "#qc" || (/#qc$/.test(h) && a.pathname === location.pathname);
    if (!same || e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    if (location.hash !== "#qc") history.replaceState(null, "", "#qc");
    showQc(true);
  });
  if (location.hash === "#qc") setTimeout(function () { showQc(false); }, 300);
  window.GPQuick = { start: start, pasteToCsv: pasteToCsv, state: st };
})();
