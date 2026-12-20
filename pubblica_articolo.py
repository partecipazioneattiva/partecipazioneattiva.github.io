#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ============================================================================
#  PUBBLICA_ARTICOLO.PY  —  motore unico di pubblicazione sito PA
#  Per ogni nuovo articolo: compila SOLO il blocco CONFIG qui sotto e lancia:
#      python3 /Users/luigia/SITO-PA/pubblica_articolo.py
#  Fa: articolo da GOLD (spanu-sire.html) + card in cima + badge automatico
#  per data + voce ticker + riga sitemap + 8 check. Idempotente (assert).
#  NON tocca aggiorna_feed/pagefind/git: quelli restano nel comando di push.
# ============================================================================
import subprocess, re, json, sys, os
import html as html_mod

BASE = os.path.dirname(os.path.abspath(__file__)) + '/'

# Anagrafica autori: chiave -> (Nome, Ruolo, foto). Aggiungere qui se serve.
AUTORI = {
    'spanu':    ('Luigi Spanu',  'Portavoce', 'images/organigramma/luigi-spanu.webp'),
    'neri':     ('Paolo Neri',   'Direttivo', 'images/organigramma/paolo-neri.webp'),
    'nicotra':  ('Angelo Nicotra','Presidente','images/organigramma/angelo-nicotra-finale.webp'),
    'cristiano':('Antonio Cristiano','Direttivo','images/organigramma/antonio-cristiano.webp'),
    'mollica':  ('Amilcare Mollica','Consulente legale','images/organigramma/amilcare-mollica.webp'),
    'tandura':  ('Daniele Tandura','Direttivo','images/organigramma/daniele-tandura.webp'),
    'piva':     ('Stefano Francesco Piva','Direttivo','images/organigramma/stefano-piva.webp'),
    'pa':       ('Partecipazione Attiva','Documento di posizione','LOGO-PA.webp'),
}

BODY_LEGGE = '''
<style>
.pa-tbl{width:100%;border-collapse:collapse;margin:22px 0;font-family:montserrat,sans-serif;font-size:.86em}
.pa-tbl th,.pa-tbl td{border:1px solid #f0e6d3;padding:9px 12px;text-align:left;vertical-align:top}
.pa-tbl thead th{background:#8a4e00;color:#fff;font-weight:700}
.pa-tbl tbody th{background:#fff8ee;color:#8a4e00;font-weight:700}
.pa-tbl caption{caption-side:bottom;text-align:left;font-size:.82em;color:#888;padding-top:8px;line-height:1.5}
.pa-stat{display:flex;flex-wrap:wrap;gap:14px;margin:26px 0}
.pa-stat .s{flex:1 1 220px;background:#fff8ee;border-radius:12px;padding:18px 20px}
.pa-stat .n{font-family:merriweather,serif;font-size:2em;font-weight:900;line-height:1;color:#8a4e00}
.pa-stat .n.ok{color:#2e7d32}
.pa-stat .l{font-size:.82em;color:#555;margin-top:6px;font-family:montserrat,sans-serif;line-height:1.5}
.pa-dl{display:flex;align-items:center;gap:16px;border:2px solid #e8900a;border-radius:14px;padding:20px 22px;margin:30px 0;background:#fff8ee}
.pa-dl .ico{flex:0 0 auto;width:46px;height:46px;border-radius:10px;background:#8a4e00;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:.72em;font-family:montserrat,sans-serif}
.pa-dl .t{flex:1 1 auto;font-family:montserrat,sans-serif;font-size:.84em;color:#555;line-height:1.5}
.pa-dl .t b{color:#8a4e00;display:block;margin-bottom:3px}
.pa-dl a.btn{flex:0 0 auto;background:#e8900a;color:#fff;text-decoration:none;padding:11px 20px;border-radius:50px;font-family:montserrat,sans-serif;font-weight:700;font-size:.84em}
.pa-qa{background:#fafafa;border:1px solid #f0e6d3;border-radius:12px;padding:16px 20px;margin:0 0 14px}
.pa-qa .q{font-family:montserrat,sans-serif;font-weight:700;color:#8a4e00;margin-bottom:7px}
.pa-qa p{margin:0!important;font-size:.95em!important}
@media(max-width:768px){
 .pa-tbl thead{position:absolute;left:-9999px}
 .pa-tbl tr{display:block;border:1px solid #f0e6d3;border-radius:10px;padding:8px 12px;margin-bottom:14px}
 .pa-tbl tbody th{display:block;background:#8a4e00;color:#fff;border:none;border-radius:6px;margin-bottom:4px}
 .pa-tbl td{display:block;border:none;border-bottom:1px solid #f5ece0;padding:7px 0 7px 42%;position:relative}
 .pa-tbl td:last-child{border-bottom:none}
 .pa-tbl td::before{content:attr(data-l);position:absolute;left:0;top:7px;width:38%;font-weight:700;color:#8a4e00;font-size:.9em}
}
</style>

<article class="article-wrap">

<div class="box-info" style="border-left-color:#8a4e00">
<strong>Il criterio</strong>
Una legge elettorale &egrave; giusta solo se la accetteresti senza sapere in anticipo se vincerai o perderai: dev&rsquo;essere riconosciuta e applicata <strong>sia al miglior amico sia al peggior nemico</strong>. Se la scriveresti diversamente a seconda di chi comanda, non &egrave; una regola: &egrave; un&rsquo;arma.
</div>

<p>La legge elettorale determina le condizioni con cui il popolo, titolare della sovranit&agrave;, concorre alla formazione delle assemblee parlamentari. Non &egrave; una legge come le altre: tocca l&rsquo;eguaglianza del voto, la libert&agrave; di scelta e l&rsquo;equilibrio tra i poteri. Per questo va giudicata con un criterio pi&ugrave; severo di qualsiasi tecnicismo &mdash; e proprio ora, mentre in aula si discute una riforma e le elezioni si avvicinano.</p>

<h2>I cinque requisiti</h2>
<p>Una regola che superi quel test deve tenere insieme cinque esigenze, oggi trattate come se fossero in conflitto: <strong>rappresentanza</strong> (il Parlamento rispecchia il Paese reale); <strong>vera scelta dei cittadini</strong> (l&rsquo;elettore sceglie la persona, non ratifica una lista decisa altrove); <strong>governabilit&agrave;</strong> (dal voto esce una maggioranza in grado di governare); <strong>nessun ricatto al governo</strong> (nessun piccolo alleato diventa indispensabile e detta le condizioni); <strong>nessun abuso del governo sul Parlamento</strong> (chi vince non pu&ograve; da solo impadronirsi degli organi di garanzia e delle regole del gioco).</p>
<p>L&rsquo;errore delle riforme italiane &egrave; usare un solo strumento, il premio di maggioranza, per fare tutto. Un premio grande produce abuso; un premio legato alla coalizione produce ricatto. La soluzione giusta separa due domande diverse: <strong>chi mi rappresenta</strong> (la formula elettorale) e <strong>come si stabilizza il governo</strong> (la forma di governo). Che siano due leve distinte &egrave; uno degli orientamenti pi&ugrave; consolidati della letteratura comparata (Sartori; Lijphart; Shugart-Carey).</p>

<table class="pa-tbl">
<caption>Formula, forma di governo, durata dei governi e proporzionalit&agrave; (indice di Gallagher, valori indicativi). Fonti: EPRS/Consiglio europeo e Pew Research/ParlGov per la durata; dataset di M. Gallagher (Trinity College Dublin) e Casal B&eacute;rtoa per l&rsquo;indice.</caption>
<thead><tr><th>Paese</th><th>Formula</th><th>Forma di governo</th><th>Durata governi</th><th>Gallagher</th></tr></thead>
<tbody>
<tr><th>Germania</th><td data-l="Formula">Proporz. personalizzato (MMP)</td><td data-l="Forma di governo">Sfiducia costruttiva</td><td data-l="Durata">Alta (~10 anni)</td><td data-l="Gallagher">~3&ndash;5</td></tr>
<tr><th>Spagna</th><td data-l="Formula">Proporzionale (D&rsquo;Hondt)</td><td data-l="Forma di governo">Sfiducia costruttiva</td><td data-l="Durata">Medio-alta</td><td data-l="Gallagher">~5&ndash;6</td></tr>
<tr><th>Svezia</th><td data-l="Formula">Proporzionale (Sainte-Lagu&euml;)</td><td data-l="Forma di governo">Parlamentarismo negativo</td><td data-l="Durata">Medio-alta</td><td data-l="Gallagher">~1&ndash;3</td></tr>
<tr><th>Portogallo</th><td data-l="Formula">Proporzionale (D&rsquo;Hondt)</td><td data-l="Forma di governo">Governo respinto solo a magg. assoluta</td><td data-l="Durata">Medio-alta</td><td data-l="Gallagher">~4&ndash;6</td></tr>
<tr><th>Italia</th><td data-l="Formula">Misto (attuale)</td><td data-l="Forma di governo">Sfiducia semplice</td><td data-l="Durata">Bassa (premier &lt; 2 anni)</td><td data-l="Gallagher">~4</td></tr>
</tbody>
</table>
<p>Dove esiste un meccanismo forte di forma di governo, i governi durano pur restando i sistemi proporzionali. La stabilit&agrave; dipende dalla forma di governo, non dalla distorsione della rappresentanza.</p>

<h2>Cosa vogliamo, cosa chiediamo subito</h2>
<p>Distinguiamo la visione piena (che in parte richiede revisione costituzionale) da ci&ograve; che &egrave; possibile ottenere subito con legge ordinaria. Il &laquo;subito&raquo; non tradisce il &laquo;vogliamo&raquo;: &egrave; la prima tappa dello stesso percorso.</p>
<table class="pa-tbl">
<thead><tr><th>Requisito</th><th>Cosa vorremmo</th><th>Cosa chiediamo subito</th></tr></thead>
<tbody>
<tr><th>Scelta della persona</th><td data-l="Vorremmo">Preferenze piene o sistema misto</td><td data-l="Subito">Collegi piccoli e liste corte</td></tr>
<tr><th>Governabilit&agrave;</th><td data-l="Vorremmo">Stabilit&agrave; dalla forma di governo</td><td data-l="Subito">Premio eventuale con tetto sotto i 3/5</td></tr>
<tr><th>Nessun abuso</th><td data-l="Vorremmo">Garanzie + quorum presidenziale protetto</td><td data-l="Subito">Tetto sotto i 3/5: nessuno tocca da solo Consulta e CSM</td></tr>
<tr><th>Nessun ricatto</th><td data-l="Vorremmo">Sfiducia costruttiva (art. 94)</td><td data-l="Subito">Premio ripartito in proporzione ai voti</td></tr>
<tr><th>Diritti di chi perde</th><td data-l="Vorremmo">Statuto opposizioni in Costituzione</td><td data-l="Subito">Statuto opposizioni per legge</td></tr>
</tbody>
</table>

<h2>Il tetto sotto i 3/5: perch&eacute; esattamente 3/5</h2>
<p>&Egrave; il punto tecnicamente pi&ugrave; rilevante, e il pi&ugrave; frainteso. Il tetto <strong>non &egrave; un numero scelto a caso</strong>: &egrave; derivato dalla Costituzione. I tre quinti sono il quorum con cui il Parlamento in seduta comune elegge gli organi di garanzia &mdash; i giudici costituzionali di nomina parlamentare (l. cost. 2/1967) e i membri laici del CSM (l. 195/1958). Ne segue una regola limpida: <strong>una maggioranza che resti sotto i 3/5 non pu&ograve; eleggere da sola quegli organi.</strong> Qualsiasi altro numero sarebbe arbitrario; 3/5 no.</p>

<div class="pa-stat">
<div class="s"><div class="n">&minus;8</div><div class="l">Con il sistema vigente, nel 2022 il centrodestra arriv&ograve; a 8 seggi dai 3/5 in seduta comune (352 su 600).</div></div>
<div class="s"><div class="n ok">+48</div><div class="l">Con la nostra proposta, la stessa coalizione resta a 48 seggi dai 3/5 (312 su 600): margine strutturale, non fortuna.</div></div>
</div>

<h2>Il premio: quanto piccolo, in numeri</h2>
<p>Il premio <strong>non &egrave; il modello ideale</strong>: &egrave; un compromesso transitorio, necessario finch&eacute; &mdash; senza sfiducia costruttiva &mdash; la governabilit&agrave; dipende anche dalla legge elettorale. Per questo lo si vincola, invece di ampliarlo. Lo definiamo per esito: si attiva solo sopra il <strong>40%</strong> dei voti; porta la coalizione vincente a circa il <strong>52%</strong> dei seggi; non supera mai il <strong>55%</strong> (estero e regioni speciali inclusi), restando sotto i 3/5; e se il proporzionale d&agrave; gi&agrave; una maggioranza, non scatta affatto.</p>
<p>La soglia del 40% &egrave; una scelta, non un difetto: se nel Paese esiste una maggioranza netta, il premio la consolida; se non esiste, il sistema non la inventa &mdash; la costruisce il Parlamento.</p>

<h2>La verifica sui dati reali (2022)</h2>
<p>Non un&rsquo;affermazione, ma un calcolo. Applicando la proposta ai risultati del 2022, il centrodestra (43,8% dei voti) otterrebbe 193 seggi col solo proporzionale e 208 (52%) con il premio &mdash; ben sotto i 240 dei 3/5. La rappresentanza resta preservata: l&rsquo;indice di disproporzionalit&agrave; di Gallagher del riparto &egrave; <strong>5,58</strong>, valore tipico dei sistemi proporzionali.</p>

<div class="pa-dl">
<div class="ico">XLSX</div>
<div class="t"><b>Simulazione 2022 &mdash; foglio di calcolo</b>Riparto seggio per seggio (metodo Hare), test del premio, analisi di sensibilit&agrave; e indice di Gallagher. Formule verificabili: cambiando gli input, il modello si ricalcola.</div>
<a class="btn" href="/Simulazione_APE_2022.xlsx" download>Scarica</a>
</div>

<p>L&rsquo;analisi di sensibilit&agrave; mostra che l&rsquo;esito &egrave; stabile: la soglia (38&ndash;42%) nel 2022 fa scattare il premio in ogni caso, e il tetto (54&ndash;56%) tiene la maggioranza sotto i 3/5 in ogni scenario. Gli organi di garanzia sono protetti per costruzione, non per fortuna elettorale.</p>

<h2>Principali obiezioni e risposte</h2>
<div class="pa-qa"><div class="q">&laquo;Il premio &egrave; incoerente col proporzionale.&raquo;</div><p>Non &egrave; il modello ideale: &egrave; un compromesso transitorio, dichiarato come tale. Finch&eacute; manca la sfiducia costruttiva, la governabilit&agrave; dipende anche dalla legge elettorale; per questo il premio si vincola, non si amplia. Nella visione piena sparisce, sostituito dalla forma di governo.</p></div>
<div class="pa-qa"><div class="q">&laquo;Con il 40% il premio non scatta quasi mai.&raquo;</div><p>&Egrave; una scelta, non un difetto: se non esiste una maggioranza netta, il sistema non deve inventarla. La simulazione mostra per&ograve; che nel 2022 sarebbe scattato, e la sensibilit&agrave; che l&rsquo;esito &egrave; stabile tra il 38% e il 42%.</p></div>
<div class="pa-qa"><div class="q">&laquo;Il tetto al 55% &egrave; un&rsquo;auto-limitazione eccessiva.&raquo;</div><p>&Egrave; il cuore del test dell&rsquo;amico e del nemico. Il limite &egrave; giustificato perch&eacute; derivato dai 3/5 con cui la Costituzione elegge gli organi di garanzia. Percepirlo come troppo rigido significa guardarlo dal punto di vista di chi vince &mdash; quello che la proposta rifiuta.</p></div>
<div class="pa-qa"><div class="q">&laquo;Il riparto del premio favorisce le liste-civetta.&raquo;</div><p>Obiezione risolta: il premio si ripartisce solo tra le liste che superano da sole il 3%, e la salvaguardia trasferisce i voti senza dare seggi di premio. Spacchettarsi in micro-liste riduce la quota, non la aumenta.</p></div>
<div class="pa-qa"><div class="q">&laquo;Il metodo &mdash; senza fiducia, con voto largo &mdash; &egrave; irrealistico.&raquo;</div><p>&Egrave; un criterio di legittimazione, non una previsione. La Commissione di Venezia raccomanda proprio ampio consenso e stabilit&agrave; delle regole nell&rsquo;anno che precede il voto. Il documento fissa lo standard; la sua difficolt&agrave; misura la distanza dell&rsquo;attuale prassi da quello standard.</p></div>

<h2>Chi scrive le regole</h2>
<p>Il metodo imparziale non affida il testo n&eacute; a chi ha la posta in gioco n&eacute; a chi non ha gli strumenti tecnici. Distingue tre ruoli: <strong>i cittadini fissano i requisiti</strong> (il &laquo;cosa&raquo;, insindacabile); <strong>i tecnici traducono in testo</strong> e devono dimostrare che regge al vaglio della Corte (il &laquo;come&raquo;); <strong>il vaglio pubblico verifica</strong> clausola per clausola, in chiaro. &Egrave; la stessa filosofia dell&rsquo;Assemblea Popolare: i cittadini pongono la domanda e obbligano le istituzioni a rispondere in modo motivato; la competenza scrive e ne risponde.</p>

<div class="box-info">
<strong>In una frase</strong>
Nel breve accettiamo un filo meno di premio in cambio di un sistema che nessuno ha interesse a far saltare &mdash; e le garanzie che oggi chiediamo per gli altri sono quelle che domani varranno per noi. Una legge elettorale &egrave; legittima solo se sopravvive al test dell&rsquo;amico e del nemico, nel merito e nel metodo.
</div>

</article>
'''


# -*- coding: utf-8 -*-
# Incollare SUBITO SOPRA la riga  ART = {  in pubblica_articolo.py
# e impostare 'body' : BODY_PENSATTIVO

BODY_PENSATTIVO = '''
<style>
.pa-hero-img{display:block;max-width:300px;width:60%;margin:0 auto 28px;border-radius:18px;box-shadow:0 10px 30px rgba(0,0,0,.15)}
.pa-lead{font-size:1.12em!important;color:#8a4e00!important;font-weight:600}
.pa-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:20px;margin:28px 0}
.pa-card{border:1px solid #f0e6d3;border-radius:14px;overflow:hidden;background:#fff;text-decoration:none;display:flex;flex-direction:column;transition:transform .15s,box-shadow .15s}
.pa-card:hover{transform:translateY(-3px);box-shadow:0 10px 26px rgba(0,0,0,.10)}
.pa-card img{width:100%;height:150px;object-fit:cover;display:block}
.pa-card .b{padding:14px 16px}
.pa-card .cat{font-family:montserrat,sans-serif;font-size:.7em;font-weight:900;letter-spacing:1.5px;text-transform:uppercase;color:#e8900a;margin-bottom:5px}
.pa-card .t{font-family:merriweather,serif;font-size:1em;color:#333;line-height:1.4;font-weight:700}
</style>

<article class="article-wrap">

<img class="pa-hero-img" src="images/pensattivo-astensionismo.webp" alt="PensAttivo, la mascotte aliena di Partecipazione Attiva">

<p class="pa-lead">Avrai gi&agrave; visto questo omino verde in giro per il sito. &Egrave; ora di presentarlo: si chiama <strong>PensAttivo</strong>, e s&igrave;, &egrave; un alieno.</p>

<h2>Perch&eacute; proprio un alieno</h2>
<p>Immagina un marziano appena atterrato in Italia. Osserva gli umani discutere di politica e resta perplesso: molti non guardano <em>cosa</em> si propone, ma <em>chi</em> lo propone. Se lo dice la mia squadra &egrave; giusto; se lo dice l&rsquo;altra &egrave; sbagliato &mdash; a prescindere. Come tifare per una maglietta invece che per un&rsquo;idea.</p>
<p>PensAttivo non capisce questo tifo, perch&eacute; viene da fuori. E proprio perch&eacute; viene da fuori vede una cosa semplice che a noi, presi dalla partita, spesso sfugge: <strong>una proposta &egrave; buona o cattiva per quello che dice, non per la casacca di chi la firma.</strong></p>

<div class="box-info">
<strong>&#x1F47D; Il punto di vista dell&rsquo;alieno</strong>
Chi vuole cambiare le cose in modo giusto, senza tifoseria di squadra, alla fine assomiglia a un marziano: guarda gli stessi fatti che vediamo tutti, ma senza il filtro del &laquo;da che parte stai&raquo;. &Egrave; scomodo, a volte fa sorridere. Ma &egrave; l&rsquo;unico sguardo che non ti frega.
</div>

<h2>Non &egrave; solo una simpatica mascotte</h2>
<p>Dietro la battuta c&rsquo;&egrave; il metodo di Partecipazione Attiva. Lo stesso sguardo &laquo;da fuori&raquo; di PensAttivo &egrave; il criterio con cui valutiamo ogni battaglia: <strong>la accetteresti anche se a governare fosse chi non voti?</strong> Se una regola ti va bene solo quando comanda la tua parte, non &egrave; una regola giusta: &egrave; un&rsquo;arma. Se invece regge comunque &mdash; con l&rsquo;amico e con l&rsquo;avversario &mdash; allora &egrave; solida.</p>
<p>Ecco perch&eacute; PensAttivo compare accanto ai nostri temi: RC Auto, sanit&agrave;, legge elettorale, astensionismo. Non &egrave; un logo decorativo. &Egrave; il promemoria, in forma di alieno verde, che su ogni questione proviamo a ragionare cos&igrave;: guardando i fatti, non le bandiere.</p>

<h2>La regola di PensAttivo</h2>
<p>Se dovessimo riassumere il personaggio in una frase, sarebbe questa:</p>

<div class="box-comunicato">
<div class="label">&#x1F47D; In una frase</div>
<p>Prima di dire &laquo;giusto&raquo; o &laquo;sbagliato&raquo;, togliti la maglietta della squadra e guarda i fatti da alieno. Poi decidi.</p>
</div>

<h2>Dove trovi PensAttivo</h2>
<p>Il nostro alieno ha gi&agrave; preso posizione su diverse battaglie. Ecco dove lo trovi al lavoro:</p>

<div class="pa-grid">
<a class="pa-card" href="rcauto-neopatentati-giugno2026.html">
  <img loading="lazy" src="images/pensattivo-rcauto.webp" alt="PensAttivo e la RC Auto">
  <div class="b"><div class="cat">RC Auto</div><div class="t">Perch&eacute; a Napoli si paga di pi&ugrave; a parit&agrave; di rischio</div></div>
</a>
<a class="pa-card" href="stabilicum-aula-camera-giugno2026.html">
  <img loading="lazy" src="images/pensattivo-stabilicum.webp" alt="PensAttivo e la riforma elettorale">
  <div class="b"><div class="cat">Riforma elettorale</div><div class="t">Cosa cambia per chi vota con la nuova legge</div></div>
</a>
<a class="pa-card" href="sanitapubblica.html">
  <img loading="lazy" src="images/pensattivo-sanita.webp" alt="PensAttivo e la sanit&agrave; pubblica">
  <div class="b"><div class="cat">Sanit&agrave; pubblica</div><div class="t">Liste d&rsquo;attesa e diritto alle cure</div></div>
</a>
<a class="pa-card" href="astensionismo.html">
  <img loading="lazy" src="images/pensattivo-astensionismo.webp" alt="PensAttivo e l&rsquo;astensionismo">
  <div class="b"><div class="cat">Astensionismo</div><div class="t">Perch&eacute; sempre meno persone vanno a votare</div></div>
</a>
</div>

<p>PensAttivo continuer&agrave; a spuntare accanto alle nostre battaglie. Ogni volta che lo vedi, &egrave; un invito: <strong>guarda i fatti, non la maglietta.</strong></p>

</article>
'''

# ============================== CONFIG ARTICOLO =============================
# Incollare SUBITO SOPRA la riga  ART = {  in pubblica_articolo.py
# e impostare 'body' : BODY_CAVALLEGGERI

BODY_CAVALLEGGERI = '''
<style>
.pa-hero-img{display:block;max-width:100%;border-radius:18px;box-shadow:0 10px 30px rgba(0,0,0,.15);margin:0 0 28px}
.pa-lead{font-size:1.12em!important;color:#8a4e00!important;font-weight:600}
.pa-fig{margin:32px 0}
.pa-fig img{width:100%;border-radius:14px;box-shadow:0 6px 20px rgba(0,0,0,.12)}
.pa-fig figcaption{font-family:montserrat,sans-serif;font-size:.82em;color:#9c5b00;margin-top:10px;text-align:center;font-style:italic}
.pa-box{background:#fff8ee;border:2px solid #ffd580;border-radius:16px;padding:24px 28px;margin:28px 0}
.pa-box h3{font-family:montserrat,sans-serif;color:#9c5b00;font-size:1em;font-weight:800;text-transform:uppercase;letter-spacing:.5px;margin:0 0 10px}
</style>

<article class="article-wrap">

<img class="pa-hero-img" src="images/cavalleggeri-museo.webp" alt="Rendering del progetto: corridoio di murales lungo Via Marco Polo a Cavalleggeri d'Aosta, Fuorigrotta">

<p class="pa-lead">Un rione di Fuorigrotta pu&ograve; diventare un museo a cielo aperto &mdash; e con l&rsquo;America&rsquo;s Cup 2027 alle porte, il momento &egrave; adesso.</p>

<p>Partecipazione Attiva propone al Comune di Napoli e alla Municipalit&agrave; 10 un progetto di rigenerazione urbana attraverso l&rsquo;arte: trasformare Via Marco Polo e il Rione Cavalleggeri d&rsquo;Aosta in un percorso di murales che racconti l&rsquo;identit&agrave; del quartiere, ne rafforzi il decoro e la sicurezza percepita, e lo colleghi idealmente al waterfront di Bagnoli, a due passi dalla fermata della Linea 2.</p>

<div class="pa-fig">
<img src="images/cavalleggeri-oggi.webp" alt="Un edificio reale di Via Marco Polo con muro cieco, oggi">
<figcaption>Oggi: facciate cieche e anonime lungo un asse ad altissimo passaggio pedonale &mdash; scuole, negozi, la metro a due fermate.</figcaption>
</div>

<h2>Perch&eacute; proprio qui</h2>
<p>Cavalleggeri d&rsquo;Aosta &egrave; tra le zone meglio collegate della citt&agrave;: fermata Linea 2, Cumana, numerose linee di bus, alta concentrazione di scuole e attivit&agrave; di prossimit&agrave;. Un intervento qui ha una ricaduta reale e visibile, non confinata a un pubblico di soli residenti. Il quartiere ha inoltre un patrimonio identitario da raccontare, dalla memoria dell&rsquo;edilizia popolare ai segni della dismessa funivia Fuorigrotta&ndash;Posillipo.</p>

<h2>L&rsquo;occasione: America&rsquo;s Cup 2027</h2>
<p>Nel 2027 Napoli ospiter&agrave; la 38&ordf; edizione dell&rsquo;America&rsquo;s Cup, con le basi dei team a Bagnoli, quartiere immediatamente adiacente. Cavalleggeri d&rsquo;Aosta &egrave; la naturale soglia di accesso tra la metro e il waterfront: un museo diffuso qui estenderebbe i benefici dell&rsquo;evento anche a un quartiere che, come tanti, resta spesso escluso dalle ricadute dirette dei grandi eventi.</p>

<div class="pa-fig">
<img src="images/cavalleggeri-piazza.webp" alt="Rendering della strada pedonalizzata con murale del golfo di Napoli e della funivia">
<figcaption>La visione: strada pedonalizzata, alberi, panchine &mdash; e le facciate che raccontano la memoria del quartiere.</figcaption>
</div>

<h2>Non solo estetica: una leva economica e di servizio</h2>
<p>Il museo diffuso non cancella la vita economica del rione: la valorizza. Il mercato di Via Marco Polo &mdash; commercio popolare vivo e servizio di prossimit&agrave; per le famiglie &mdash; diventa una tappa del percorso, non un elemento da nascondere. Rigenerare qui significa banchi ordinati, spazio curato, pi&ugrave; passaggio: non sgombero del popolare.</p>

<div class="pa-fig">
<img src="images/cavalleggeri-mercato.webp" alt="Rendering del mercato di Via Marco Polo rigenerato, con murale sullo sfondo">
<figcaption>Il mercato di Via Marco Polo in una piazza rigenerata, circondata dalle opere del percorso.</figcaption>
</div>

<div class="pa-box">
<h3>Il nodo burocratico</h3>
<p>I murales sono legalmente manutenzione straordinaria (Consiglio di Stato, sent. 1289/2023): servono permessi edilizi. La Regione Campania finanzia la creativit&agrave; urbana con la L.R. 3/2023 (200.000&euro;/anno), ma per accedervi il Comune di Napoli deve prima adottare un regolamento comunale e iscrivere le superfici nell&rsquo;Albo regionale. &Egrave; il passaggio che chiediamo di sbloccare.</p>
</div>

<p>Il modello a cui guardiamo &egrave; quello sperimentato con successo a Ponticelli dal collettivo INWARD: programmi di creativit&agrave; urbana condotti con la partecipazione delle comunit&agrave; residenti, capaci di trasformare complessi popolari anonimi in distretti artistici e poli di attrazione.</p>

<img src="images/cavalleggeri-fumetto.webp" alt="Fumetto PensAttivo: PensAttivo ti porta a Cavalleggeri" style="width:100%;border-radius:14px;margin:32px 0;box-shadow:0 6px 20px rgba(0,0,0,.12)">

<p class="pa-lead">Nessun quartiere &egrave; di serie B. Il fascicolo completo &egrave; stato presentato al Comune di Napoli, alla Municipalit&agrave; 10 e, per conoscenza, alla Regione Campania.</p>

</article>
'''

BODY_MAPPA = '''
<style>
.pa-lead{font-size:1.12em!important;color:#8a4e00!important;font-weight:600}
.pa-box{background:#fff8ee;border:2px solid #ffd580;border-radius:16px;padding:24px 28px;margin:28px 0}
.pa-cta{background:#fff8ee;border:2px solid #ffd580;border-radius:16px;padding:28px 32px;margin:36px 0;text-align:center}
.pa-cta p{font-family:merriweather,serif;color:#333;font-size:1.1em;font-weight:700;margin-bottom:16px}
.pa-cta a{display:inline-block;background:#e8900a;color:#fff;text-decoration:none;padding:14px 32px;border-radius:50px;font-family:montserrat,sans-serif;font-weight:700;font-size:.95em}
</style>

<p class="pa-lead">C\u2019\u00e8 una frase che in ogni assemblea civica torna sempre, uguale a s\u00e9 stessa: \u201cIl problema \u00e8 che siamo divisi. Bisognerebbe fare rete.\u201d</p>

<p>La si dice, tutti annuiscono, e poi ognuno torna nel proprio gruppo. Alla riunione successiva la frase ricompare, identica. \u00c8 una diagnosi che tutti condividono e che nessuno ha mai tradotto in uno strumento.</p>

<p>Non \u00e8 ipocrisia. \u00c8 che <strong>manca l\u2019infrastruttura</strong>. Non sappiamo nemmeno chi c\u2019\u00e8.</p>

<h2>Il disarmo delle competenze</h2>

<p>Il danno non \u00e8 astratto. Si misura ogni volta che un comitato di cittadini si oppone a una decisione amministrativa e perde.</p>

<p>Chi ha attraversato quelle battaglie lo sa: un gruppo civico non possiede, o possiede solo in parte, gli strumenti di conoscenza che rendano qualificata e fattibile una proposta alternativa. Contestare una delibera richiede dati tecnici, competenze acquisite, capacit\u00e0 di leggere un progetto. Senza quelle, la protesta resta protesta \u2014 e viene archiviata.</p>

<p>Il punto \u00e8 che quelle competenze esistono. C\u2019\u00e8 un ingegnere in pensione a due isolati. C\u2019\u00e8 un\u2019avvocata che si occupa di diritto amministrativo nello stesso quartiere. C\u2019\u00e8 chi sa leggere un bilancio comunale, chi ha lavorato in una ASL, chi conosce l\u2019urbanistica.</p>

<p>Ma le tematiche della cittadinanza attiva richiedono competenze diversificate, che \u00e8 difficile trovare tutte in una sola persona. E quelle persone, semplicemente, <strong>non si trovano</strong>. Non perch\u00e9 si nascondano: perch\u00e9 non c\u2019\u00e8 nessun posto dove guardare.</p>

<h2>Ogni volta si riparte da zero</h2>

<p>La conseguenza \u00e8 uno spreco continuo.</p>

<p>Un gruppo apre una battaglia sulla sanit\u00e0 in una provincia, e non sa che a quaranta chilometri un altro gruppo ha gi\u00e0 raccolto i dati, gi\u00e0 scritto l\u2019esposto, gi\u00e0 incassato il rifiuto e imparato dove stava l\u2019errore. Un comitato si costituisce contro una delibera, e ignora che nella stessa regione c\u2019\u00e8 chi quella delibera l\u2019ha gi\u00e0 impugnata.</p>

<p>Nel frattempo, chi ha il potere di decidere non ha questo problema. Ha uffici, consulenti, banche dati, continuit\u00e0. <strong>La disparit\u00e0 non \u00e8 solo di forza: \u00e8 di organizzazione.</strong></p>

<h2>Cosa abbiamo costruito</h2>

<p>Partecipazione Attiva ha una mappa.</p>

<p>Ognuno scrive dove si trova, quali temi gli stanno a cuore e quali competenze pu\u00f2 mettere a disposizione. Poi si cerca \u2014 per tema, per competenza, per luogo \u2014 e si trova chi si sta battendo per le stesse cose l\u00ec vicino. Cittadini singoli e associazioni, in Italia e nel mondo.</p>

<p><strong>Non \u00e8 un tesseramento.</strong> Entrare nella mappa non \u00e8 iscriversi a Partecipazione Attiva: non c\u2019\u00e8 quota, non c\u2019\u00e8 adesione, non si rinuncia alla propria sigla n\u00e9 alla propria autonomia. La mappa l\u2019abbiamo costruita noi e ne paghiamo i costi, ma \u00e8 uno spazio comune.</p>

<p>Chi entra resta esattamente quello che era. In pi\u00f9, <strong>diventa trovabile</strong>.</p>

<h2>Le persone, non i dati</h2>

<p>Una precisazione che conta, perch\u00e9 sappiamo che \u00e8 la prima obiezione.</p>

<p>Sulla mappa compaiono solo il nome con l\u2019iniziale del cognome \u2014 o il nome dell\u2019associazione \u2014 il comune, i temi, le competenze e la descrizione che ciascuno scrive di s\u00e9. <strong>L\u2019email non \u00e8 mai pubblica.</strong> Il punto sulla mappa \u00e8 il centro del comune, mai l\u2019indirizzo di casa: <strong>non usiamo il GPS</strong>.</p>

<p>Se qualcuno vuole mettersi in contatto, manda un messaggio. Chi lo riceve legge, valuta e decide: solo se accetta, i due indirizzi vengono scambiati. Chi non risponde non subisce nulla, e chi ha scritto non avr\u00e0 mai il suo recapito.</p>

<p>I dati stanno su server europei e <strong>si cancellano con un click</strong>, in qualsiasi momento.</p>

<h2>Perch\u00e9 lo facciamo</h2>

<p>Il nostro Manifesto, nel 2022, si proponeva di:</p>

<blockquote style="border-left:4px solid #e8900a;padding:18px 24px;margin:32px 0;background:#fff8ee;border-radius:0 12px 12px 0;font-family:merriweather,serif;font-style:italic;color:#5a3200;font-size:1.08em;line-height:1.8">
\u201cporre in atto azioni pubbliche di superamento dell\u2019individualismo, favorendo una cooperazione che permetta di creare quella massa critica e rete di condivisione, per consentire al gruppo di ottenere risultati solidali.\u201d
</blockquote>

<p>La Mappa \u00e8 quella frase resa strumento.</p>

<p>Serve massa critica: con venti nomi resta un esercizio. Con duecento, cambia il modo in cui ci si muove. Ma il primo passo non lo pu\u00f2 fare un movimento \u2014 lo fanno le persone, una alla volta.</p>

<div class="pa-cta">
<p>Entra nella Mappa. Cerca chi ti somiglia. Cominciamo a contarci.</p>
<a href="mappa.html">\U0001F5FA\ufe0f Vai alla Mappa</a>
</div>
'''

BODY_STABILICUM_LUGLIO = '''
<style>
.pa-lead{font-size:1.12em!important;color:#8a4e00!important;font-weight:600}
.pa-cta{background:#fff8ee;border:2px solid #ffd580;border-radius:16px;padding:28px 32px;margin:36px 0;text-align:center}
.pa-cta p{font-family:merriweather,serif;color:#333;font-size:1.1em;font-weight:700;margin-bottom:16px}
.pa-cta a{display:inline-block;background:#e8900a;color:#fff;text-decoration:none;padding:14px 32px;border-radius:50px;font-family:montserrat,sans-serif;font-weight:700;font-size:.95em}
</style>

<p class="pa-lead">Da marted&igrave; 14 luglio l&rsquo;Aula della Camera comincia a votare la nuova legge elettorale. La chiamano Stabilicum. Le opposizioni la chiamano Melonellum. Il nome cambia poco: quello che conta &egrave; cosa fa.</p>

<p>E in questi giorni tutto ruota attorno a una parola: preferenze.</p>

<p>Il racconto che arriva ai cittadini &egrave; semplice. Fratelli d&rsquo;Italia vuole restituirti il potere di scegliere il tuo deputato. Forza Italia e la Lega non vogliono. &Egrave; una battaglia per la democrazia.</p>

<p><strong>Guardiamo i fatti, non la maglietta.</strong></p>

<h2>La preferenza che non &egrave; una preferenza</h2>

<p>L&rsquo;emendamento presentato da Fratelli d&rsquo;Italia, Noi Moderati e UDC prevede un capolista bloccato &mdash; cio&egrave; scelto dal partito &mdash; e sotto di lui sei candidati, tra cui potrai indicare fino a tre preferenze.</p>

<p>Sembra un passo avanti. Ma leggiamo cosa succede davvero quando si contano i voti.</p>

<p>Chi tra i candidati non bloccati prende pi&ugrave; preferenze pu&ograve; essere eletto solo se in quel collegio il partito elegge pi&ugrave; di un candidato. Se ne elegge uno solo, va al capolista &mdash; a prescindere da quante preferenze abbiano preso gli altri.</p>

<p>Ora, la domanda concreta: in quanti collegi un partito elegge pi&ugrave; di un deputato?</p>

<p>In pochi. Nella grande maggioranza dei collegi plurinominali, un partito di medie dimensioni elegge un solo candidato. E quel candidato &egrave; il capolista.</p>

<p>Il che significa: <strong>nella maggior parte dei casi, la tua preferenza non sposta nulla</strong>. Il deputato lo ha gi&agrave; scelto la segreteria. Tu puoi tracciare tutte le X che vuoi.</p>

<p>Non &egrave; una preferenza. &Egrave; l&rsquo;ombra di una preferenza.</p>

<h2>Perch&eacute; litigano davvero</h2>

<p>Se il litigio non &egrave; sul tuo diritto di scegliere, su cosa &egrave;?</p>

<p><strong>Sui soldi e sui seggi.</strong></p>

<p>Lega e Forza Italia sono contrarie per una ragione che nessuno dei loro dirigenti dir&agrave; mai a un microfono: con i sondaggi attuali, i loro candidati sanno gi&agrave; di non avere concrete possibilit&agrave; di essere eletti. E fare campagna con le preferenze &egrave; costoso: si parla di decine di migliaia di euro, e per i candidati pi&ugrave; ricchi si arriva a centinaia. Chi non pu&ograve; spendere, non compete.</p>

<p>Forza Italia, ufficialmente, adduce un&rsquo;altra ragione: il rischio di infiltrazioni della criminalit&agrave; organizzata in alcune aree. &Egrave; un argomento serio, in astratto. Ma nessuno spiega perch&eacute; lo stesso rischio non valga per le elezioni regionali ed europee, dove le preferenze ci sono da sempre.</p>

<p>Fratelli d&rsquo;Italia le vuole per ragioni altrettanto poco nobili: Meloni le ha promesse per anni, e ora che la legge la scrive lei non pu&ograve; fare marcia indietro senza perdere la faccia &mdash; anche perch&eacute; Vannacci la incalza da destra.</p>

<p>E c&rsquo;&egrave; il ricatto, che &egrave; la parte pi&ugrave; istruttiva. Se l&rsquo;emendamento sulle preferenze cade, Fratelli d&rsquo;Italia minaccia di tornare al testo base: premio di maggioranza alla lista pi&ugrave; votata, non alla coalizione. Tradotto: FdI prende tutto, e a Lega e Forza Italia non resta un seggio blindato.</p>

<p><strong>Il cittadino, in questo calcolo, non compare mai.</strong></p>

<h2>Il motivo tecnico che non ti dicono</h2>

<p>C&rsquo;&egrave; un&rsquo;ultima ragione per cui le preferenze fanno comodo, e riguarda un&rsquo;aula diversa da quella di Montecitorio.</p>

<p>Un sistema interamente a liste bloccate rischia grosso davanti alla Corte Costituzionale. Non &egrave; una previsione: &egrave; gi&agrave; successo. L&rsquo;Italicum &mdash; la legge di Renzi, che a questa somigliava &mdash; fu bocciato dalla Consulta nel 2017 proprio su quel terreno.</p>

<p>Inserire un simulacro di preferenza serve anche a questo: blindare la legge da un possibile siluro della Corte.</p>

<p>Il che spiega perch&eacute; la preferenza proposta sia congegnata come &egrave;: <strong>abbastanza da poter dire che c&rsquo;&egrave;, troppo poco perch&eacute; cambi qualcosa</strong>.</p>

<h2>Cosa succede in Aula</h2>

<p>Da marted&igrave; la Camera vota. Si comincia con le pregiudiziali di costituzionalit&agrave; sollevate dalle opposizioni.</p>

<p>Poi, quasi certamente, si passa allo scrutinio segreto &mdash; il regolamento lo prevede per le materie elettorali. &Egrave; il momento in cui i deputati votano senza che il partito sappia come. E in cui si scopre quanti, dentro la maggioranza, la pensano diversamente da chi li comanda.</p>

<p>Anche dentro Fratelli d&rsquo;Italia, viene riferito, non tutti sono d&rsquo;accordo.</p>

<p>Alle 18, davanti a Montecitorio, ci sar&agrave; la piazza convocata da Riccardo Magi &mdash; la &ldquo;Notte della democrazia&rdquo; &mdash; con Conte, Fratoianni e Bonelli.</p>

<h2>Le cose serie di cui nessuno parla</h2>

<p>Mentre l&rsquo;attenzione &egrave; tutta sulle preferenze, nella stessa legge passano cose che riguardano milioni di persone.</p>

<p><strong>Il voto ai fuorisede.</strong> Un emendamento della maggioranza permetterebbe a chi studia o lavora lontano dalla residenza di votare dov&rsquo;&egrave;. Riguarderebbe circa cinque milioni di cittadini, che oggi per votare devono pagarsi un viaggio. &Egrave; una misura giusta, chiesta da anni. Ma il Partito Democratico sostiene che cos&igrave; com&rsquo;&egrave; scritta sia troppo rigida &mdash; un bluff. Su questo varrebbe la pena litigare.</p>

<p><strong>La circoscrizione Estero</strong>, ridotta da quattro a due ripartizioni per la Camera e a una sola per il Senato. Milioni di italiani residenti all&rsquo;estero, rappresentati da un numero di seggi invariato ma su aree geografiche enormemente pi&ugrave; grandi.</p>

<p><strong>Le firme per presentarsi.</strong> Un emendamento esenta dalla raccolta firme i partiti che a dicembre 2025 avevano un gruppo parlamentare. Chi &egrave; nato dopo &mdash; o chi viene da fuori &mdash; le firme le raccoglie. Chi c&rsquo;era gi&agrave;, no.</p>

<p>Quest&rsquo;ultima merita una riflessione. Una legge elettorale scritta da chi &egrave; in Parlamento, che rende pi&ugrave; facile restarci a chi c&rsquo;&egrave; gi&agrave; e pi&ugrave; difficile entrare a chi non c&rsquo;&egrave;.</p>

<h2>La domanda che resta</h2>

<p>Qualunque sia l&rsquo;esito del voto di questa settimana &mdash; preferenze s&igrave;, preferenze no, preferenze finte &mdash; una cosa non cambia.</p>

<p>Chi decide i candidati? Le segreterie.</p>

<p>Chi decide chi guida il Paese? Un premio di maggioranza che scatta al 42%, assegnando 70 seggi alla Camera e 35 al Senato a chi arriva primo.</p>

<p>E il cittadino? Il cittadino sceglie tra liste che qualcun altro ha compilato, per un premier che qualcun altro ha indicato, con una preferenza che nella maggior parte dei casi non sposter&agrave; nulla.</p>

<p>Poi torna a casa, e per cinque anni non gli viene chiesto pi&ugrave; niente.</p>

<p><strong>Questo &egrave; il punto che nessuno, in questa settimana di grande agitazione, sta discutendo. E non &egrave; una questione di destra o di sinistra: &egrave; una questione di chi tiene la penna.</strong></p>

<p style="font-style:italic;font-size:.88em;color:#888;margin-top:28px">Partecipazione Attiva segue l&rsquo;iter dello Stabilicum e sostiene il ricorso pendente in Cassazione contro il Rosatellum, la cui udienza &egrave; fissata per il 29 ottobre.</p>

<div class="pa-cta">
<p>Ti occupi di questo tema? Mettiti sulla mappa e trova chi se ne occupa vicino a te.</p>
<a href="mappa.html">\U0001F5FA\ufe0f Vai alla Mappa</a>
</div>
'''

BODY_NOTTE_DEMOCRAZIA = '''
<style>
.pa-lead{font-size:1.12em!important;color:#8a4e00!important;font-weight:600}
.pa-fig{margin:32px 0}
.pa-fig img{width:100%;border-radius:14px;box-shadow:0 6px 20px rgba(0,0,0,.12)}
.pa-fig figcaption{font-family:montserrat,sans-serif;font-size:.82em;color:#9c5b00;margin-top:10px;text-align:center;font-style:italic}
.pa-event{background:#8a4e00;color:#fff;border-radius:16px;padding:26px 30px;margin:32px 0;text-align:center}
.pa-event .tit{font-family:montserrat,sans-serif;font-weight:900;letter-spacing:1px;font-size:1.15em;margin-bottom:12px}
.pa-event p{color:#fff!important;margin:6px 0}
.pa-cta{background:#fff8ee;border:2px solid #ffd580;border-radius:16px;padding:28px 32px;margin:36px 0;text-align:center}
.pa-cta p{font-family:merriweather,serif;color:#333;font-size:1.1em;font-weight:700;margin-bottom:16px}
.pa-cta a{display:inline-block;background:#e8900a;color:#fff;text-decoration:none;padding:14px 32px;border-radius:50px;font-family:montserrat,sans-serif;font-weight:700;font-size:.95em}
</style>

<p class="pa-lead">Oggi, marted&igrave; 14 luglio, la Camera comincia a votare la nuova legge elettorale. Il centrodestra la chiama Stabilicum. Le opposizioni la chiamano Melonellum.</p>

<p>Stasera Partecipazione Attiva sar&agrave; in piazza Montecitorio, insieme ad altre associazioni e movimenti, per la Notte della Democrazia.</p>

<p>Dalle 18, punto stampa. A seguire, veglia con talk, musica e flash mob.</p>

<p>Il nostro portavoce <strong>Luigi Spanu</strong> sar&agrave; presente con i volantini del movimento, per riprendere la manifestazione e rilasciare interviste.</p>

<h2>Perch&eacute; ci siamo</h2>

<p>Non &egrave; una questione di schieramento. &Egrave; una questione di chi tiene la penna.</p>

<p>Questa mattina abbiamo pubblicato l&rsquo;analisi di cosa la Camera sta davvero votando: una preferenza che, nella maggior parte dei collegi, non sposterebbe nulla, perch&eacute; il seggio andrebbe comunque al capolista scelto dalla segreteria.</p>

<p><a href="preferenze-stabilicum-luglio2026.html">La preferenza che non ti fa scegliere</a></p>

<p>Ma il problema non &egrave; solo quello.</p>

<h3>Un premierato mascherato da legge elettorale</h3>

<p>Le liste dovranno indicare, al momento del deposito del contrassegno, il nome del candidato Presidente del Consiglio. <strong>Non &egrave; una legge elettorale: &egrave; una modifica di fatto della forma di governo</strong>, ottenuta senza passare da una riforma costituzionale &mdash; e quindi senza il referendum che la Costituzione prevede.</p>

<p>L&rsquo;articolo 92 della Costituzione affida al Presidente della Repubblica la nomina del Presidente del Consiglio. Indicare il premier sulla scheda comprime quella prerogativa senza dirlo apertamente.</p>

<h3>Liste bloccate</h3>

<p>Il cittadino vota un simbolo. I nomi li hanno gi&agrave; scelti le segreterie.</p>

<p>&Egrave; esattamente il meccanismo che la Corte Costituzionale, con la sentenza 1/2014, dichiar&ograve; illegittimo per il Porcellum:</p>

<blockquote style="border-left:4px solid #e8900a;padding:18px 24px;margin:32px 0;background:#fff8ee;border-radius:0 12px 12px 0;font-family:merriweather,serif;font-style:italic;color:#5a3200;font-size:1.08em;line-height:1.8">
&ldquo;coartano la libert&agrave; di scelta degli elettori nell&rsquo;elezione dei propri rappresentanti in Parlamento&rdquo; &mdash; Corte Costituzionale, sentenza n. 1/2014
</blockquote>

<p><strong>Dodici anni dopo, siamo ancora qui.</strong></p>

<h3>Chi c&rsquo;&egrave; gi&agrave; dentro, ci resta pi&ugrave; facilmente</h3>

<p>Un emendamento esenta dalla raccolta firme i partiti che a dicembre 2025 avevano un gruppo parlamentare. Chi &egrave; nato dopo, o viene da fuori, le firme le raccoglie &mdash; e in Italia il numero richiesto &egrave; tra i pi&ugrave; alti d&rsquo;Europa.</p>

<p>Una legge elettorale scritta da chi &egrave; in Parlamento, che rende pi&ugrave; facile restarci a chi c&rsquo;&egrave; gi&agrave;.</p>

<h3>Il voto ai fuorisede, all&rsquo;ultimo momento</h3>

<p>Circa cinque milioni di elettori vivono lontano dalla residenza per studio, lavoro o cura. Per votare devono pagarsi un viaggio: <strong>il 5% degli elettori affronta oltre quattro ore tra andata e ritorno</strong>. L&rsquo;Italia &egrave; l&rsquo;unico grande Paese europeo senza una legge stabile sul voto fuorisede.</p>

<p>L&rsquo;emendamento della maggioranza &egrave; arrivato all&rsquo;ultimo momento, dopo essere stato assente dalle versioni precedenti. Ed &egrave; scritto in modo cos&igrave; rigido &mdash; dicono le opposizioni &mdash; da rischiare di non funzionare davvero.</p>

<p>Su questo varrebbe la pena litigare. Invece si litiga su una preferenza che non fa scegliere.</p>

<h2>Non basta dire no</h2>

<p>E qui va detta una cosa che non far&agrave; piacere a nessuno.</p>

<p><strong>Respingere il Melonellum non basta.</strong> Perch&eacute; il Rosatellum oggi in vigore &egrave; altrettanto incostituzionale, e altrettanto pericoloso: le liste bloccate ci sono gi&agrave;, il voto congiunto pure, le pluricandidature anche.</p>

<p>Se domani il Melonellum cadesse, torneremmo a votare con una legge che nega esattamente le stesse cose.</p>

<p>Per questo, insieme a Lista Civica Italiana, chiediamo alle forze del cosiddetto campo largo di rendere pubblica adesso la legge elettorale che si impegnano ad approvare in caso di vittoria.</p>

<p><strong>Non dopo il voto. Adesso.</strong></p>

<p>Perch&eacute; una legge elettorale rispettosa della Costituzione &mdash; semplice, breve, comprensibile &mdash; &egrave; il presupposto di tutto il resto. E chi chiede il voto dei cittadini contro una legge che toglie loro la scelta, <strong>ha il dovere di dire con quale legge intende restituirgliela</strong>.</p>

<div class="pa-fig">
<img src="images/volantino-melonellum.webp" alt="Volantino di Partecipazione Attiva e Lista Civica Italiana contro il Melonellum">
<figcaption>Il volantino di Partecipazione Attiva e Lista Civica Italiana, distribuito stasera in piazza.</figcaption>
</div>

<h2>Se non puoi venire a Roma</h2>

<p>C&rsquo;&egrave; comunque una cosa che puoi fare, e servono lo SPID e cinque minuti.</p>

<p>Tre proposte di legge di iniziativa popolare, depositate dall&rsquo;associazione Voto LibEguale, chiedono esattamente ci&ograve; che manca: preferenze vere su nomi prestampati, primarie per tutti i candidati, abolizione delle pluricandidature e del voto congiunto.</p>

<p>L&rsquo;articolo 74 del Regolamento del Senato obbliga a calendarizzarle entro tre mesi. Se le firme arrivassero adesso, l&rsquo;esame cadrebbe mentre lo Stabilicum &egrave; al Senato.</p>

<p>Si firma su <a href="https://votolibeguale.it" target="_blank" rel="noopener">votolibeguale.it</a></p>

<div class="pa-event">
<div class="tit">\u270a NOTTE DELLA DEMOCRAZIA</div>
<p><strong>Marted&igrave; 14 luglio, dalle 18.00</strong></p>
<p>Roma, Piazza Montecitorio</p>
<p>Punto stampa, veglia, talk, musica, flash mob</p>
</div>

<div class="pa-cta">
<p>Ti occupi di questo tema? Mettiti sulla mappa e trova chi se ne occupa vicino a te.</p>
<a href="mappa.html">\U0001F5FA\ufe0f Vai alla Mappa</a>
</div>
'''

ART_NOTTE_DEMOCRAZIA = {
  'slug'         : 'notte-democrazia-montecitorio.html',
  'autore'       : 'pa',
  'data_iso'     : '2026-07-14',
  'data_human'   : '14 luglio 2026',
  'data_badge'   : '14 LUGLIO 2026',
  'lettura_min'  : 4,
  'categoria_hero': '\u270a Mobilitazione',
  'og_image'     : 'images/notte-democrazia.webp',
  'h1'           : 'Stasera siamo a Montecitorio',
  'sottotitolo'  : 'Mentre l\u2019Aula vota lo Stabilicum, Partecipazione Attiva \u00e8 in piazza con la Notte della Democrazia. Il nostro portavoce Luigi Spanu sar\u00e0 presente dalle 18.',
  'meta_desc'    : 'Partecipazione Attiva in piazza Montecitorio per la Notte della Democrazia. No alle liste bloccate, no al premierato mascherato da legge elettorale.',
  'card_cat'     : 'MOBILITAZIONE',
  'card_title'   : 'Stasera siamo a Montecitorio',
  'card_desc'    : 'Mentre l\u2019Aula vota lo Stabilicum, PA \u00e8 in piazza per la Notte della Democrazia. Il portavoce Luigi Spanu presente dalle 18.',
  'ticker_emoji' : '\u270a',
  'ticker_tema'  : 'NOTTE DELLA DEMOCRAZIA',
  'ticker_testo' : 'PA in piazza Montecitorio stasera dalle 18 contro lo Stabilicum \u2014 con il portavoce Luigi Spanu',
  'body'         : BODY_NOTTE_DEMOCRAZIA,
}
# ===========================================================================

BODY_STABILICUM_PREFERENZE = '''
<article class="article-wrap">

<div class="box-info" style="border-left-color:#8a4e00">
<strong>In breve</strong>
La Camera boccia a scrutinio segreto l&rsquo;emendamento della maggioranza sulle preferenze: 188 contrari, 187 favorevoli, manca un solo voto. Il governo resta in carica; il testo torna ora al Senato, dove il voto sar&agrave; palese.
</div>

<p>Ieri pomeriggio, marted&igrave; 14 luglio 2026, la Camera ha bocciato a scrutinio segreto l&rsquo;emendamento della maggioranza sulle preferenze nella nuova legge elettorale. &Egrave; mancato un solo voto: 188 contrari, 187 favorevoli.</p>

<p>L&rsquo;emendamento &mdash; a prima firma Fratelli d&rsquo;Italia, Noi Moderati e UDC &mdash; introduceva un sistema misto con capolista bloccato e fino a tre preferenze in una scheda con sette nomi. Nelle ore precedenti Giorgia Meloni si era esposta in prima persona: aveva chiamato i ministri in aula e, con un post sui social, aveva contestato la richiesta di voto segreto avanzata dalle opposizioni, invitando i parlamentari a &laquo;metterci la faccia&raquo;. Governo e relatori avevano dato parere favorevole. A far mancare i numeri sono stati, secondo i primi conti, una trentina di franchi tiratori interni alla stessa maggioranza.</p>

<p>Subito dopo il voto, i leader delle opposizioni &mdash; in aula e al presidio davanti a Montecitorio &mdash; hanno chiesto compatti le dimissioni della premier. Giuseppe Conte ha invitato Meloni ad aprire la crisi di governo; Elly Schlein ha parlato di un voto contro l&rsquo;arroganza dell&rsquo;esecutivo e di un&rsquo;occasione per dare al Paese un governo capace di affrontare i problemi reali; Nicola Fratoianni ha letto il risultato come una sfiducia sostanziale. Dall&rsquo;aula si sono levati i cori &laquo;elezioni&raquo; e &laquo;dimissioni&raquo;.</p>

<p>Va detto con precisione, per non alimentare equivoci: la bocciatura di un singolo emendamento non fa cadere il governo, che resta in carica. La maggioranza ha gi&agrave; annunciato di voler proseguire &mdash; il ministro Antonio Tajani ha derubricato l&rsquo;accaduto a &laquo;incidente di percorso&raquo; &mdash; e il presidente del Senato Ignazio La Russa ha ricordato che a Palazzo Madama, dove sul punto non &egrave; previsto il voto segreto, il testo potr&agrave; essere corretto. La premier, a caldo, ha commentato con amarezza: &laquo;ha vinto di nuovo la palude&raquo;.</p>

<h2>Partecipazione Attiva al presidio</h2>

<p>All&rsquo;iniziativa era presente anche Partecipazione Attiva, in qualit&agrave; di comitato referendario &mdash; lo stesso che nel 2024 aveva promosso il referendum su questi temi. Il nostro portavoce ha ribadito la posizione del movimento: la nuova legge elettorale, cos&igrave; com&rsquo;&egrave; impostata, rischia di maturare l&rsquo;ennesimo atto di incostituzionalit&agrave;, costringendo poi a inseguirla con iniziative giudiziarie. Il nodo resta quello di sempre, la libert&agrave; di scelta dell&rsquo;elettore: liste e capilista bloccati svuotano il voto, e l&rsquo;emendamento sulle preferenze, per come era congegnato, non lo restituiva davvero ai cittadini.</p>

<div style="max-width:360px;margin:32px auto;aspect-ratio:9/16;border-radius:14px;overflow:hidden;box-shadow:0 10px 30px rgba(0,0,0,.15)">
<iframe src="https://www.youtube.com/embed/Z29yksFdA4k" title="Partecipazione Attiva al presidio davanti a Montecitorio" width="100%" height="100%" style="display:block;border:0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen loading="lazy"></iframe>
</div>

<h2>Cosa succede ora</h2>

<p>L&rsquo;esame della legge &mdash; il cosiddetto &laquo;Stabilicum&raquo;, sistema proporzionale con premio di maggioranza per chi supera maggiormente il 42% dei voti &mdash; prosegue. Con la bocciatura delle preferenze restano le liste bloccate, e la partita si sposta al Senato, dove il voto palese cambia gli equilibri. Partecipazione Attiva continuer&agrave; a seguire il percorso del provvedimento e a vigilare sui profili di costituzionalit&agrave;, come fa dalla stagione referendaria del 2024.</p>

</article>
'''

ART_STABILICUM_PREFERENZE_BOCCIATE = {
  'slug'         : 'stabilicum-preferenze-bocciate-14lug2026.html',
  'autore'       : 'pa',
  'data_iso'     : '2026-07-15',
  'data_human'   : '15 luglio 2026',
  'data_badge'   : '15 LUGLIO 2026',
  'lettura_min'  : 3,
  'categoria_hero': '⚖️ Riforma elettorale',
  'og_image'     : 'images/stabilicum-preferenze-bocciate-14lug2026.jpg',
  'h1'           : 'Legge elettorale, la maggioranza battuta alla Camera sulle preferenze',
  'sottotitolo'  : 'A scrutinio segreto, la Camera boccia per un solo voto l’emendamento sulle preferenze. Le opposizioni chiedono le dimissioni della premier, la maggioranza resta in carica.',
  'meta_desc'    : 'La Camera boccia a scrutinio segreto l’emendamento sulle preferenze nella legge elettorale: 188 contrari, 187 favorevoli. Il resoconto e la posizione di Partecipazione Attiva al presidio di Montecitorio.',
  'card_cat'     : 'RIFORMA ELETTORALE',
  'card_title'   : 'La maggioranza battuta alla Camera sulle preferenze',
  'card_desc'    : 'Bocciato per un solo voto l’emendamento sulle preferenze. PA al presidio di Montecitorio: la nuova legge rischia un altro atto di incostituzionalità.',
  'ticker_emoji' : '⚖️',
  'ticker_tema'  : 'STABILICUM',
  'ticker_testo' : 'la Camera boccia per un voto l’emendamento sulle preferenze, la maggioranza resta in carica',
  'body'         : BODY_STABILICUM_PREFERENZE,
}
# ===========================================================================

BODY_STABILICUM_NOTA_SPANU = '''
<article class="article-wrap">

<p>Ieri, 16 luglio 2026, la Camera ha approvato la nuova legge elettorale — lo Stabilicum — con 217 voti favorevoli, 152 contrari e 2 astenuti, a scrutinio segreto. Il testo passa ora al Senato. Come portavoce nazionale di Partecipazione Attiva voglio dire con chiarezza cosa pensiamo, e perché la questione riguarda ogni cittadino, di qualsiasi orientamento.</p>

<p>Partiamo da un punto che teniamo a non lasciare equivoco: <strong>non siamo contrari alla stabilità di governo</strong>. È un obiettivo legittimo, e chi lo persegue non fa nulla di sbagliato. Il nostro problema è un altro, ed è di metodo prima ancora che di merito.</p>

<p>Una legge elettorale non è una legge come le altre. È la regola con cui i cittadini esercitano la sovranità che la Costituzione affida loro. Per questo non può essere scritta da una sola parte, a proprio vantaggio. E colpisce che l'approvazione sia arrivata a scrutinio segreto, due giorni dopo che la stessa maggioranza, sempre nel segreto dell'urna, aveva affossato per un solo voto le preferenze, con oltre trenta franchi tiratori nelle proprie file. Quando una maggioranza teme i propri stessi voti, il segnale è chiaro: si è scelto di sottrarre ai cittadini la possibilità di scegliere i propri rappresentanti.</p>

<p>Perché è di questo che si tratta. Con le liste bloccate previste dallo Stabilicum, a scegliere gli eletti non sono gli elettori ma le segreterie dei partiti. Non è un dettaglio tecnico: è il cuore del rapporto tra chi vota e chi viene votato.</p>

<p>Ci sono poi altri aspetti su cui vigileremo:</p>

<ul style="font-family:merriweather,serif;font-size:1em;line-height:1.85;color:#333;margin:0 0 24px;padding-left:22px"><li style="margin-bottom:14px">Il <strong>premio di governabilità</strong> che scatta al 42% dei voti — 70 seggi in più alla Camera, 35 al Senato — riporta il sistema verso quei premi che la Corte costituzionale ha già bocciato in passato, con il Porcellum nel 2014 e con parti dell'Italicum nel 2017. La questione di costituzionalità è aperta, e non a caso è già stato annunciato un fronte di ricorsi.</li><li style="margin-bottom:14px">L'<strong>esenzione dalla raccolta firme</strong> riservata a chi aveva un gruppo parlamentare entro il 31 dicembre 2025 favorisce chi è già dentro e alza il muro davanti ai movimenti più recenti. È l'opposto di regole uguali per tutti.</li></ul>

<p>Il percorso non è concluso. Il testo va al Senato, dove può ancora cambiare, e dove la partita sulle preferenze può riaprirsi — questa volta, ci auguriamo, alla luce del sole. Chiediamo che questo passaggio avvenga con il confronto che finora è mancato, e nel rispetto dei tempi: anche dal Quirinale è arrivato il richiamo a non toccare la legge elettorale troppo a ridosso del voto.</p>

<p>Partecipazione Attiva continuerà a seguire l'iter passo dopo passo e a informare i cittadini, come ha fatto dal primo giorno. Su come si vota non esistono spettatori. Riguarda tutti noi.</p>

<p style="font-style:italic;color:#8a4e00;margin-top:32px">Luigi Spanu<br>Portavoce nazionale — Partecipazione Attiva</p>

</article>
'''

ART_STABILICUM_NOTA_SPANU = {
  'slug'         : 'stabilicum-nota-spanu-17lug2026.html',
  'autore'       : 'spanu',
  'data_iso'     : '2026-07-17',
  'data_human'   : '17 luglio 2026',
  'data_badge'   : '17 LUGLIO 2026',
  'lettura_min'  : 3,
  'categoria_hero': '⚖️ Riforma elettorale',
  'og_image'     : 'images/spanu-audizione-stabilicum.webp',
  'h1'           : 'Stabilicum, la nota del portavoce Luigi Spanu: «Le regole del voto non le scrive una parte sola»',
  'sottotitolo'  : 'Dopo l’approvazione a scrutinio segreto alla Camera, il portavoce di Partecipazione Attiva: liste bloccate e premio di maggioranza restano il nodo. Ora il testo passa al Senato.',
  'meta_desc'    : 'La nota del portavoce nazionale Luigi Spanu dopo il sì della Camera allo Stabilicum: una legge elettorale non può essere scritta da una sola parte. Il testo passa ora al Senato.',
  'card_cat'     : 'RIFORMA ELETTORALE',
  'card_title'   : 'La nota del portavoce Luigi Spanu sullo Stabilicum',
  'card_desc'    : 'Dopo il sì della Camera a scrutinio segreto: liste bloccate e premio di maggioranza restano il nodo. Il testo passa al Senato.',
  'ticker_emoji' : '⚖️',
  'ticker_tema'  : 'STABILICUM',
  'ticker_testo' : 'la Camera approva lo Stabilicum a scrutinio segreto, la nota del portavoce Luigi Spanu — ora il testo va al Senato',
  'body'         : BODY_STABILICUM_NOTA_SPANU,
}
# ===========================================================================

BODY_STABILICUM_CREPE = '''
<article class="article-wrap">

<p>Immagina di votare una lista, e che il tuo voto — invece di eleggere chi hai scelto — finisca per rafforzare qualcun altro. Oppure di non poter scegliere nessun nome, perché gli eletti li decide la segreteria del partito. Non è fantapolitica: sono due dei nodi della nuova legge elettorale che la Camera ha appena approvato, lo Stabilicum.</p>

<p>Il testo ora passa al Senato. Ma se il Senato lo confermerà così com'è, la partita si sposterà davanti alla Corte costituzionale. E lì, secondo chi conosce quel terreno, la legge rischia grosso.</p>

<p>A metterlo nero su bianco è l'avvocato Beppe Sarno, in <a href="https://www.criticasociale.net/articolo-primo-piano-it.php?id=57" target="_blank" rel="noopener nofollow">un'analisi su Critica Sociale</a>: sette punti di sospetta incostituzionalità. Sarno è tra i giuristi che hanno affiancato Felice Besostri nelle battaglie che hanno già portato due leggi elettorali davanti alla Consulta — e le hanno viste cadere. Vale la pena tradurre il suo ragionamento in parole semplici, perché parla del peso del voto di ciascuno di noi.</p>

<h2>La Corte queste cose le ha già bocciate</h2>
<p>Non partiamo da zero. Nel 2014, con la sentenza n. 1, la Corte costituzionale bocciò il "Porcellum": premio di maggioranza troppo grande e senza soglia minima, e liste bloccate che nascondevano i candidati agli elettori. Nel 2017, con la sentenza n. 35, dichiarò incostituzionali pezzi dell'"Italicum", tra cui il ballottaggio e il trucco per cui un capolista poteva candidarsi ovunque e poi scegliere dove farsi eleggere.</p>
<p>Lo Stabilicum torna a muoversi sugli stessi terreni. Ecco i più fragili.</p>

<h2>Il premio può essere troppo generoso</h2>
<p>Chi arriva al 42% dei voti riceve 70 deputati e 35 senatori in più. Sempre gli stessi, sia che tu raggiunga appena il 42%, sia che tu sia già vicino alla maggioranza da solo. È un premio "fisso", non tagliato su misura dei seggi che servono davvero a governare. Nel primo caso può non bastare; nel secondo diventa un regalo che gonfia una maggioranza già forte. È qui, nella sproporzione tra mezzo e fine, la crepa più profonda.</p>
<p>Il tetto di 220 deputati e 113 senatori limita i danni, ma non li chiude: se i seggi delle circoscrizioni speciali si sommassero al limite, la maggioranza reale supererebbe quella dichiarata. E c'è un dettaglio non da poco: il premio va anche a una coalizione, che può nascere per incassarlo e sciogliersi il giorno dopo il voto. Si sacrifica la rappresentanza in nome della stabilità, senza garanzia che quella stabilità duri.</p>

<h2>Il tuo voto può andare a chi non hai scelto</h2>
<p>È il punto più tecnico, ed è quello a cui Besostri ha dedicato la vita. La legge somma soglia su soglia: per le liste, per le coalizioni, per il premio. Il rischio concreto è che il voto a una piccola lista sotto soglia non elegga nessuno di quella lista — ma finisca comunque per contribuire al premio della coalizione. In parole povere: il tuo voto non porta in Parlamento chi volevi, però aiuta chi non volevi. Un voto dovrebbe avere un effetto chiaro e prevedibile, non essere spostato per automatismo verso qualcun altro.</p>

<h2>Gli eletti li scegli tu, o il partito?</h2>
<p>Con le liste bloccate, la risposta è: il partito. È il cuore della <a href="stabilicum-nota-spanu-17lug2026.html">nota del nostro portavoce Luigi Spanu</a>. La Corte non ha vietato ogni lista bloccata, ma nel 2014 ha bocciato quelle così lunghe da impedire ai cittadini di sapere chi stanno votando. Il premio peggiora tutto: anche i seggi in più vengono assegnati nell'ordine deciso dagli apparati, e a volte non sai nemmeno in quale territorio scatterà l'elezione.</p>

<h2>Il premier stampato sulla scheda</h2>
<p>Lo Stabilicum mette sulla scheda il nome del candidato premier. In sé non è vietato. Ma l'Italia è una Repubblica parlamentare: il Presidente del Consiglio lo nomina il Capo dello Stato e deve avere la fiducia delle Camere. La norma regge solo se quell'indicazione ha un valore politico, non giuridico. Se invece facesse credere di eleggere direttamente il premier, si cambierebbe di fatto la forma di governo con una legge ordinaria — scavalcando la revisione costituzionale che servirebbe.</p>

<h2>E chi vuole entrare in campo?</h2>
<p>Resta il nodo già segnalato: l'esenzione dalla raccolta firme riservata a chi aveva già un gruppo in Parlamento. Una legge può aiutare chi c'è, ma non può blindare il sistema esistente chiudendo la porta ai movimenti nuovi. Firme numerose, tempi stretti, niente raccolta digitale ed esenzioni "per pochi": messe insieme, toccano princìpi di uguaglianza e libertà di partecipazione.</p>

<h2>Come si arriva alla Corte</h2>
<p>Sarno è realista: non basta un ricorso il giorno dopo la firma della legge. La Consulta pretende un danno concreto e attuale, non solo ipotetico; con le elezioni lontane, un ricorso prematuro verrebbe respinto. La strada solida è un fronte articolato — elettori, nuove formazioni, candidati — sul modello dell'azione che nel 2014 aprì la breccia. Con un limite ancora aperto: manca una tutela rapida, prima del voto, per contestare firme, simboli e ammissione delle liste davanti a un giudice terzo.</p>

<h2>Perché ne parliamo</h2>
<p>Non è tifo per una parte contro l'altra. La legge, avverte Sarno, difficilmente cadrà tutta: più probabile un colpo mirato della Corte sul premio fisso, sulle liste bloccate, sulle candidature multiple, sui voti sotto soglia. Il problema non è una singola norma, ma il modo in cui tutti questi meccanismi si sommano.</p>

<p>E il punto, per noi, è sempre lo stesso: che il voto continui a esprimere liberamente la rappresentanza, e non serva a costruire in anticipo — per automatismi di legge — una maggioranza già decisa e parlamentari scelti dagli apparati. Su come si vota non esistono spettatori. Noi continueremo a seguirlo, passaggio dopo passaggio.</p>

<p style="font-style:italic;font-size:.88em;color:#888;margin-top:28px">Analisi giuridica completa: Beppe Sarno, «Le crepe costituzionali della nuova legge elettorale», <a href="https://www.criticasociale.net/articolo-primo-piano-it.php?id=57" target="_blank" rel="noopener nofollow">Critica Sociale</a>.</p>

</article>
'''

BODY_APE = '''
<style>
.pa-hero-img{display:block;max-width:100%;border-radius:18px;box-shadow:0 10px 30px rgba(0,0,0,.15);margin:0 0 28px}
.pa-lead{font-size:1.12em!important;color:#8a4e00!important;font-weight:600}
.pa-fig{margin:32px 0}
.pa-fig video{width:100%;max-width:480px;display:block;margin:0 auto;border-radius:14px;box-shadow:0 6px 20px rgba(0,0,0,.12)}
.pa-fig figcaption{font-family:montserrat,sans-serif;font-size:.85em;color:#9c5b00;margin-top:14px;text-align:center;font-weight:700;max-width:620px;margin-left:auto;margin-right:auto;line-height:1.5}
.pa-box{background:#fff8ee;border:2px solid #ffd580;border-radius:16px;padding:24px 28px;margin:28px 0}
.pa-box h3{font-family:montserrat,sans-serif;color:#9c5b00;font-size:1em;font-weight:800;text-transform:uppercase;letter-spacing:.5px;margin:0 0 10px}
.pa-tbl{width:100%;border-collapse:collapse;margin:22px 0;font-family:montserrat,sans-serif;font-size:.86em}
.pa-tbl th,.pa-tbl td{border:1px solid #f0e6d3;padding:9px 12px;text-align:left;vertical-align:top}
.pa-tbl thead th{background:#8a4e00;color:#fff;font-weight:700}
.pa-tbl tbody th{background:#fff8ee;color:#8a4e00;font-weight:700}
.pa-stat{display:flex;flex-wrap:wrap;gap:14px;margin:26px 0}
.pa-stat .s{flex:1 1 220px;background:#fff8ee;border-radius:12px;padding:18px 20px}
.pa-stat .n{font-family:merriweather,serif;font-size:1.8em;font-weight:900;line-height:1;color:#8a4e00}
.pa-stat .l{font-size:.82em;color:#555;margin-top:6px;font-family:montserrat,sans-serif;line-height:1.5}
.pa-dl{display:flex;align-items:center;gap:16px;border:2px solid #e8900a;border-radius:14px;padding:20px 22px;margin:30px 0;background:#fff8ee}
.pa-dl .ico{flex:0 0 auto;width:46px;height:46px;border-radius:10px;background:#8a4e00;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:.72em;font-family:montserrat,sans-serif}
.pa-dl .t{flex:1 1 auto;font-family:montserrat,sans-serif;font-size:.84em;color:#555;line-height:1.5}
.pa-dl .t b{color:#8a4e00;display:block;margin-bottom:3px}
.pa-dl a.btn{flex:0 0 auto;background:#e8900a;color:#fff;text-decoration:none;padding:11px 20px;border-radius:50px;font-family:montserrat,sans-serif;font-weight:700;font-size:.84em}
.pa-confini{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin:24px 0}
.pa-confini div{background:#fff8ee;border-left:4px solid #e8900a;border-radius:0 10px 10px 0;padding:16px 18px;font-size:.88em;color:#444;line-height:1.6}
.pa-confini strong{color:#8a4e00;display:block;margin-bottom:4px}
</style>

<article class="article-wrap">

<img class="pa-hero-img" src="images/ape-copertina.webp" alt="APE — Assemblea Popolare Ecumenica: un canale permanente di voce dei cittadini. Angelo Nicotra, Partecipazione Attiva">

<p class="pa-lead">Con APE (Assemblea Popolare Ecumenica), Partecipazione Attiva lancia una nuova idea di Democrazia Partecipativa per rendere i cittadini parte attiva nella gestione politica del nostro Paese.</p>

<p>È la proposta di legge più importante del movimento: una riforma costituzionale che non aggiunge un partito né un candidato, ma uno strumento permanente attraverso cui ogni cittadino può obbligare le istituzioni ad ascoltare e a rispondere. Elaborata da Angelo Nicotra, Presidente di Partecipazione Attiva, ed è oggi proposta ufficiale del movimento.</p>

<div class="pa-fig">
<video controls preload="metadata" playsinline poster="images/ape-copertina.webp">
<source src="video/ape-tocca-a-noi.mp4" type="video/mp4">
Il tuo browser non supporta il video.
</video>
<figcaption>Con APE (Assemblea Popolare Ecumenica), Partecipazione Attiva lancia una nuova idea di Democrazia Partecipativa per rendere i cittadini parte attiva nella gestione politica del nostro Paese.</figcaption>
</div>

<div class="pa-dl">
<div class="ico">PDF</div>
<div class="t"><b>Il documento integrale</b>25 pagine: articolato costituzionale, allegati tecnici, obiezioni e risposte, confronto con le esperienze estere. Approvato dal direttivo.</div>
<a class="btn" href="documenti/APE_Assemblea_Popolare_Ecumenica_v6.8.pdf" target="_blank" rel="noopener">Scarica il PDF</a>
</div>

<h2>Il problema che l'APE vuole risolvere</h2>
<p>Tra un'elezione e l'altra, per cinque anni, il cittadino non ha più voce. La democrazia italiana funziona per delega: si vota, si affida il mandato a chi è eletto, e fino al voto successivo la partecipazione è di fatto sospesa. Il modello ha retto finché esistevano i corpi intermedi — partiti di massa, sindacati, associazioni capillari — che tenevano aperto un canale permanente tra società e istituzioni. Quei corpi si sono dissolti.</p>

<div class="pa-stat">
<div class="s"><div class="n">39,84%</div><div class="l">degli aventi diritto non si è recato alle urne alle politiche del 25 settembre 2022 (36,34% considerando i soli residenti in Italia): il minimo storico assoluto della Repubblica</div></div>
</div>

<p>Non è apatia: gli studi mostrano che è rifiuto consapevole di un sistema percepito come distante e non più influenzabile. L'APE non sostiene che «il sistema ha fallito, quindi va rimpiazzato» — sarebbe una tesi sbagliata e pericolosa. Sostiene qualcosa di più modesto e più solido: manca un meccanismo istituzionale che mantenga viva la voce dei cittadini nel tempo che intercorre tra le elezioni, e che obblighi le istituzioni a prendere posizione su quella voce invece di ignorarla.</p>

<h2>Cos'è l'APE, e cosa non è</h2>
<p>Prima di descrivere cosa fa l'APE, è più importante fissare con precisione cosa l'APE <em>non</em> fa e non potrà mai fare — è proprio da questi confini che dipende la sua legittimità costituzionale.</p>

<div class="pa-confini">
<div><strong>Non legifera.</strong> Non approva leggi, non abroga norme. La funzione legislativa resta integralmente del Parlamento.</div>
<div><strong>Non governa.</strong> Non adotta provvedimenti amministrativi, non nomina, non gestisce risorse pubbliche.</div>
<div><strong>Non vincola il voto del parlamentare.</strong> Nessun suo atto introduce un vincolo di mandato.</div>
<div><strong>Non sostituisce alcun organo.</strong> Non prende il posto del Senato, della Camera, delle Regioni o dei Comuni: è aggiuntiva, non un rimpiazzo.</div>
<div><strong>Non ha carriere né poteri permanenti.</strong> Nessun membro acquisisce posizioni di vantaggio o canali privilegiati.</div>
</div>

<p>La sua forza è procedurale e reputazionale, non giuridico-sanzionatoria. Gli atti dell'Assemblea Popolare producono effetti esclusivamente procedurali: attivano il dovere dell'istituzione destinataria di esaminare l'istanza e di pronunciarsi con relazione motivata e pubblica. Non producono effetti normativi diretti né vincolano nel merito il contenuto delle leggi o i singoli voti parlamentari.</p>

<h2>Il sorteggio, non l'elezione</h2>
<p>I componenti dell'APE sono scelti per sorteggio fra i cittadini, mai per elezione — è la scelta più identitaria del progetto, e anche la più contro-intuitiva. L'elezione, per quanto democratica, produce inevitabilmente ciò che si vuole tenere fuori dall'APE: candidature, campagne, raccolta di consenso, schieramenti, carriere. Il sorteggio, al contrario, produce uno specchio statistico della popolazione: persone comuni che portano il punto di vista reale del Paese, non quello filtrato dagli apparati — lo stesso principio già in uso nei giudici popolari delle Corti d'Assise.</p>
<p>L'estrazione avviene dalle liste elettorali, con stratificazione per età, genere e territorio, così che lo specchio sia fedele. La partecipazione è volontaria nel senso che chi è estratto può rinunciare, ma la base di estrazione è l'intero corpo elettorale, non un registro di volontari.</p>

<h2>Tre livelli orizzontali, nessuna gerarchia</h2>
<p>L'APE si articola su tre livelli — comunale (<strong>APEC</strong>), regionale (<strong>APER</strong>) e nazionale (<strong>APEN</strong>) — ma questi non sono gradini di una scala: nessun livello comanda sull'altro. Sono microfoni accordati ciascuno al proprio interlocutore istituzionale: l'APEC parla al Comune, l'APER alla Regione, l'APEN allo Stato. Un'istanza sale di livello solo quando emerge in modo ricorrente su più territori diversi, o quando riguarda una materia di competenza esclusiva di un livello superiore — mai per decisione discrezionale di un "centro".</p>
<p>Nel canale che porta le istanze territoriali verso il livello nazionale, ogni territorio ha pari rappresentanza, indipendentemente dalla popolazione: è una garanzia contro la discriminazione, non un favore ai piccoli comuni — nessun cittadino deve pesare meno nel farsi ascoltare per il solo fatto di vivere in un luogo meno popoloso.</p>

<h2>Il ciclo dell'istanza: voce, risposta, verifica, referendum</h2>
<p>È il cuore operativo del progetto: come una richiesta nasce dal cittadino, percorre l'APE, raggiunge l'istituzione e ne ottiene una risposta — e cosa succede quando la risposta manca, è negativa, o resta sulla carta.</p>
<ol style="color:#444;line-height:2;padding-left:20px;font-family:merriweather,serif">
<li><strong>Voce.</strong> Il cittadino deposita un'istanza; l'APE competente la riceve, la istruisce e la formalizza.</li>
<li><strong>Dovere di esame.</strong> L'istituzione destinataria ha il dovere di prenderla in carico e di non lasciarla cadere nel silenzio.</li>
<li><strong>Relazione motivata pubblica.</strong> L'istituzione si pronuncia con una relazione pubblica che dice sì o no e ne espone le ragioni.</li>
<li><strong>Verifica dell'attuazione.</strong> Entro un anno, l'istituzione riferisce pubblicamente sullo stato di attuazione di ciò che ha accolto.</li>
<li><strong>In caso di rifiuto o di stallo.</strong> Si apre la via del referendum propositivo: la decisione torna ai cittadini.</li>
</ol>
<p>Il referendum propositivo è la leva dura del sistema — l'unica — attivabile solo a procedimento ordinario esaurito, e costruito in tre stadi: pronuncia parlamentare obbligatoria, raccolta firme a soglia oggettiva se il Parlamento non recepisce, e infine il referendum, valido senza quorum di partecipazione quando i voti favorevoli superano un quarto degli aventi diritto al voto — circa 12,5 milioni di "sì" su un corpo elettorale di 50 milioni: alta, ma raggiungibile da una mobilitazione reale, e immune al boicottaggio per assenteismo che affligge il quorum classico.</p>

<h2>Indennità e permessi di lavoro</h2>
<p>Perché la partecipazione sia davvero aperta a tutti — e non solo a chi può dedicarvi tempo gratuitamente — chi è sorteggiato riceve un'indennità e ha diritto a permessi di lavoro retribuiti. Senza copertura del reddito perduto, l'orizzontalità diventerebbe una finzione: l'assemblea si distorcerebbe verso i ceti abbienti, diventando lo specchio di chi può permetterselo invece che del Paese reale.</p>

<h2>Una proposta distinta: l'abolizione del Senato</h2>
<p>Il progetto include, su un binario separato e indipendente, anche l'abolizione del Senato — una riforma che non dipende in alcun modo dall'esistenza dell'APE, e viceversa. Le due cose restano volutamente slegate: se una delle due proposte si ferma in Parlamento, l'altra prosegue per conto suo.</p>

<h2>Difese contro lo svuotamento e contro il carrozzone</h2>
<p>Chi legge questo progetto ha due timori legittimi e opposti: che l'APE venga svuotata e resa innocua da una maggioranza ostile, oppure che cresca fino a diventare un nuovo carrozzone costoso e autoreferenziale. Una clausola di non-regressione impedisce che una legge ordinaria riduca le garanzie e i poteri di voce dell'APE al di sotto del livello costituzionale. Sul fronte opposto, un Collegio di Garanzia vigila su regolarità del sorteggio, trasparenza e congruità delle risposte — ma non ha potere sanzionatorio proprio: accerta, sospende in via cautelare gli atti viziati, e trasmette all'autorità competente, che è obbligata ad aprire il procedimento e concluderlo con atto motivato.</p>

<h2>I costi, detti con onestà</h2>
<p>Un organo di partecipazione ha un costo reale, dichiarato senza abbellimenti: indennità ai sorteggiati, permessi di lavoro, uffici territoriali, piattaforma digitale, trasparenza in streaming.</p>

<div class="pa-stat">
<div class="s"><div class="n">≈36,2 mln €</div><div class="l">stima annua a regime, per l'intera struttura APEC + APER + APEN, Collegio di Garanzia incluso</div></div>
<div class="s"><div class="n">0,67%</div><div class="l">di quanto costa oggi la sola Presidenza del Consiglio (5,4 miliardi €/anno nel 2025) — e una frazione minima del bilancio statale complessivo</div></div>
<div class="s"><div class="n">9.830</div><div class="l">cittadini sorteggiati in totale nell'ipotesi illustrativa, contro i ~46.000 di impostazioni capillari alternative: un sistema deliberatamente snello</div></div>
</div>

<h2>Cosa insegna il mondo</h2>
<p>Il modello APE non nasce nel vuoto: dialoga con le esperienze di democrazia partecipativa già sperimentate altrove, prendendone i pregi ed evitandone gli errori.</p>

<table class="pa-tbl">
<thead><tr><th>Esperienza</th><th>Cosa insegna all'APE</th></tr></thead>
<tbody>
<tr><th>Irlanda — Citizens' Assembly (2016-2018)</th><td>Un'assemblea di cittadini sorteggiati può affrontare temi divisivi e produrre proposte che il sistema recepisce. Conferma la praticabilità del sorteggio.</td></tr>
<tr><th>Belgio — Ostbelgien (dal 2019)</th><td>Primo Consiglio dei cittadini permanente per legge, con dovere delle istituzioni di rispondere e di rendicontare l'attuazione a un anno.</td></tr>
<tr><th>Francia — Convention Citoyenne (2019-2020)</th><td>Lezione cautelativa: raccogliere la voce e poi disattenderla senza risposta chiara la fa fallire. Da qui l'obbligo di relazione motivata, la verifica a un anno e il referendum come ultima istanza.</td></tr>
<tr><th>Italia — giudici popolari</th><td>Il sorteggio per una funzione pubblica delicata è già nel nostro ordinamento e funziona. L'APE ne estende il principio.</td></tr>
</tbody>
</table>

<p>Va detto con chiarezza cosa la Convention Citoyenne francese dimostra e cosa no: non dimostra che il sorteggio non funziona — dimostra che il sorteggio senza obbligo di risposta e senza sbocco è teatro. L'APE aggiunge esattamente le cose che alla Francia mancavano.</p>

<div class="pa-dl">
<div class="ico">PDF</div>
<div class="t"><b>Leggi il progetto completo</b>Articolato costituzionale integrale, i 15 confronti con le obiezioni più dure, il dettaglio dei costi e il cronoprogramma.</div>
<a class="btn" href="documenti/APE_Assemblea_Popolare_Ecumenica_v6.8.pdf" target="_blank" rel="noopener">Scarica il PDF</a>
</div>

<h2>La Rete APE</h2>
<p>Partecipazione Attiva ha aperto una rete che invita altre associazioni, movimenti e comitati civici a condividere questi principi, con peso paritario per ogni soggetto aderente: nessuna gerarchia tra chi aderisce, indipendentemente dalla dimensione o dalla storia di ciascuno.</p>
<p><a href="rete-ape.html" style="color:#9c5b00;font-weight:700">→ Scopri la Rete APE e come aderire</a></p>

<div class="pa-box">
<h3>Il documento, in una frase</h3>
<p style="color:#555;font-size:.92em;line-height:1.7;margin:0">L'APE non promette che le proposte dei cittadini vengano approvate — sarebbe falso. Promette qualcosa di più solido e verificabile: che nessuna proposta possa essere diluita o sepolta nel silenzio, che ciò che è accolto sia poi verificato in pubblico, e che chi è respinto abbia una via d'uscita reale.</p>
</div>

<p class="pa-lead">Non un salvatore. Noi. I leader di noi stessi. Il documento integrale, con l'articolato costituzionale completo e tutte le garanzie, è disponibile per il download in questa pagina.</p>

</article>
'''

ART_STABILICUM_CREPE = {
  'slug'         : 'stabilicum-crepe-costituzionali-17lug2026.html',
  'autore'       : 'pa',
  'data_iso'     : '2026-07-17',
  'data_human'   : '17 luglio 2026',
  'data_badge'   : '17 LUGLIO 2026',
  'lettura_min'  : 5,
  'categoria_hero': '⚖️ Riforma elettorale',
  'og_image'     : 'images/pensattivo-stabilicum.webp',
  'h1'           : 'Stabilicum, la legge che rischia la bocciatura: cosa dice chi la porterà davanti alla Corte',
  'sottotitolo'  : 'Un’analisi giuridica individua sette profili di sospetta incostituzionalità nel testo approvato dalla Camera. Il testo passa ora al Senato, in attesa del giudizio della Consulta.',
  'meta_desc'    : 'Sette profili di incostituzionalità nello Stabilicum secondo l’avvocato Beppe Sarno: premio fisso, liste bloccate, firme, premierato di fatto.',
  'card_cat'     : 'RIFORMA ELETTORALE',
  'card_title'   : 'Stabilicum, la legge che rischia la bocciatura',
  'card_desc'    : 'Un’analisi giuridica individua sette profili di incostituzionalità nello Stabilicum. Il testo passa ora al Senato.',
  'ticker_emoji' : '⚖️',
  'ticker_tema'  : 'STABILICUM',
  'ticker_testo' : 'un’analisi giuridica individua sette profili di incostituzionalità nello Stabilicum prima del passaggio al Senato',
  'body'         : BODY_STABILICUM_CREPE,
}
# ===========================================================================

# --- ART precedente, tenuto per storia ---
ART_APE = {
  'slug'         : 'ape.html',
  'autore'       : 'nicotra',
  'data_iso'     : '2026-07-22',
  'data_human'   : '22 luglio 2026',
  'data_badge'   : '22 LUGLIO 2026',
  'lettura_min'  : 9,
  'categoria_hero': '\U0001F41D Proposta di Legge',
  'og_image'     : 'images/ape-og.jpg',
  'h1'           : 'APE — Assemblea Popolare Ecumenica',
  'sottotitolo'  : 'La proposta di Partecipazione Attiva per un canale permanente di voce dei cittadini, oltre la democrazia delegativa.',
  'meta_desc'    : 'Con APE, Partecipazione Attiva propone un’assemblea permanente di cittadini sorteggiati che obbliga le istituzioni a rispondere: come funziona, cosa non fa, quanto costa.',
  'card_cat'     : 'PROPOSTA DI LEGGE',
  'card_title'   : 'APE — Assemblea Popolare Ecumenica',
  'card_desc'    : 'La più grande proposta di Partecipazione Attiva: un canale permanente di voce dei cittadini, con i sorteggiati che le istituzioni sono obbligate ad ascoltare.',
  'ticker_emoji' : '\U0001F41D',
  'ticker_tema'  : 'APE',
  'ticker_testo' : 'Partecipazione Attiva lancia l’Assemblea Popolare Ecumenica: la proposta che dà ai cittadini una voce permanente',
  'body'         : BODY_APE,
}

BODY_SETTEMBRE = '''
<article class="article-wrap">
<style>.pa-fig{margin:32px 0}.pa-fig video{width:100%;max-width:760px;height:auto;display:block;margin:0 auto;border-radius:14px;box-shadow:0 6px 20px rgba(0,0,0,.12)}.pa-fig figcaption{font-family:montserrat,sans-serif;font-size:.85em;color:#9c5b00;margin-top:14px;text-align:center;font-weight:700;max-width:620px;margin-left:auto;margin-right:auto;line-height:1.5}</style>

<p>Ci sono cose che in un telegiornale non entrano. Una proposta di legge non si spiega in novanta secondi, e una battaglia che dura da anni non sta in un servizio. Per questo da settembre la WebTV di Partecipazione Attiva apre una stagione di appuntamenti: <strong>sei incontri</strong>, ciascuno tenuto da chi quel tema lo segue davvero, con il tempo che serve a capirlo.</p>

<p>Quattro escono sulla WebTV. Due sono <strong>incontri online in diretta</strong>, aperti a cittadini, associazioni e istituzioni: lì si possono anche fare domande.</p>

<div class="pa-fig">
<video controls preload="metadata" playsinline poster="images/settembre-anticipazioni-poster.jpg">
<source src="video/settembre-anticipazioni.mp4" type="video/mp4">
Il tuo browser non supporta il video.
</video>
<!-- pa-trascrizione:settembre-anticipazioni -->
<details class="pa-trascr">
  <summary>Trascrizione del video</summary>
  <div class="pa-trascr-testo">
    <p>Partecipazione Attiva WebTV. La voce dei cittadini. E da settembre, sei appuntamenti da non perdere. L&rsquo;APE, l&rsquo;Assemblea Popolare Ecumenica, spiegata da Angelo Nicotra, presidente di Partecipazione Attiva. Non un partito in pi&ugrave;, non un candidato in pi&ugrave;. Uno strumento permanente per obbligare le istituzioni ad ascoltare, e a rispondere. La Mappa, la rete dei cittadini attivi, spiegata da Daniele Tandura. Non mancano i cittadini attivi. Manca che si vedano. Ogni comitato riparte da zero, ogni battaglia si combatte da soli. La legge elettorale. Come la stanno scrivendo, e come dovrebbe essere. Voti, ma non scegli. Zero preferenze. Incontro online in diretta con Luigi Spanu, portavoce nazionale. Sono invitati cittadini e associazioni. A Napoli si pagano 599 euro di RC Auto: &egrave; la provincia pi&ugrave; cara d&rsquo;Italia. La media italiana &egrave; 423. Mai un incidente, mai una multa. Paghi di pi&ugrave; perch&eacute; abiti l&igrave;. In diretta con Paolo Neri. Sono invitati cittadini e istituzioni. L&rsquo;arte del dono. Ne parla Stefano Piva, membro del Direttivo di Partecipazione Attiva. Qualcosa che non si compra e non si vende: pi&ugrave; lo regali, pi&ugrave; aumenta. Non cosa ci guadagno io: cosa ci guadagniamo tutti. Essere donna a Napoli. Ne parla Rosa Ugon, membro organizzativo di Partecipazione Attiva. In Campania lavora circa una donna su tre. In Italia, pi&ugrave; di una su due. Da settembre. Su Partecipazione Attiva WebTV. La voce dei cittadini.</p>
  </div>
</details>
<figcaption>Gli appuntamenti di settembre sulla WebTV di Partecipazione Attiva, in un minuto e mezzo.</figcaption>
</div>

<h2>APE, l&rsquo;Assemblea Popolare Ecumenica &mdash; con Angelo Nicotra</h2>
<p>&Egrave; la proposta pi&ugrave; importante del movimento, e la spiega chi l&rsquo;ha scritta: <strong>Angelo Nicotra</strong>, presidente di Partecipazione Attiva. <a href="ape.html">L&rsquo;APE</a> non aggiunge un partito n&eacute; un candidato: aggiunge uno strumento permanente attraverso cui ogni cittadino pu&ograve; obbligare le istituzioni ad ascoltare e a rispondere.</p>
<p>&Egrave; anche la proposta su cui si fanno pi&ugrave; confusione e pi&ugrave; domande: chi decide, come si viene sorteggiati, cosa succede se il Parlamento dice di no. Le lezioni servono a questo.</p>

<h2>La Mappa, la rete dei cittadini attivi &mdash; con Daniele Tandura</h2>
<p>C&rsquo;&egrave; una frase che in ogni assemblea civica torna sempre uguale: &laquo;il problema &egrave; che siamo divisi&raquo;. Tutti annuiscono, e poi ognuno torna nel proprio gruppo. <a href="mappa-cittadini-attivi.html">La Mappa</a> &egrave; il tentativo di trasformare quella diagnosi in uno strumento: non mancano i cittadini attivi, manca che si vedano gli uni con gli altri.</p>
<p>Ne parla <strong>Daniele Tandura</strong>, membro del Comitato Direttivo.</p>

<h2>Legge elettorale: come la stanno scrivendo, e come dovrebbe essere &mdash; con Luigi Spanu</h2>
<p>Voti, ma non scegli. Con le liste bloccate i nomi degli eletti li decide chi compila la lista, non chi vota: <strong>zero preferenze</strong>. Intanto in Parlamento si scrive una legge elettorale nuova, e <a href="ricorso-rosatellum-cassazione-ottobre2026.html">il 29 ottobre la Cassazione</a> si pronuncia su quella vecchia.</p>
<p>Ne parla <strong>Luigi Spanu</strong>, portavoce nazionale, in un <strong>incontro online in diretta</strong>. Sono invitati cittadini e associazioni.</p>

<h2>RC Auto uguale per tutti &mdash; con Paolo Neri</h2>
<p>A Napoli si pagano in media <strong>599 euro</strong> di RC Auto: &egrave; la provincia pi&ugrave; cara d&rsquo;Italia, contro una media nazionale di <strong>423 euro</strong> (indagine IPER dell&rsquo;IVASS sui prezzi effettivamente pagati, primo trimestre 2026). Mai un incidente, mai una multa: paghi di pi&ugrave; lo stesso, perch&eacute; abiti l&igrave;.</p>
<p>&Egrave; <a href="rcauto.html">una battaglia che PA porta avanti da tempo</a>, e a settembre diventa un <strong>incontro online in diretta</strong> con <strong>Paolo Neri</strong>, del Direttivo. Sono invitati cittadini e istituzioni.</p>

<h2>L&rsquo;arte del dono &mdash; con Stefano Francesco Piva</h2>
<p>Viviamo in un mondo dove quasi tutto ha un prezzo. Eppure esiste qualcosa che non si compra, non si vende e, pi&ugrave; lo regali, pi&ugrave; aumenta. Non l&rsquo;ennesimo pacchetto col fiocco: tempo, ascolto, competenze, un aiuto concreto.</p>
<p>&Egrave; il ribaltamento di una domanda: non &laquo;cosa ci guadagno io&raquo;, ma &laquo;cosa ci guadagniamo tutti&raquo;. Ne parla <strong>Stefano Francesco Piva</strong>, membro del Direttivo.</p>

<h2>Essere donna a Napoli &mdash; con Rosa Ugon</h2>
<p>In Campania lavora <strong>circa una donna su tre</strong>. In Italia, pi&ugrave; di una su due. Dietro quella distanza non c&rsquo;&egrave; una scelta: ci sono i servizi che mancano, gli orari che non tornano, i lavori che si lasciano perch&eacute; non c&rsquo;&egrave; altro modo.</p>
<p>Ne parla <strong>Rosa Ugon</strong>, Membro Organizzativo di Partecipazione Attiva per Napoli.</p>

<h2>Come si partecipa</h2>
<p><strong>Quattro appuntamenti escono sulla WebTV</strong> &mdash; APE, la Mappa, l&rsquo;arte del dono, essere donna a Napoli: si guardano da questo sito, quando si vuole, senza iscriversi a niente.</p>
<p><strong>Due sono incontri online in diretta</strong> &mdash; la legge elettorale con Luigi Spanu e l&rsquo;RC Auto con Paolo Neri. Per ricevere l’invito a partecipare in diretta Zoom basta scrivere a <a href="mailto:partecipazioneattiva21@gmail.com">partecipazioneattiva21@gmail.com</a>: risponderemo con l’orario e il collegamento. Le dirette sono trasmesse anche sul <a href="https://www.youtube.com/@partecipazioneattiva" target="_blank" rel="noopener">nostro canale YouTube</a> e sulla <a href="https://www.facebook.com/PartecipazioneAttiva21" target="_blank" rel="noopener">pagina Facebook</a>, dove si seguono senza scrivere a nessuno.</p>
<p>Le date esatte le pubblichiamo qui e sulla <a href="webtv.html">pagina della WebTV</a> appena sono fissate.</p>

<p><em>Il video di presentazione &egrave; realizzato con una voce sintetica generata con intelligenza artificiale, come indicato nel video stesso. I manifesti degli incontri sono immagini generate con intelligenza artificiale, e lo dichiarano.</em></p>

</article>
'''

ART_SETTEMBRE = {
  'slug'         : 'settembre-2026-appuntamenti.html',
  'autore'       : 'pa',
  'data_iso'     : '2026-08-08',
  'data_human'   : '8 agosto 2026',
  'data_badge'   : '8 AGOSTO 2026',
  'lettura_min'  : 4,
  'categoria_hero': '\U0001F4FA WebTV',
  'og_image'     : 'images/settembre-anticipazioni-og.jpg',
  'h1'           : 'Da settembre, sei appuntamenti su Partecipazione Attiva WebTV',
  'sottotitolo'  : 'APE, la Mappa dei cittadini attivi, la legge elettorale, l’RC Auto, l’arte del dono, essere donna a Napoli. Quattro sulla WebTV, due in diretta online con domande dal pubblico.',
  'meta_desc'    : 'Da settembre sei incontri su PA WebTV: APE, la Mappa, la legge elettorale, l’RC Auto, l’arte del dono, essere donna a Napoli.',
  'card_cat'     : 'WEBTV',
  'card_title'   : 'Da settembre, sei appuntamenti sulla WebTV',
  'card_desc'    : 'APE, la Mappa, la legge elettorale, l’RC Auto, l’arte del dono, essere donna a Napoli: quattro sulla WebTV e due in diretta online.',
  'ticker_emoji' : '\U0001F4FA',
  'ticker_tema'  : 'DA SETTEMBRE',
  'ticker_testo' : 'sei appuntamenti sulla WebTV di Partecipazione Attiva: APE, la Mappa, la legge elettorale, l’RC Auto, l’arte del dono, essere donna a Napoli',
  'body'         : BODY_SETTEMBRE,
}

BODY_TRUCCO = '''
<article class="article-wrap">

<p><strong>Luigi Spanu</strong>, portavoce nazionale di Partecipazione Attiva, porta all'attenzione un contributo scientifico uscito il <strong>31 luglio 2026</strong> sulla rivista <em>Dirittifondamentali.it</em>. Lo firma <strong>Lara Trucco</strong>, professoressa ordinaria di Diritto costituzionale all'Università di Genova, ed è dedicato a un aspetto della legge elettorale di cui si discute poco: se chi vota sia messo nelle condizioni di <strong>conoscere chi elegge</strong> e di <strong>capire come il suo voto diventa seggi</strong>.</p>

<p>Il titolo è <em>«Alcune riflessioni sulla discrezionalità del legislatore alla luce della "intelligibilità" del sistema elettorale»</em> (fascicolo 2/2026, pp. 341-364, contributo sottoposto a referaggio). È la rielaborazione, aggiornata al 31 luglio 2026, della relazione tenuta dall'autrice al convegno internazionale <em>«La crisi della democrazia costituzionale negli ordinamenti nazionali ed europeo: cause e correttivi»</em>, svoltosi a Cassino il 29 e 30 aprile 2026.</p>

<div class="box-info" style="border-left-color:#8a4e00">
<strong>&#x1F4C4; Come leggere questa pagina</strong>
Le riflessioni della prof.ssa Trucco sono riportate qui sotto seguendo i passaggi del suo testo, con le sue parole e i suoi numeri. <strong>Sono considerazioni dell'autrice: Partecipazione Attiva le segnala e le riporta, senza aggiungere commenti propri.</strong> Il testo integrale è liberamente consultabile: <a href="https://dirittifondamentali.it/2026/07/31/alcune-riflessioni-sulla-discrezionalita-del-legislatore-alla-luce-della-intelligibilita-del-sistema-elettorale/" target="_blank" rel="noopener nofollow" style="color:#9c5b00;font-weight:700">la scheda sulla rivista &rarr;</a>
</div>

<h2>Due modi di non capire il sistema di voto</h2>
<p>Il contributo distingue due versanti dell'intelligibilità, interconnessi fra loro.</p>
<p>Il primo, di carattere <strong>soggettivo</strong>, riguarda la possibilità per gli elettori di riconoscere le persone che, per effetto del proprio voto, potrebbero essere chiamate a comporre la rappresentanza parlamentare. Il secondo, di tipo <strong>oggettivo</strong>, riguarda la comprensibilità delle modalità attraverso le quali il voto espresso concorre alla distribuzione dei seggi e, per questa via, alla composizione politica delle Camere.</p>
<p>La domanda che attraversa tutto il contributo è se l'intelligibilità così intesa possa assumere <strong>un autonomo rilievo sul piano costituzionale</strong>, concorrendo a definire i limiti della discrezionalità del legislatore in materia elettorale.</p>

<h2>Conoscere i candidati: cosa ha già detto la Corte</h2>
<p>Sul versante soggettivo l'autrice richiama due pronunce. La <strong>sentenza n. 1 del 2014</strong>, che dichiarò l'illegittimità costituzionale della cosiddetta legge Calderoli, trovò uno dei suoi principali fondamenti proprio nella constatata impossibilità per gli elettori di conoscere effettivamente le persone alle quali il proprio voto avrebbe potuto consentire di accedere alla rappresentanza parlamentare: le liste bloccate, per l'ampiezza raggiunta (le cosiddette «liste lenzuola»), ostacolavano la conoscenza dei candidati al punto da alterare, per l'intero complesso dei parlamentari, il rapporto di rappresentanza fra elettori ed eletti.</p>
<p>La <strong>sentenza n. 35 del 2017</strong> consolidò il principio in senso opposto: l'Italicum superò, sotto questo specifico profilo, il vaglio di costituzionalità in quanto caratterizzato da meccanismi idonei ad assicurare la «preventiva conoscibilità da parte degli elettori» dei singoli candidati.</p>
<p>Ne risulta, scrive l'autrice, una linea giurisprudenziale nella quale la conoscibilità personale dei candidati è <strong>condizione funzionale all'effettività della scelta dell'elettore</strong>: al di là della possibilità di esprimere una preferenza, rileva la possibilità di individuare preventivamente, entro una cerchia ragionevolmente circoscritta, le persone sulle quali il proprio voto è suscettibile di produrre effetti.</p>

<h2>Cosa cambia passando dal Rosatellum allo Stabilicum</h2>
<p>Nel <strong>Rosatellum-bis</strong> è la componente uninominale a rendere immediatamente identificabile almeno uno dei candidati. La sua eliminazione nella proposta di riforma approvata in prima lettura dalla Camera riporta perciò in primo piano il problema della conoscibilità soggettiva, tanto più in ragione del permanere del meccanismo delle pluricandidature e del voto bloccato.</p>
<p>Nel testo dello <strong>Stabilicum</strong> il sistema conserva una struttura interamente imperniata su liste bloccate. Nei collegi plurinominali la criticità risulta però almeno in parte attenuata dalla ridotta estensione delle liste, composte da un numero di candidati <strong>variabile da due a sei</strong>, i cui nominativi possono ritenersi agevolmente conoscibili dall'elettore.</p>
<p>Diversa &mdash; «ed è questo il punto», scrive l'autrice &mdash; si presenta la situazione delle candidature inserite nelle liste destinate all'eventuale attribuzione dei <strong>seggi premiali</strong>: elenchi di <strong>settanta candidati per la Camera</strong> e <strong>trentacinque per il Senato</strong>, la cui elezione può avvenire «in blocco». Ciò ripropone, anche al di là delle difficoltà di rappresentarli graficamente sulla scheda, il già richiamato modello delle «liste lenzuola» censurato dal giudice costituzionale.</p>

<h2>L'emendamento che attenua, ma solo in parte</h2>
<p>Nel corso dell'esame in Assemblea è stata approvata una proposta emendativa, a prima firma Bignami, per cui ciascun candidato inserito nella lista destinata all'eventuale attribuzione del premio deve essere candidato anche in almeno un collegio plurinominale: un meccanismo, riconosce l'autrice, idoneo ad accrescere in qualche misura la preventiva visibilità sul territorio delle candidature.</p>
<p>Il fatto è, però, che esso incide solo parzialmente sul nucleo della criticità. Adottando una prospettiva realistica, l'elettore viene sì posto nelle condizioni di identificare direttamente i candidati presenti nel proprio collegio, ma <strong>continua a non poter conoscere i potenziali eletti per effetto dell'attribuzione del premio</strong>, tanto più che la contestuale candidatura territoriale non si accompagna alla possibilità di incidere sulla loro selezione attraverso un voto di preferenza.</p>
<p>La difficoltà si vede anche sulla <strong>scheda</strong>. Il modello riprodotto negli atti parlamentari &mdash; il resoconto della seduta della Commissione Affari costituzionali della Camera del 4 giugno 2026 e il Dossier dell'Ufficio Studi del 21 luglio 2026 (p. 133) &mdash; mostra, nel riquadro relativo alla lista premiale, sei nominativi indistinti: una rappresentazione che, pur avendo carattere dichiaratamente esemplificativo, non appare idonea a restituire con immediatezza e chiarezza il concreto funzionamento del meccanismo.</p>

<h2>Il voto di preferenza: dov'è finito</h2>
<p>Va tenuto presente il passaggio parlamentare che l'autrice richiama in nota. Il <strong>14 luglio 2026</strong>, nella seduta n. 689, la Camera ha respinto <strong>a scrutinio segreto, con 187 voti favorevoli e 188 contrari</strong>, la proposta emendativa a firma Bignami, Romano e Cesa &mdash; sulla quale relatori e Governo avevano espresso parere favorevole &mdash; volta a introdurre, accanto al capolista bloccato, la possibilità per l'elettore di esprimere fino a <strong>tre voti di preferenza</strong>.</p>
<p>Nel testo approvato dalla Camera il <strong>16 luglio 2026</strong> e trasmesso al Senato (A.S. 1971) la preferenza dunque <strong>non figura</strong>. Le pagine che seguono riguardano perciò la possibile «versione III» dello Stabilicum, cioè l'ipotesi che il voto di preferenza venga introdotto nel corso dell'esame al Senato.</p>

<h2>Anche con le preferenze, il primo seggio resta al capolista</h2>
<p>Il punto di partenza del ragionamento è la riserva del <strong>primo seggio</strong> conseguito da ciascuna lista nel singolo collegio plurinominale al relativo <strong>capolista</strong>. Ne consegue che il voto di preferenza sarebbe destinato a divenire immediatamente decisivo soltanto per il secondo seggio (se il capolista non risultasse parimenti eletto nella lista premiale) e, eventualmente, per i successivi ottenuti dalla stessa lista nel collegio.</p>
<p>Molto dipenderebbe poi dalle strategie di candidatura delle forze politiche. Candidando ciascun nome della lista premiale in un solo collegio, la posizione del candidato preselezionato dal partito ne uscirebbe rafforzata e la scelta dell'elettore diverrebbe efficace soltanto dopo quella preventiva del partito: si avrebbe, in tal senso, un <strong>«voto preferenziale blindato»</strong>. Ricorrendo invece alle candidature plurime (fino a cinque collegi), la prevalenza della proclamazione nella lista premiale renderebbe disponibili i seggi conseguiti nei collegi, ampliando lo spazio entro il quale le preferenze possono produrre effetti selettivi: si avrebbe allora un <strong>«voto blindato preferenziale»</strong>.</p>
<p>Si tratta, scrive l'autrice, di un <strong>paradosso solo apparente</strong>: tanto il ricorso alle candidature plurime quanto la scelta di non farvi ricorso confermerebbero comunque il sostanziale monopolio delle forze politiche nella formazione della rappresentanza politica. E l'effettiva capacità selettiva della preferenza rimarrebbe condizionata dal numero dei seggi concretamente conseguiti dalla lista nel singolo collegio: ove questi fossero limitati ai soli posti occupati dai capilista, o esauriti dalle candidature collocate nelle prime posizioni, lo spazio riservato alla scelta dell'elettore finirebbe per risultare <strong>compresso, se non del tutto neutralizzato</strong>.</p>

<h2>Le tre simulazioni</h2>
<p>L'autrice avverte espressamente che si tratta di <strong>simulazioni convenzionali ed estremamente approssimative</strong>, e non di previsioni. Il parametro di partenza &mdash; una quota di parlamentari individuati mediante preferenza nell'ordine del <strong>15-20%</strong>, pari a circa 90-120 eletti &mdash; è assunto in via meramente orientativa sulla base di una proiezione dei risultati delle elezioni del 2022. I tre scenari servono soltanto a verificare come il progressivo aumento delle contestuali proclamazioni incida sulla componente scelta con la preferenza.</p>
<p>I riferimenti numerici sono questi: i <strong>105 seggi del circuito premiale</strong> corrispondono ai 70 previsti per la Camera più i 35 per il Senato; i restanti <strong>495 seggi</strong> sono considerati, ai soli fini della simulazione, estranei al circuito premiale; il Parlamento è composto da <strong>600 membri</strong>.</p>

<div class="pa-tab-scorre">
<table class="tabella">
<thead><tr><th>Scenario (scorrimenti)<th>Eletti con la preferenza<th>Capilista bloccati<th>Eletti nella lista premiale</thead>
<tbody>
<tr><td><strong>Ricorso limitato</strong><br>circa 10-20<td>100-140<br><span style="color:#6b6b6b">16,7-23,3% del Parlamento</span><td>395-355<br><span style="color:#6b6b6b">65,8-59,2%</span><td>105<br><span style="color:#6b6b6b">17,5%</span>
<tr><td><strong>Ricorso medio</strong><br>circa 53<td>143-173<br><span style="color:#6b6b6b">23,8-28,8%</span><td>352-322<br><span style="color:#6b6b6b">58,7-53,7%</span><td>105<br><span style="color:#6b6b6b">17,5%</span>
<tr><td><strong>Ricorso elevato</strong><br>circa 80-100<td>170-220<br><span style="color:#6b6b6b">28,3-36,7%</span><td>325-275<br><span style="color:#6b6b6b">54,2-45,8%</span><td>105<br><span style="color:#6b6b6b">17,5%</span>
</tbody>
</table>
</div>

<p>Guardando ai soli 495 seggi estranei al circuito premiale, la quota degli eletti mediante preferenza andrebbe dal 20,2-28,3% del primo scenario al 28,9-34,9% del secondo, fino al 34,3-44,4% del terzo; correlativamente, quella dei capilista bloccati scenderebbe dal 79,8-71,7% al 65,7-55,6%.</p>
<p>La conclusione dell'autrice: dalle simulazioni rileva come, <strong>anche nello scenario convenzionalmente più favorevole agli elettori</strong>, il voto di preferenza sia destinato a incidere <strong>soltanto su una parte</strong> della complessiva selezione della rappresentanza parlamentare; circostanza della quale gli elettori stessi dovrebbero poter essere adeguatamente consapevoli al momento del voto.</p>

<h2>L'altro versante: prevedere gli effetti, o almeno capire il meccanismo</h2>
<p>Passando alla conoscibilità oggettiva, il contributo distingue due livelli di intensità. Il primo, più esigente, è la <strong>«conoscibilità previsionale»</strong>: la possibilità per l'elettore di prevedere gli effetti essenziali che il proprio voto è destinato a produrre sulla composizione dell'assemblea rappresentativa. Il secondo, meno intenso, è la <strong>«conoscibilità funzionale»</strong>: la comprensione del funzionamento del sistema elettorale e della logica attraverso la quale i voti si traducono in seggi.</p>
<p>Sulla prima l'autrice è netta. La tentazione di estendere alla materia elettorale l'impostazione elaborata in materia referendaria &mdash; dalla sentenza n. 16 del 1978, che pone in stretta correlazione la libertà del voto con la consapevolezza della decisione, e da cui discendono i requisiti di chiarezza, univocità e omogeneità del quesito &mdash; è forte, ma un simile approccio <strong>non trova, almeno per il momento, fondamento nel vigente quadro costituzionale</strong>: nel referendum il corpo elettorale si pronuncia direttamente su un quesito determinato secondo una logica binaria, mentre nelle elezioni politiche la scelta concorre, secondo una logica complessa, alla formazione della rappresentanza.</p>
<p>Concorre nello stesso senso la giurisprudenza costituzionale che ha costantemente distinto le condizioni di esercizio del voto dagli effetti che ne discendono una volta espressa la scelta, ricondotti a un'ampia discrezionalità del legislatore (sentenze n. 43 del 1961 e n. 1 del 2014), anche nella prospettiva di preservare quella componente di aleatorietà dell'esito connaturata alla democraticità della consultazione elettorale (sentenza n. 4 del 2010).</p>
<p>Non priva di rilievo, aggiunge l'autrice, è la <strong>sentenza n. 61 del 2022</strong>, nella quale la Corte, pronunciandosi sulla retroattività di una disciplina regionale incidente sulle elezioni comunali, ha valorizzato la tutela dell'affidamento in materia elettorale, censurando un intervento che, sotto l'apparente veste dell'interpretazione autentica, aveva in realtà modificato retroattivamente un aspetto decisivo del sistema: la consistenza del premio di maggioranza.</p>

<h2>La «radicale oscurità» di una legge</h2>
<p>Il punto di avvio dell'analisi è la <strong>sentenza n. 110 del 2023</strong> della Corte costituzionale, resa in materia diversa da quella elettorale ma rilevante là dove riconduce al principio di ragionevolezza dell'art. 3 della Costituzione l'esigenza del rispetto di «standard minimi di intelligibilità» della normazione, sino a ricomprendere l'intelligibilità della legge tra i «requisiti minimi di razionalità dell'azione legislativa» e a censurare disposizioni affette da una «radicale oscurità», tale da determinare «intollerabile incertezza nella loro applicazione concreta».</p>
<p>Due profili della decisione contano qui. Il primo: la pronuncia collega l'intelligibilità della disciplina alla possibilità per i suoi destinatari di orientare consapevolmente le proprie «libere scelte d'azione», facendo affidamento su un quadro normativo sufficientemente riconoscibile in anticipo. Il secondo: la Corte distingue la «radicale oscurità» dalla <strong>«fisiologica complessità»</strong> della normazione, riconoscendo che la complessità delle materie può esigere discipline a loro volta complesse; il limite si attinge quando, «nonostante ogni sforzo interpretativo», non è possibile individuare con sufficiente certezza neppure il nucleo della regola destinata a trovare applicazione.</p>
<p>In materia elettorale, osserva l'autrice, quelle «libere scelte d'azione» vengono a coincidere con l'esercizio di un diritto politico fondamentale: al principio di ragionevolezza vengono perciò ad affiancarsi i principi di sovranità popolare e di libertà del voto (artt. 1, secondo comma, e 48, secondo comma, della Costituzione). Non si tratterebbe di pretendere che ogni passaggio tecnico della formula elettorale risulti immediatamente comprensibile al comune elettore, ma che <strong>il modo in cui il voto si trasforma in rappresentanza rimanga, almeno nei suoi snodi essenziali, ragionevolmente ricostruibile in via interpretativa</strong>.</p>

<h2>Quando le singole norme sono chiare, ma l'insieme no</h2>
<p>Qui il contributo introduce la sua tesi più originale. Altro è l'oscurità del contenuto normativo, altro è l'oscurità quale <strong>schermo</strong> attraverso il quale possono operare meccanismi non ragionevolmente riconoscibili. In questo secondo caso, pur in presenza di disposizioni singolarmente intelligibili, è la loro <strong>interazione</strong> a dar luogo a un meccanismo i cui effetti non emergono in termini ragionevolmente riconoscibili dalla configurazione normativa del sistema: l'oscurità non risiede necessariamente nel testo, ma nella <strong>divaricazione tra il sistema come è scritto</strong> (<em>ex ante</em>) <strong>e come funziona concretamente</strong> (<em>ex post</em>).</p>
<p>Da qui l'individuazione di una <strong>«soglia minima di tollerabilità»</strong>, oltre la quale quella divaricazione diventa tale da spezzare il minimo nesso di corrispondenza, ragionevolmente ricostruibile in via interpretativa, tra la scelta espressa dall'elettore e il meccanismo attraverso il quale essa concorre alla formazione della rappresentanza politica.</p>
<p>A sostegno l'autrice richiama: la lettura congiunta della sentenza n. 110 del 2023 e della sentenza n. 1 del 2014, che guardava non alle singole disposizioni ma agli effetti complessivamente prodotti dalle «condizioni stabilite dalle norme» sul rapporto di rappresentanza; l'<strong>ordinanza interlocutoria n. 28511 del 2025 della Corte di cassazione</strong> sul Rosatellum-bis, nella quale si sottolinea che si ha a che fare non con i profili di incostituzionalità di una singola norma, ma «del complessivo meccanismo che emerge dalla legge elettorale»; e, sul versante europeo, il <em>Codice di buona condotta in materia elettorale</em> della Commissione di Venezia, là dove dispone che «<em>voting procedures must be simple</em>» (§ 3.2, i).</p>
<p>Un riscontro concreto è citato in nota: all'indomani delle elezioni politiche del 2022 è risultata confermata la capacità del Rosatellum-bis di generare un effetto di sovrarappresentazione &mdash; stimato in almeno il <strong>15% dei seggi</strong> &mdash; sulla base di un meccanismo non configurato dal legislatore in termini premiali, ma risultante dal combinato operare della componente uninominale e di quella plurinominale, e pienamente apprezzabile sul piano empirico soltanto all'indomani del voto.</p>

<h2>I tempi: la regola dell'anno e la scadenza dell'autunno 2027</h2>
<p>Nell'ambito del Consiglio d'Europa, osserva l'autrice, non si riscontra un autonomo «principio di conoscibilità», né un divieto esplicito di oscurità della legislazione elettorale; una simile esigenza non risulta però estranea al <strong>principio di stabilità del diritto elettorale</strong>, che il contributo propone di declinare in due dimensioni: una <strong>quantitativo-temporale</strong>, relativa a quando possono intervenire le modifiche, e una <strong>qualitativo-cognitiva</strong>, relativa a come deve presentarsi il quadro normativo perché possa dirsi conoscibile dai suoi destinatari.</p>
<p>I riferimenti sono il <em>Codice di buona condotta in materia elettorale</em> e il relativo <em>Rapporto esplicativo</em> della Commissione di Venezia (2002), che pone il principio di stabilità in rapporto con la credibilità stessa del processo elettorale; la <em>Dichiarazione interpretativa rivista sulla stabilità del diritto elettorale</em> del 2024, che collega la certezza del diritto alla necessità che ogni riforma intervenga <strong>con anticipo sufficiente affinché candidati ed elettori siano posti nelle condizioni di comprenderne i cambiamenti</strong>; l'<em>Amicus curiae brief</em> reso dalla Commissione di Venezia nel caso <strong>Staderini e altri c. Italia</strong> (ricorso n. 6235/23), pendente davanti alla Corte europea dei diritti dell'uomo; e, nella giurisprudenza di Strasburgo, il caso <strong>Ekoglasnost c. Bulgaria</strong> (2012), in cui è stata censurata l'introduzione, a ridosso della consultazione, di nuovi requisiti per la partecipazione alla competizione, senza che gli interessati disponessero di tempo sufficiente per adeguarvisi.</p>
<p>La cosiddetta «regola dell'anno elettorale» non ha carattere assoluto: già il Rapporto esplicativo ammetteva modifiche <em>for the better</em>, e la Dichiarazione del 2024 ha precisato le ipotesi in cui il principio di stabilità può cedere dinanzi a esigenze di adeguamento del sistema. Ma il carattere migliorativo va dimostrato: occorre dimostrare che la riforma sia effettivamente diretta a rimuovere specifiche criticità della disciplina attuale alla luce degli standard richiamati e che, considerata nel suo complesso, realizzi <strong>un avanzamento apprezzabile sul terreno della libertà, della consapevolezza e della trasparenza del voto</strong>.</p>
<p>La conclusione del contributo è questa: anche a prescindere dall'eventualità di uno scioglimento anticipato delle Camere, la XIX legislatura si avvia verso la propria <strong>scadenza naturale, prevista per l'autunno 2027</strong>, sicché si va progressivamente restringendo l'arco temporale entro il quale l'approvazione e la prima applicazione della nuova legge elettorale potrebbero ancora collocarsi nel rispetto dell'intervallo annuale raccomandato dalla Commissione di Venezia. In questo scenario, <strong>in difetto di una puntuale dimostrazione della portata effettivamente migliorativa della riforma</strong>, la ridotta distanza temporale tra la sua approvazione e la prima applicazione finirebbe per configurare «un profilo di criticità difficilmente superabile», tanto più ove alla contrazione del tempo disponibile per conoscere e assimilare le nuove regole dovessero sommarsi proprio quelle difficoltà di intelligibilità del loro funzionamento esaminate nelle pagine precedenti.</p>

<h2>Dove si legge il testo integrale</h2>
<p>Lara Trucco, <em>Alcune riflessioni sulla discrezionalità del legislatore alla luce della "intelligibilità" del sistema elettorale</em>, in <em>Dirittifondamentali.it</em>, fascicolo 2/2026, pp. 341-364, pubblicato il 31 luglio 2026 (contributo sottoposto a referaggio). <a href="https://dirittifondamentali.it/2026/07/31/alcune-riflessioni-sulla-discrezionalita-del-legislatore-alla-luce-della-intelligibilita-del-sistema-elettorale/" target="_blank" rel="noopener nofollow">Scheda e testo integrale sulla rivista</a>.</p>

<p><em>Le considerazioni riportate in questa pagina sono della prof.ssa Lara Trucco. Il portavoce nazionale Luigi Spanu le porta all'attenzione; Partecipazione Attiva le riporta a scopo informativo, seguendo il testo pubblicato, senza aggiunte né interpretazioni.</em></p>

</article>
'''

FIRMA_URL = 'https://www.change.org/p/per-una-compiuta-riforma-della-sanit%C3%A0-in-calabria?recruited_by_id=223b20e0-9587-11f1-a2e3-3dc9add25b5b'

BOTTONE_FIRMA = f'''
<p style="text-align:center;margin:34px 0">
<a href="{FIRMA_URL}" target="_blank" rel="noopener" style="display:inline-block;background:#8a4e00;color:#fff;padding:18px 40px;border-radius:50px;text-decoration:none;font-family:montserrat,sans-serif;font-weight:800;font-size:1.05em;line-height:1.3;box-shadow:0 4px 14px rgba(0,0,0,.2)">&#x270D;&#xFE0F; Firma la petizione su Change.org &rarr;</a>
</p>
'''

FIRMA_URL_GUERRA = 'https://fuorilitaliadallaguerra.org/#aderire'

BOTTONE_FIRMA_GUERRA = f'''
<p style="text-align:center;margin:34px 0">
<a href="{FIRMA_URL_GUERRA}" target="_blank" rel="noopener" style="display:inline-block;background:#8a4e00;color:#fff;padding:18px 40px;border-radius:50px;text-decoration:none;font-family:montserrat,sans-serif;font-weight:800;font-size:1.05em;line-height:1.3;box-shadow:0 4px 14px rgba(0,0,0,.2)">&#x270D;&#xFE0F; Firma l&rsquo;appello &rarr;</a>
</p>
'''

BODY_FUORI_ITALIA_GUERRA = '''
<article class="article-wrap">

<div class="box-info">
<strong>&#x1F4CC; Di chi &egrave; questo appello, e perch&eacute; sta sul nostro sito</strong>
L&rsquo;appello <strong style="display:inline">non &egrave; di Partecipazione Attiva</strong>. A promuoverlo &egrave; un comitato di <strong style="display:inline">cittadini e associazioni antimperialiste e per la pace</strong>, come si legge sulla pagina stessa; fra i primi firmatari compaiono, tra gli altri, Moni Ovadia, Carlo Rovelli, Angelo D&rsquo;Orsi, Francesco Toscano e Moreno Pasquinelli. <strong style="display:inline">Il nostro ruolo &egrave; diffondere l&rsquo;appello e invitare a firmarlo</strong>: n&eacute; il movimento n&eacute; alcun suo dirigente ne sono promotori, e le posizioni politiche del testo restano quelle di chi lo ha scritto.
</div>

''' + BOTTONE_FIRMA_GUERRA + '''

<img loading=lazy src="images/fuori-italia-guerra-cover.webp" alt="Fuori l&rsquo;Italia dalla guerra &mdash; fuorilitaliadallaguerra.org" width="1400" height="737" style="width:100%;height:auto;border-radius:14px;margin:8px 0 28px">

<h2>Di cosa si tratta</h2>

<p>&laquo;Fuori l&rsquo;Italia dalla guerra&raquo; &egrave; una raccolta di adesioni, aperta sul sito <a href="https://fuorilitaliadallaguerra.org/#testo" target="_blank" rel="noopener">fuorilitaliadallaguerra.org</a>, che chiede una <strong>mobilitazione generale non violenta</strong>: partendo &laquo;dai tanti luoghi della Repubblica&raquo;, l&rsquo;obiettivo dichiarato &egrave; arrivare a una <strong>manifestazione nazionale a Roma nell&rsquo;ottobre 2026</strong> (data e percorso, si legge sul sito, vengono comunicati a chi lascia un contatto). Al momento in cui scriviamo (9 settembre 2026) la pagina indica <strong>3.801 adesioni</strong> fra primi firmatari, singoli cittadini e organizzazioni: un numero rilevato in quel momento, non un contatore che aggiorniamo noi.</p>

<h2>Le richieste, con le parole del testo originale</h2>

<p>Il sito riassume l&rsquo;appello in sei punti. Li riportiamo qui integralmente, come sono scritti dai promotori: sono le loro posizioni, non le facciamo nostre punto per punto. Il nostro sostegno riguarda la richiesta di fondo &mdash; una mobilitazione pacifica per la pace &mdash; non ogni singola formulazione politica del testo.</p>

<blockquote style="border-left:4px solid #e8900a;margin:22px 0;padding:4px 0 4px 20px;color:#444;font-style:italic">
<p>&laquo;No al riarmo e all&rsquo;esercito europeo!<br>
Per un&rsquo;Italia indipendente, neutrale in pace con la Russia e con tutti i popoli ribelli!<br>
Non combatteremo sotto le bandiere della NATO e della UE!<br>
Diserzione di massa come fecero i giovani italiani davanti alla chiamata alle armi dei fascisti!<br>
Per la solidariet&agrave; con la Palestina e la rottura di ogni rapporto con l&rsquo;entit&agrave; sionista!<br>
Pace e lavoro, fuori l&rsquo;Italia dalla guerra!&raquo;</p>
</blockquote>

<p>Il testo integrale dell&rsquo;appello, pi&ugrave; lungo e articolato, spiega queste posizioni collocandole in un&rsquo;analisi esplicitamente <strong>antimperialista</strong> del conflitto in Ucraina, del riarmo europeo e della situazione a Gaza. &Egrave; una lettura di parte, dichiarata come tale dagli stessi promotori (&laquo;cittadini e associazioni antimperialiste&raquo;): chi vuole leggerla per intero la trova sulla pagina originale, che linkiamo qui sopra e qui sotto.</p>

<h2>Perch&eacute; lo sosteniamo</h2>

<p>Partecipazione Attiva condivide l&rsquo;appello a una <strong>mobilitazione non violenta per la pace</strong> e la richiesta di una manifestazione nazionale che dia voce a chi si oppone all&rsquo;escalation militare. Le singole formulazioni politiche del testo, il movimento n&eacute; le fa proprie n&eacute; le respinge: <strong>ogni formulazione &mdash; su NATO, riarmo, Russia, Ucraina, Medio Oriente &mdash; resta responsabilit&agrave; di chi l&rsquo;ha scritta</strong>. Chi firma, firma l&rsquo;appello dei promotori, non un documento di Partecipazione Attiva.</p>

<div class="box-info">
<strong>&#x1F4CA; I numeri al 9 settembre 2026</strong>
Adesioni indicate sul sito: <strong style="display:inline">3.801</strong>, fra primi firmatari e adesioni raccolte anche &laquo;ai banchetti e porta a porta&raquo;, come precisa la pagina. Manifestazione nazionale annunciata per <strong style="display:inline">ottobre 2026 a Roma</strong>, data e percorso non ancora resi pubblici.
</div>

''' + BOTTONE_FIRMA_GUERRA + '''

<p><em>L&rsquo;appello &laquo;Fuori l&rsquo;Italia dalla guerra&raquo; &egrave; promosso da cittadini e associazioni antimperialiste e per la pace; i contenuti e le richieste sono loro e sono riportati qui seguendo il testo pubblicato su fuorilitaliadallaguerra.org, senza aggiunte n&eacute; riscritture. Partecipazione Attiva lo <strong>sostiene</strong> nella sua richiesta di una mobilitazione pacifica: il nostro ruolo &egrave; diffonderlo e invitare a firmare. Questo non fa di noi, n&eacute; di alcun suo dirigente, i promotori dell&rsquo;appello, e non implica l&rsquo;adesione del movimento a ogni sua singola posizione politica.</em></p>

</article>
'''

BODY_SANITA_CALABRIA = '''
<article class="article-wrap">

<div class="box-info">
<strong>&#x1F4CC; Di chi è questa petizione, e perché sta sul nostro sito</strong>
La petizione <strong style="display:inline">non è di Partecipazione Attiva</strong>. La promuove <strong style="display:inline">Comunità Competente</strong>, la rete calabrese di associazioni, operatori e cittadini che si occupa di sanità pubblica, e si è aperta su Change.org il <strong style="display:inline">9 agosto 2026</strong>. A portarla alla nostra attenzione è stato <strong style="display:inline">Amilcare Mollica</strong>, esperto legale del movimento. <strong style="display:inline">Il nostro ruolo è diffonderla e invitare a firmare.</strong>
</div>

''' + BOTTONE_FIRMA + '''

<h2>Il problema, in due parole</h2>

<p>In Calabria gli ospedali pubblici stanno dentro le <strong>Aziende Sanitarie Provinciali</strong>, che nello stesso tempo devono mandare avanti i reparti e occuparsi di tutto il resto: i medici di famiglia, i consultori, la salute mentale, la riabilitazione, la prevenzione. Due mestieri diversi con una direzione sola. La petizione dice che così non funziona nessuno dei due, e chiede di <strong>separarli</strong>.</p>

<h2>Cosa chiede la petizione</h2>

<p>Le richieste sono due, e sono riportate qui sotto con le parole del testo originale.</p>

<h3>1. Le Aziende Sanitarie Ospedaliere (ASO)</h3>

<blockquote style="border-left:4px solid #e8900a;margin:22px 0;padding:4px 0 4px 20px;color:#444;font-style:italic">
<p>«È tempo d'istituire le <strong>Aziende Sanitarie Ospedaliere (ASO)</strong> che prenderanno in carico tutti i Presidi Ospedalieri Pubblici delle Aziende Sanitarie Provinciali e potranno stipulare, secondo i bisogni di salute, i contratti con il Privato Ospedaliero accreditato.»</p>
</blockquote>

<p>Il modello, si legge nel testo, era «già proposto nel novembre 2018». Servirebbe a <strong>tenere aperti e a far pesare tutti i presidi ospedalieri</strong> oggi attivi: istituendo i <strong>Dipartimenti Ospedalieri di branca</strong>, gli ospedali lavorerebbero in rete con «equipe itineranti», con i medici che si spostano e si scambiano esperienza sotto la responsabilità dei Direttori di Dipartimento, tenuti a garantire la qualità delle prestazioni usando al meglio le risorse umane, tecnologiche ed economiche. L'obiettivo dichiarato è una formazione continua per obiettivi che <strong>riduca la mobilità passiva</strong>, cioè i calabresi che devono curarsi fuori regione.</p>

<p>C'è poi un passaggio che in Calabria pesa più di ogni altro: la nuova organizzazione per Dipartimenti «consentirà una <strong>rivisitazione dei "Punti nascita"</strong> chiusi perché al di sotto dei 500 parti annui».</p>

<h3>2. Le Aziende Sanitarie Territoriali (AST)</h3>

<blockquote style="border-left:4px solid #e8900a;margin:22px 0;padding:4px 0 4px 20px;color:#444;font-style:italic">
<p>«L'istituzione delle <strong>AST</strong> consentirà ai management aziendali di dedicarsi, finalmente, alla programmazione e allo sviluppo delle attività inerenti la "Medicina Distrettuale" con particolare attenzione alle Case e agli Ospedali della Comunità e alle Centrali Operative Territoriali (COT), alla "Salute Mentale", al "Materno Infantile", alla "Riabilitazione", alla Prevenzione, alla Sanità Pubblica Veterinaria, alla Medicina Legale.»</p>
</blockquote>

<p>È la parte che riguarda la vita di tutti i giorni: la sanità <strong>vicino a casa</strong>, quella che dovrebbe evitare di finire al pronto soccorso per una cosa che si poteva curare prima. La petizione si chiude chiedendo di firmare «per costruire una sanità inclusiva, di prossimità, di iniziativa e efficiente in Calabria».</p>

<h2>Chi l'ha sottoscritta</h2>

<p>Oltre alla prima firma di <strong>Rubens Curia</strong>, portavoce regionale di Comunità Competente, il testo porta in calce <strong>51 sottoscrittori</strong>: presidenti di associazioni di malati e di disabili, di cooperative sociali, di comitati per le Case della Comunità, rappresentanti dei sindacati dei medici di famiglia e dei pediatri, e primari ed ex direttori di reparti ospedalieri calabresi. L'elenco completo, nome per nome, si legge nella pagina della petizione.</p>

<h2>A che punto è</h2>

<div class="box-info">
<strong>&#x1F4CA; I numeri al 12 agosto 2026</strong>
Petizione aperta il <strong style="display:inline">9 agosto 2026</strong>. Firme raccolte: <strong style="display:inline">239</strong>. Obiettivo dichiarato: <strong style="display:inline">500</strong>. Mancano poco più di duecento firme: è un traguardo alla portata, e ogni firma conta.
</div>

''' + BOTTONE_FIRMA + '''

<p><em>La petizione «Per una compiuta riforma della Sanità in Calabria» è promossa da <strong>Comunità Competente</strong>; i contenuti e le richieste sono suoi e sono riportati qui seguendo il testo pubblicato su Change.org, senza aggiunte. <strong>Amilcare Mollica</strong> l'ha portata all'attenzione di Partecipazione Attiva, che la <strong>sostiene</strong>: il nostro ruolo è diffonderla e invitare a firmare.</em></p>

</article>
'''

BODY_SPANU_2023 = '''
<article class="article-wrap">

<div class="box-info">
<strong>&#x1F4CC; Che cos&#8217;&egrave; questa pagina</strong>
Il 20 novembre 2023, nella Sala dei Gruppi Parlamentari della Camera dei Deputati, si &egrave; tenuto il convegno <strong style="display:inline">&laquo;Una Italia Positiva&raquo;</strong>, organizzato dall&#8217;associazione <strong style="display:inline">Moneta Positiva</strong>. Per Partecipazione Attiva intervenne <strong style="display:inline">Luigi Spanu</strong>. Qui sotto c&#8217;&egrave; <strong style="display:inline">quello che disse, parola per parola</strong>: la trascrizione dell&#8217;audio, verificata sulla registrazione. Il commento su cosa &egrave; successo dopo &egrave; della redazione ed &egrave; tenuto separato.
</div>

<h2>&#x1F4F9; L&#8217;intervento</h2>

<p>La registrazione integrale del convegno &egrave; pubblicata dall&#8217;associazione <strong>Moneta Positiva</strong> sul proprio canale. Il riquadro qui sotto parte e si ferma sull&#8217;intervento di Luigi Spanu: <strong>dal minuto 4:01:09 al 4:05:58</strong>, quattro minuti e quarantanove.</p>

<div style="position:relative;padding-bottom:56.25%;height:0;overflow:hidden;border-radius:10px;margin:1.5em 0">
  <iframe
    src="https://www.youtube-nocookie.com/embed/IATxsYfevg0?start=14469&amp;end=14758&amp;rel=0"
    title="Luigi Spanu al convegno «Una Italia Positiva» — Camera dei Deputati, 20 novembre 2023"
    style="position:absolute;top:0;left:0;width:100%;height:100%;border:0"
    loading="lazy"
    allowfullscreen>
  </iframe>
</div>

<p style="font-size:.9em;color:#666">Se il riquadro non partisse dal punto giusto, <a href="https://www.youtube.com/watch?v=IATxsYfevg0&amp;t=14469s" rel="noopener">si apre su YouTube gi&agrave; al minuto dell&#8217;intervento</a>. Il convegno intero dura quattro ore e sette minuti: la scaletta di tutti i relatori sta nella descrizione del video.</p>

<h2>Il convegno</h2>

<p>&laquo;Una Italia Positiva &mdash; il convegno per far risorgere il Belpaese&raquo; si tenne <strong>luned&igrave; 20 novembre 2023</strong>, dalle 12:30 alle 16:30, nella Sala dei Gruppi Parlamentari della Camera. Lo organizz&ograve; l&#8217;associazione <strong>Moneta Positiva</strong>, presieduta dall&#8217;ingegnere <strong>Fabio Conditi</strong>: nella prima parte si presentavano proposte concrete per l&#8217;economia italiana, nella seconda politici, giornalisti e portatori di interesse erano invitati a dire cosa ne pensassero.</p>

<p>Partecipazione Attiva era in quella seconda parte. L&#8217;intervento di Luigi Spanu dura <strong>quattro minuti e quarantatr&eacute;</strong>, e affronta due cose: che tipo di soggetto politico &egrave; Partecipazione Attiva, e una proposta operativa per far partire subito lo strumento di cui si stava discutendo.</p>

<h2>1. &laquo;Non abbiamo capi, non abbiamo segretari&raquo;</h2>

<p>Spanu apre presentandosi, e la prima cosa che spiega &egrave; perch&eacute; il movimento non somiglia agli altri:</p>

<blockquote style="border-left:4px solid #e8900a;margin:22px 0;padding:4px 0 4px 20px;color:#444;font-style:italic">
<p>&laquo;Non siamo un partito tradizionale perch&eacute; noi abbiamo uno statuto in cui non abbiamo capi, non abbiamo segretari, non abbiamo leader: noi abbiamo leader solo le nostre idee.&raquo;</p>
</blockquote>

<p>&Egrave; la stessa impostazione che regge oggi lo Statuto del movimento. Nel 2023 Spanu parlava in qualit&agrave; di <strong>membro del comitato di garanzia</strong> &mdash; &egrave; diventato portavoce in seguito: chi legge tenga presente che le cariche citate sono quelle di allora.</p>

<h2>2. Da dove nasce il rapporto con Moneta Positiva</h2>

<blockquote style="border-left:4px solid #e8900a;margin:22px 0;padding:4px 0 4px 20px;color:#444;font-style:italic">
<p>&laquo;Questa idea di Moneta Positiva, coltivata due anni fa quando ci siamo conosciuti, &egrave; stata presa ed elaborata, e attualmente ne abbiamo fatto oggetto del nostro manifesto, perch&eacute; riteniamo che le idee devono essere quelle che devono essere portate all&#8217;attenzione dei cittadini.&raquo;</p>
</blockquote>

<p>Due anni prima del novembre 2023 significa <strong>2021</strong>: &egrave; il conto che torna con quanto il movimento dichiara oggi, cio&egrave; di sostenere le iniziative di Moneta Positiva da oltre quattro anni. Non &egrave; un&#8217;adesione recente n&eacute; un&#8217;alleanza elettorale: &egrave; una convergenza su un contenuto, entrata nel manifesto.</p>

<h2>3. Dare peso a chi fa attivit&agrave; civica</h2>

<p>La parte pi&ugrave; ampia dell&#8217;intervento riguarda un problema di rappresentanza. Spanu ragiona su un territorio comunale in cui esistono cento associazioni &mdash; sanit&agrave;, trasporti, qualsiasi materia &mdash; ognuna esperta del proprio campo, e nessuna riconosciuta:</p>

<blockquote style="border-left:4px solid #e8900a;margin:22px 0;padding:4px 0 4px 20px;color:#444;font-style:italic">
<p>&laquo;La soluzione, un progetto che abbiamo chiamato <strong>dall&#8217;astensione alla partecipazione</strong>, consente di dare dignit&agrave; di rappresentanza a tutti coloro che fanno attivit&agrave; civica nelle associazioni, e non certo nei partiti tradizionali, dove per entrare devi bussare: chi sei, chi ti manda e quanti voti hai.&raquo;</p>
</blockquote>

<div class="box-info">
<strong>&#x1F41D; Il seguito di quell&#8217;idea, per quanto risulta</strong>
Un progetto con quel nome <strong style="display:inline">non compare oggi nei materiali del movimento</strong>. L&#8217;obiettivo per&ograve; &egrave; quello su cui lavora la <a href="rete-ape.html">Rete APE</a>, l&#8217;Assemblea Popolare Ecumenica elaborata da <strong style="display:inline">Angelo Nicotra</strong>: dare peso paritario ai soggetti civici invece di lasciarli frammentati. Se sia lo stesso progetto con un altro nome, o una strada diversa arrivata allo stesso punto, dai documenti pubblici non si ricava.
</div>

<h2>4. La proposta operativa: un progetto pilota</h2>

<p>Nel finale Spanu smette di descrivere e avanza una proposta. Il ragionamento &egrave; questo: la piattaforma tecnica esiste ed &egrave; pronta per essere provata; una legge richiede tempo; allora si trovi un <strong>percorso ponte</strong>.</p>

<blockquote style="border-left:4px solid #e8900a;margin:22px 0;padding:4px 0 4px 20px;color:#444;font-style:italic">
<p>&laquo;Perch&eacute; non fare, in attesa che ci sia una legge, un percorso ponte che dia la possibilit&agrave; allo Stato di mettere in atto un <strong>progetto pilota, gestito dal MEF</strong>, con la piattaforma funzionante, in maniera tale che tutti possano vedere le reali funzionalit&agrave; dello strumento? E farlo su una realt&agrave; che io proporrei possa essere quella regionale dell&#8217;<strong>Emilia-Romagna</strong>. [&hellip;] Vedere e toccare: la piattaforma funziona? S&igrave;. Mettiamola in prova. E vediamo i politici dei partiti tradizionali che cosa dicono.&raquo;</p>
</blockquote>

<h2>Cosa &egrave; successo dopo</h2>

<div class="box-info">
<strong>&#x2696;&#xFE0F; I due lati, senza sconti</strong>
<strong style="display:inline">Quello che non &egrave; accaduto:</strong> a quasi tre anni di distanza, un progetto pilota gestito dal MEF <strong style="display:inline">non risulta avviato</strong>, n&eacute; in Emilia-Romagna n&eacute; altrove. La proposta fatta quel giorno, come proposta, non ha avuto seguito.<br><br>
<strong style="display:inline">Quello che &egrave; accaduto:</strong> lo strumento ha continuato la sua strada. Nel <strong style="display:inline">marzo 2024</strong> il SIRE &egrave; stato presentato alla Regione Emilia-Romagna per l&#8217;emergenza alluvione; il <strong style="display:inline">3 giugno 2025</strong> &egrave; stato illustrato alla Camera; il <strong style="display:inline">9 aprile 2026</strong>, sempre alla Camera, &egrave; diventato una <a href="spanu-sire.html">proposta di legge vera e propria</a>, con Partecipazione Attiva presente in sala.
</div>

<p>Che la regione indicata da Spanu nel novembre 2023 sia poi la stessa a cui il SIRE &egrave; stato presentato nel marzo 2024 &egrave; un fatto. <strong>Non &egrave; un rapporto di causa</strong>: l&#8217;alluvione del maggio 2023 aveva reso l&#8217;Emilia-Romagna il caso pi&ugrave; evidente per chiunque ragionasse di emergenze da finanziare in fretta, e non serve il nostro intervento per spiegare quella scelta. Registriamo la coincidenza, non ci costruiamo sopra un merito.</p>

<h2>Il testo integrale</h2>

<p>Trascrizione dell&#8217;audio dell&#8217;intervento, dall&#8217;inizio alla fine. La punteggiatura &egrave; stata sistemata per la lettura; le parole no. &Egrave; parlato, e come tutto il parlato ha riprese e correzioni a voce.</p>

<blockquote style="border-left:4px solid #8a4e00;background:#fff8ee;margin:22px 0;padding:18px 22px;color:#333;border-radius:0 12px 12px 0">
<p>&laquo;Fabio, grazie di nuovo. Due parole per presentarmi, innanzitutto, perch&eacute; sono qui grazie al tuo invito, ma noi ci conosciamo da due anni perch&eacute; abbiamo fatto gi&agrave; due eventi, e quindi conosciamo molto bene Moneta Positiva.</p>
<p>Sono qui in rappresentanza perch&eacute; sono membro del comitato di garanzia di un nuovo soggetto politico, su cui &mdash; virgolette &mdash; non sono d&#8217;accordo sui contenitori, perch&eacute; noi non siamo un partito politico tradizionale, ma siamo un partito politico diverso. La Costituzione vuole i partiti; parlerei invece del come ritrovare quella dignit&agrave; di rappresentanza delle associazioni, a cui si riferiva l&#8217;intervento precedente.</p>
<p>Non siamo un partito tradizionale perch&eacute; noi abbiamo uno statuto in cui non abbiamo capi, non abbiamo segretari, non abbiamo leader: noi abbiamo leader solo le nostre idee. Quindi questa idea di Moneta Positiva, coltivata due anni fa quando ci siamo conosciuti, &egrave; stata presa ed elaborata, e attualmente ne abbiamo fatto oggetto del nostro manifesto, perch&eacute; riteniamo che le idee devono essere quelle che devono essere portate all&#8217;attenzione dei cittadini.</p>
<p>Quindi chi si avvicina a Partecipazione Attiva avr&agrave; modo di conoscere un partito &mdash; chiamiamolo partito &mdash; partito di impegno civico e non di politica, che porta avanti giustamente un percorso politico innovativo, soprattutto per aiutare questi analfabeti, l&#8217;analfabetismo politico che porta all&#8217;astensionismo ormai evidente.</p>
<p>E su questo voglio dire, perch&eacute; avete toccato l&#8217;argomento: nelle idee che stiamo valutando esiste anche un progetto che d&agrave; dignit&agrave; di rappresentanza a tutti i cittadini attivi nel territorio, che non devono essere chiaramente soltanto coloro che partecipano in maniera attiva ai partiti.</p>
<p>Allora, diciamo: se &egrave; vero che nel territorio &mdash; ragiono su un territorio comunale, ma vale per il regionale e vale anche per il nazionale &mdash; se &egrave; vero che nel territorio comunale dove ognuno di noi vive esistono cento associazioni (faccio un numero, ma fatelo vostro il concetto), queste associazioni, esperte ognuna &mdash; mondo sanitario, trasporti, qualsiasi argomento &mdash; sono associazioni che hanno dignit&agrave; di essere riconosciute in quanto tali dal punto di vista della rappresentanza istituzionale.</p>
<p>Come fare? La domanda &egrave;: noi stiamo cercando una soluzione. La soluzione, un progetto che abbiamo chiamato &laquo;dall&#8217;astensione alla partecipazione&raquo;, consente di dare dignit&agrave; di rappresentanza a tutti coloro che fanno attivit&agrave; civica nelle associazioni, e non certo nei partiti tradizionali, dove per entrare devi bussare: chi sei, chi ti manda e quanti voti hai.</p>
<p>Allora, noi non abbiamo fatto l&#8217;esperienza di partecipazione passiva nei partiti tradizionali; oggi l&#8217;abbiamo chiamata Partecipazione Attiva perch&eacute; &egrave; innovativa proprio nell&#8217;approccio.</p>
<p>Quindi mi fermo qui, per dirvi che noi abbiamo fatto la nostra idea e vogliamo fare una proposta, perch&eacute; siamo anche quelli che fanno le proposte. Visto che la piattaforma &egrave; arrivata a una situazione tale da essere testata &mdash; perch&eacute; nei progetti informatici si parla di progetto pilota &mdash; perch&eacute; non fare, in attesa che ci sia una legge, un percorso ponte che dia la possibilit&agrave; allo Stato di mettere in atto un progetto pilota, gestito dal MEF, con la piattaforma funzionante, in maniera tale che tutti possano vedere le reali funzionalit&agrave; del pacchetto, quindi dello strumento? E farlo su una realt&agrave; che io proporrei possa essere quella regionale dell&#8217;Emilia-Romagna.</p>
<p>Perch&eacute;, visto che avete scritto questa benedetta lettera, che si pu&ograve; fare un intervento con la piattaforma, facciamo questa richiesta diretta: vedere e toccare. La piattaforma funziona? S&igrave;. Mettiamola in prova: progetto pilota, regione di riferimento, Emilia-Romagna. E vediamo i politici dei partiti tradizionali &mdash; perch&eacute; io mi voglio differenziare &mdash; che cosa dicono.</p>
<p>Questo &egrave; il messaggio che porta Partecipazione Attiva. Grazie per l&#8217;ascolto.&raquo;</p>
</blockquote>

<p style="font-size:.88em;color:#666;border-left:3px solid #ddd;padding-left:16px;margin:18px 0"><strong>Nota sul parlato.</strong> Nel quarto capoverso Spanu dice &laquo;per aiutare questi analfabeti, l&#8217;analfabetismo politico&raquo;: &egrave; una ripresa a voce, di quelle normali quando si parla a braccio, e la parola buona &egrave; quella con cui si corregge subito dopo. <strong>Analfabetismo politico</strong> &egrave; un&#8217;espressione consolidata e indica la mancanza di strumenti per orientarsi nella vita pubblica &mdash; una responsabilit&agrave; di chi quegli strumenti non li ha dati, non un giudizio su chi non li ha ricevuti. La riportiamo com&#8217;&egrave; perch&eacute; le parole di chi parla non si ritoccano.</p>

<h2>A settembre ne parliamo</h2>

<p>Il SIRE &egrave; uno di quei temi che in novanta secondi non entrano. Per questo <strong>a settembre</strong> torna sulla WebTV del movimento, insieme agli <a href="settembre-2026-appuntamenti.html">altri appuntamenti gi&agrave; annunciati</a>: cosa sono i crediti d&#8217;imposta cedibili, perch&eacute; non sono una moneta alternativa, e a che punto &egrave; arrivata la proposta di legge dopo il 9 aprile. Data e relatore verranno annunciati su queste pagine.</p>

<p><em>Il convegno &laquo;Una Italia Positiva&raquo; del 20 novembre 2023 &egrave; stato organizzato dall&#8217;associazione <strong>Moneta Positiva</strong>, che ne pubblica la registrazione integrale sul proprio canale YouTube; le riprese in sala sono di <strong>Byoblu</strong>, nell&#8217;ambito della trasmissione &laquo;Democrazia in corso&raquo;. Il video qui sopra &egrave; <strong>richiamato dalla fonte</strong>, non ricaricato da noi. Il testo dell&#8217;intervento &egrave; trascritto dall&#8217;audio e verificato. Le considerazioni della sezione &laquo;Cosa &egrave; successo dopo&raquo; sono della redazione di Partecipazione Attiva e non sono attribuibili a Luigi Spanu, che nel novembre 2023 non poteva farle.</em></p>

</article>
'''

BODY_ANTONIO_QUARTIERI = '''
<article class="article-wrap">

<div class="box-info">
<strong>&#x1F4CC; Che cos&#8217;&egrave; questa pagina</strong>
Antonio Cristiano, del Direttivo di Partecipazione Attiva e conduttore di <strong style="display:inline">&laquo;Parler&ograve;&raquo;</strong> su Partecipazione Attiva WebTV e su TV Flegrea, comincia a girare i quartieri della <strong style="display:inline">Municipalit&agrave; 10</strong> con la telecamera accesa. Qui trovi <strong style="display:inline">che cosa far&agrave;</strong>, <strong style="display:inline">quello che ha gi&agrave; pubblicato</strong> e <strong style="display:inline">come segnalargli un problema</strong> del tuo quartiere.
</div>

<p><img src="images/antonio-quartieri-manifesto.webp" alt="Manifesto: Antonio Cristiano, conduttore di Parler&ograve; su Partecipazione Attiva WebTV e TV Flegrea. Vengo a vedere, poi lo racconto." style="width:100%;max-width:520px;display:block;margin:0 auto 26px;border-radius:12px;box-shadow:0 8px 26px rgba(0,0,0,.18)"></p>

<h2>&#x1F3D8;&#xFE0F; Vengo a vedere, poi lo racconto</h2>

<p>Il metodo &egrave; semplice e si vede tutto: <strong>si va sul posto</strong>, si guarda, si filma, e poi <strong>si pubblica</strong>. Sopralluoghi, video, foto e articoli sui problemi veri di <strong>Bagnoli, Fuorigrotta, Agnano e Cavalleggeri d&#8217;Aosta</strong>: strade, mercati, scuole, trasporti, spazi pubblici chiusi da anni.</p>

<p>Non &egrave; una raccolta di lamentele. Ogni sopralluogo prova a rispondere a tre domande: <strong>che cosa non funziona</strong>, <strong>di chi &egrave; la competenza</strong> per metterci mano, e <strong>che cosa si potrebbe farci</strong>. Il materiale esce su <strong>Partecipazione Attiva WebTV</strong>, su <strong>TV Flegrea</strong> e su questo sito, e resta consultabile a chiunque: ai cittadini per sapere come stanno le cose, agli uffici per non poter dire che non lo sapevano.</p>

<h2>&#x1F4E3; Hai un problema nel tuo quartiere?</h2>

<div class="box-info">
Una strada che nessuno sistema, un mercato lasciato andare, una scuola senza manutenzione, un&#8217;area verde diventata deposito, una fermata senza pensilina.<br><br>
<strong style="display:inline">Raccontamelo: vengo a vederlo, lo filmo e lo pubblico.</strong><br>
&#x1F4E7; <a href="mailto:partecipazioneattiva21@gmail.com">partecipazioneattiva21@gmail.com</a>
</div>

<p>Scrivere &egrave; utile anche quando il problema sembra piccolo: sono le cose piccole e ripetute &mdash; un marciapiede rotto, un cassonetto sempre pieno, un lampione spento da mesi &mdash; che raccontano come viene trattato un quartiere.</p>

<h2>&#x2705; Il lavoro &egrave; gi&agrave; cominciato</h2>

<p>Questo annuncio non parte da zero. Sul sito ci sono gi&agrave; due lavori firmati da Antonio Cristiano, ed &egrave; il modo pi&ugrave; onesto di far vedere che cosa aspettarsi.</p>

<p><strong>&#x1F3AC; Il sopralluogo a Cavalleggeri d&#8217;Aosta &mdash; 22 luglio 2026.</strong> Video girato lungo <strong>via Marco Polo</strong>: le facciate che potrebbero diventare un museo di murales a cielo aperto, l&#8217;area del mercatino e degli ambulanti da riqualificare, e l&#8217;edificio abbandonato dove ci starebbe <strong>un parco giochi con parcheggio e fermata dell&#8217;autobus</strong> a servizio di via Marco Polo e via Campigna. La proposta &egrave; rivolta al Comune di Napoli e alla Municipalit&agrave; 10.<br>
&rarr; <a href="video-cavalleggeri-sopralluogo.html">Guarda il sopralluogo</a> &nbsp;&middot;&nbsp; <a href="cavalleggeri-cielo-aperto.html">leggi la proposta per intero</a></p>

<p><strong>&#x1F3E5; La sanit&agrave; pubblica &mdash; 16 aprile 2026.</strong> Il video sulla crisi del servizio sanitario: <strong>4,5 milioni di italiani hanno rinunciato a curarsi nel 2025</strong> secondo i dati ISTAT, con liste d&#8217;attesa che arrivano a due anni.<br>
&rarr; <a href="cristiano-sanita.html">Guarda il video</a></p>

<h2>&#x1F4FA; Dove esce</h2>

<p><strong>&laquo;Parler&ograve;&raquo;</strong>, il Salotto Culturale Napoletano ideato e condotto da Antonio Cristiano, va in onda su <strong>TV Flegrea</strong> ed &egrave; raccolto su <strong>Partecipazione Attiva WebTV</strong>. I sopralluoghi e gli articoli escono su questo sito, nella <a href="webtv.html">WebTV</a> e nella sezione dedicata a <a href="napoli.html">Napoli</a>.<br>
&rarr; <a href="parlero.html">La pagina di Parler&ograve;</a></p>

</article>
'''

BODY_STABILICUM_SENATO = '''
<article class="article-wrap">
<style>
.fonte{font-size:.78em;color:#6c6c6c;margin-top:-6px;margin-bottom:22px;font-style:italic;line-height:1.5}
.pa-tbl{width:100%;border-collapse:collapse;margin:22px 0;font-family:montserrat,sans-serif;font-size:.86em}
.pa-tbl th,.pa-tbl td{border:1px solid #f0e6d3;padding:9px 12px;text-align:left}
.pa-tbl th{background:#fff8ee;font-weight:700}
.pa-tbl td:first-child{font-weight:600}
</style>


<div class="box-info" style="background:#fff4e0;border-color:#ffb84d">
<strong>&#x1F534; Aggiornamento del 10 settembre &mdash; il Senato ha bocciato le preferenze pure</strong><br><br>
L&#8217;Aula del Senato ha respinto, con <strong>68 s&igrave; e 99 no</strong>, il subemendamento a prima firma del senatore dem <strong>Dario Parrini</strong> che voleva sopprimere i capilista bloccati e introdurre il voto di preferenza puro per tutti i candidati. Sulla proposta il governo si era rimesso all&#8217;Aula; il centrodestra ha votato compatto contro. Dai banchi delle opposizioni sono partiti cori di &laquo;Vergogna!&raquo;. Restano quindi in piedi, salvo nuovi emendamenti prima del voto finale del 15 settembre, i <strong>capilista bloccati</strong> con preferenza limitata a partire dal secondo nome &mdash; la formula descritta pi&ugrave; sotto.
<p class="fonte" style="margin-top:10px"><em>Fonte: diretta parlamentare, Il Messaggero, 10 settembre 2026.</em></p>
<p style="margin-top:6px">&rarr; La preferenza vera resta chiesta dalle tre leggi di iniziativa popolare di Voto LibEguale</p>
</div>

<div class="box-info">
<strong>&#x1F4CC; Che cos&#8217;&egrave; questa pagina</strong>
Lo <strong style="display:inline">Stabilicum</strong> &mdash; la nuova legge elettorale approvata dalla Camera il 16 luglio 2026 &mdash; &egrave; ora in commissione Affari costituzionali al Senato, dove sono stati depositati <strong style="display:inline">quasi settecento emendamenti</strong>. Qui trovi <strong style="display:inline">che cosa si vota e quando</strong>, <strong style="display:inline">che cosa cambierebbe per chi vota</strong> e <strong style="display:inline">chi sostiene che cosa</strong>. Ogni informazione porta la sua fonte.
</div>

<h2>&#x1F5D3;&#xFE0F; Il calendario</h2>

<p>La commissione Affari costituzionali del Senato ha impegnato un&#8217;intera giornata nell&#8217;illustrazione dei <strong>quasi 700 emendamenti</strong>. Il voto sugli emendamenti &egrave; cominciato il 3 settembre; luned&igrave; 7 e marted&igrave; 8 la commissione riprende, e <strong>mercoled&igrave; 9 settembre il testo va in Aula</strong> &mdash; <strong>senza mandato al relatore</strong>, il che vuol dire che la commissione non ha chiuso il lavoro e la partita si sposta interamente in Aula. Il <strong>voto finale &egrave; atteso per il 15 settembre</strong>.</p>
<p class="fonte"><em>Fonte: Adriana Logroscino, «Legge elettorale, il Senato ora sceglie», Corriere della Sera, 3 settembre 2026, p. 8.</em></p>

<h2>&#x2696;&#xFE0F; Il nodo: il ballottaggio</h2>

<p>L&#8217;emendamento del senatore <strong>Marcello Pera</strong> (Fratelli d&#8217;Italia, ex presidente del Senato) introdurrebbe un <strong>secondo turno</strong> fra le due coalizioni che superano il <strong>38%</strong> ma non raggiungono il <strong>48%</strong>. &Egrave; la modifica pi&ugrave; discussa, e divide la maggioranza.</p>

<p><strong>La Lega &egrave; contraria.</strong> Matteo Salvini: <em>&laquo;Siamo contrari al ballottaggio. Abbiamo firmato un accordo che prevede le liste e le preferenze. Basta&raquo;</em>, e annuncia che chieder&agrave; agli alleati di non votare l&#8217;emendamento. <strong>Fratelli d&#8217;Italia prende tempo</strong>: il partito della premier fa sapere che si va avanti <em>&laquo;solo con l&#8217;ok degli alleati&raquo;</em>. Lo stesso Pera: <em>&laquo;Decider&ograve; avendo sentito la maggioranza. Ma non metter&ograve; in testa lo scolapasta per fare l&#8217;eroe&raquo;</em>.</p>
<p class="fonte"><em>Fonti: «Ballottaggio, il no di Salvini. Fratelli d&#8217;Italia prende tempo», Il Sole 24 Ore, 3 settembre 2026, pp. 1 e 10; Carmelo Caruso, «Pera: non faccio l&#8217;eroe sul ballottaggio», Il Foglio, 3 settembre 2026, pp. 1 e 5; Serena Riformato, «Melonellum, maggioranza in tilt», la Repubblica, 3 settembre 2026, p. 10.</em></p>

<div class="box-info">
<strong>&#x2696;&#xFE0F; Le due tesi, per intero</strong><br><br>
<strong>Chi &egrave; a favore</strong> sostiene che il ballottaggio eviti la palude parlamentare quando nessuno vince, tolga alle forze estreme il potere di ricatto e obblighi le coalizioni a essere coerenti prima del voto. Il costituzionalista <strong>Stefano Ceccanti</strong> ricorda che la Corte costituzionale, con la sentenza sull&#8217;Italicum, <strong>non ha bocciato il ballottaggio in s&eacute;</strong>, ma quel particolare modo di costruirlo, e che un secondo turno fra coalizioni gi&agrave; rappresentative al primo turno &egrave; legittimo.<br><br>
<strong>Chi &egrave; contrario</strong> osserva che con il ballottaggio la minoranza che ottiene il premio diventa ancora pi&ugrave; piccola &mdash; sotto il 20% degli italiani &mdash; rispetto al potere che le viene assegnato, e che la discussione non sta avvenendo nel merito ma <strong>in funzione di un singolo avversario</strong>.<br>
<em>Fonti: Stefano Ceccanti, «No al doppio turno? Rischio ingovernabilit&agrave;», Quotidiano Nazionale, 3 settembre 2026, p. 8; Agostino Giovagnoli, «La democrazia non &egrave; di parte», Avvenire, 3 settembre 2026, pp. 1 e 14.</em>
</div>

<h2>&#x1F50D; Le altre modifiche in discussione</h2>

<p><strong>La soglia del premio potrebbe scendere.</strong> Un emendamento della senatrice di Fratelli d&#8217;Italia <strong>Paola Ambrogio</strong> chiede di assegnare il premio a chi raggiunge il <strong>41%</strong> dei voti anzich&eacute; il 42% previsto oggi.</p>

<p><strong>La norma &laquo;anti-cespugli&raquo; &egrave; in bilico.</strong> &Egrave; lo sbarramento al <strong>3%</strong> che annulla i voti dei partiti sotto quella soglia dentro una coalizione. Fratelli d&#8217;Italia ha depositato un testo per <strong>eliminarla del tutto</strong> e un altro per riportarla all&#8217;<strong>1%</strong>; Forza Italia la vorrebbe al <strong>2%</strong>.</p>

<p><strong>Le preferenze tornano, ma con i capilista bloccati.</strong> &Egrave; la formula gi&agrave; bocciata alla Camera per un solo voto, con in pi&ugrave; l&#8217;<strong>alternanza di genere a partire dal secondo eletto</strong>. L&#8217;opposizione la definisce <em>&laquo;una clava contro le donne&raquo;</em>: i capilista sono <strong>196 per il centrodestra</strong> e, sui 70 seggi legati al premio, <strong>solo 28 sono candidate</strong>. La senatrice del Pd <strong>Sandra Zampa</strong> la chiama <em>&laquo;una falsa proposta di preferenze&raquo;</em>, perch&eacute; i capilista restano scelti dalle segreterie.</p>

<p><strong>Voto fuori sede.</strong> Alla Camera la norma &egrave; stata votata all&#8217;unanimit&agrave;. Al Senato un emendamento della senatrice di Fratelli d&#8217;Italia <strong>Domenica Spinelli</strong> estende il diritto al voto a distanza anche ai <strong>caregiver</strong>.</p>
<p class="fonte"><em>Fonti: Il Sole 24 Ore, 3 settembre 2026, pp. 1 e 10; la Repubblica, 3 settembre 2026, p. 10; Alessandra Arachi, intervista a Sandra Zampa, Corriere della Sera, 3 settembre 2026, p. 8.</em></p>

<h2>&#x1F4CA; Il sondaggio, e come va letto</h2>

<p>YouTrend ha simulato l&#8217;effetto del ballottaggio per l&#8217;Istituto Cattaneo su un campione di <strong>1.200 maggiorenni</strong>, intervistati fra il <strong>1&deg; e il 2 settembre 2026</strong>, con un margine di errore dichiarato del <strong>&plusmn;2,8%</strong>.</p>

<table class="pa-tbl">
<tr><th></th><th>Primo turno</th><th>Ballottaggio</th></tr>
<tr><td>Campo largo</td><td>44,4%</td><td>49,8%</td></tr>
<tr><td>Centrodestra</td><td>38,1%</td><td>51,1%</td></tr>
<tr><td>Futuro Nazionale</td><td>8,2%</td><td>&mdash;</td></tr>
<tr><td>Polo centrista</td><td>5,4%</td><td>&mdash;</td></tr>
<tr><td>Indecisi e astenuti</td><td>36,6%</td><td>36,6%</td></tr>
</table>

<p>&#x26A0;&#xFE0F; <strong>&Egrave; una simulazione, non un risultato.</strong> Il vantaggio di oltre sei punti al primo turno si rovescia al secondo perch&eacute; oltre l&#8217;<strong>82%</strong> degli elettori di Futuro Nazionale tornerebbe a votare al ballottaggio, quasi tutti per il centrodestra. Il presidente di YouTrend <strong>Giovanni Diamanti</strong> avverte che <em>&laquo;non significa che il campo largo sia fuori dai giochi&raquo;</em>, visto che lo scarto sarebbe di due punti, dentro il margine d&#8217;errore. E gli indecisi sono oltre un terzo.</p>
<p class="fonte"><em>Fonte: Gabriella Cerami, «Ribaltone al secondo turno», la Repubblica, 3 settembre 2026, pp. 1 e 11; elaborazione YouTrend.</em></p>

<h2>&#x1F5E3;&#xFE0F; Che cosa ne pensa Partecipazione Attiva</h2>

<p>La nostra posizione non cambia con il ballottaggio, perch&eacute; riguarda un punto che nessuno degli emendamenti in discussione tocca: <strong>chi sceglie gli eletti</strong>.</p>

<p>Le preferenze reintrodotte <strong>con i capilista bloccati</strong> lasciano in piedi esattamente il problema che avevamo indicato a luglio: i primi nomi &mdash; quelli che entrano quasi sempre &mdash; continuano a essere scelti dalle segreterie, non dagli elettori. Cambiare la soglia del premio dal 42 al 41%, o spostare lo sbarramento dal 3 all&#8217;1%, sono aggiustamenti fra partiti: non restituiscono al cittadino la scelta del proprio rappresentante.</p>

<p>Resta valido quanto scritto dal portavoce nazionale <strong>Luigi Spanu</strong> il 17 luglio: non siamo contrari alla stabilit&agrave; di governo, che &egrave; un obiettivo legittimo; siamo contrari al fatto che <strong>le regole del voto le scriva una parte sola</strong>, e che si tolga ai cittadini la possibilit&agrave; di scegliere chi li rappresenta.<br>
&rarr; <a href="stabilicum-nota-spanu-17lug2026.html">La nota completa del portavoce</a> &nbsp;&middot;&nbsp; <a href="stabilicum.html">Lo Stabilicum spiegato ai cittadini</a></p>

</article>
'''

BODY_MAPPA_DANIELE = r"""<style>.pa-fig{margin:32px 0}.pa-yt{width:100%;max-width:760px;margin:0 auto}.pa-yt button{display:block;width:100%;padding:0;border:0;background:none;cursor:pointer;position:relative;line-height:0}.pa-yt img,.pa-yt iframe{width:100%;aspect-ratio:16/9;height:auto;display:block;border:0;border-radius:14px;box-shadow:0 6px 20px rgba(0,0,0,.12)}.pa-yt-play{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}.pa-yt-play svg{width:78px;height:78px}.pa-yt button:hover .pa-yt-play svg,.pa-yt button:focus .pa-yt-play svg{width:88px;height:88px}.pa-fig figcaption{font-family:montserrat,sans-serif;font-size:.85em;color:#9c5b00;margin-top:14px;text-align:center;font-weight:700;max-width:620px;margin-left:auto;margin-right:auto;line-height:1.5}.pa-trascr{margin:26px auto 0;max-width:760px;border:1px solid #f0e6d3;border-radius:12px;padding:12px 16px;background:#fffdf8}.pa-trascr summary{font-family:montserrat,sans-serif;font-weight:700;color:#8a4e00;cursor:pointer}.pa-trascr-testo{margin-top:12px;font-size:.95em;line-height:1.75}.pa-cta{display:block;max-width:420px;margin:30px auto;text-align:center;background:#e07b00;color:#fff;font-family:montserrat,sans-serif;font-weight:700;padding:16px 22px;border-radius:12px;text-decoration:none}.pa-cta:hover{background:#c26a00}</style>

<h2>Non mancano i cittadini attivi. Manca che si vedano.</h2>

<p>C&rsquo;&egrave; una frase che in ogni assemblea civica torna sempre uguale: <em>&laquo;il problema &egrave; che siamo divisi&raquo;</em>. Tutti annuiscono, e poi ognuno torna nel proprio gruppo.</p>

<p><strong>Daniele Tandura</strong>, membro del Direttivo di Partecipazione Attiva, prende quella frase e prova a trasformarla in uno strumento. &Egrave; il primo dei sei appuntamenti di settembre sulla WebTV, e dura un quarto d&rsquo;ora: il tempo che serve a spiegare una cosa senza tagliarla.</p>

<h2>Il punto da cui parte</h2>

<p>Non parte dalla mappa. Parte da quanti siamo.</p>

<blockquote><p>&laquo;Chi non va a votare non &egrave; una minoranza. Non &egrave; una piccola minoranza.&raquo;</p></blockquote>

<p>Il dato gli d&agrave; ragione. Alle politiche del 25 settembre 2022, fra Italia ed estero, <strong>20.101.798 elettori non sono andati a votare</strong>: il 39,6% degli aventi diritto, quaranta su cento. Sono i numeri del Ministero dell&rsquo;Interno &mdash; in Italia 46.021.956 elettori e 29.413.657 votanti, all&rsquo;estero 4.743.980 e 1.250.481.</p>

<p>Quaranta persone su cento che hanno deciso che il proprio voto non serve. Non per pigrizia, dice Daniele: per rifiuto.</p>

<h2>Perch&eacute; stare da soli non basta</h2>

<p>Le associazioni ci sono. Sono decine, centinaia. Ognuna lavora su qualcosa: una proposta di legge, un referendum, un inceneritore, una scuola. E quasi nessuna ottiene un risultato.</p>

<p>La Costituzione dice quanto pesa una firma:</p>

<ul>
<li><strong>50.000 firme</strong> per una legge di iniziativa popolare &mdash; articolo 71</li>
<li><strong>500.000 firme</strong> per un referendum abrogativo &mdash; articolo 75</li>
</ul>

<p>Sono numeri che un gruppo isolato non raggiunge. Li raggiunge una rete che sa dove sono i suoi.</p>

<blockquote><p>&laquo;Noi siamo sparpagliati, e questo fa molto comodo a chi ci comanda. Non voglio dire <em>ci governa</em>, perch&eacute; sarebbe un complimento per certa gente.&raquo;</p></blockquote>

<h2>Cos&rsquo;&egrave; la Mappa</h2>

<p>Una carta d&rsquo;Italia su un sito, dove ciascuno mette il proprio nome &mdash; o anche solo la mail, o un nome di fantasia se non vuole dare i propri dati. Accanto, di cosa si occupa e dove sta.</p>

<p>Da l&igrave; in poi chiunque pu&ograve; cercare per tema o per competenza &mdash; legge elettorale, sanit&agrave;, disabilit&agrave;, ambiente, animali, lavoro, legale, medico-sanitaria, italiani all&rsquo;estero &mdash; e trovare chi si batte per la stessa cosa, vicino a casa.</p>

<blockquote><p>&laquo;Chiunque va a guardare la mappa pu&ograve; trovare tutte le persone, almeno le mail, delle persone che si sentono fuori sistema.&raquo;</p></blockquote>

<p>E il punto, per lui, non &egrave; il sito: &egrave; quello che succede dopo.</p>

<blockquote><p>&laquo;L&rsquo;energia che nasce da un contatto diretto, dal fatto di trovarsi.&raquo;</p></blockquote>

<h2>Cosa costa</h2>

<blockquote><p>&laquo;Questo piccolo passo dell&rsquo;iscrizione, che non comporta niente. Non comporta nessuna spesa. Un tempo minimo.&raquo;</p></blockquote>

<p>Tre cose e si &egrave; dentro: si apre la pagina della Mappa, si scrive dove si &egrave; e di cosa ci si occupa, e basta la mail. Non serve iscriversi a un partito, e non serve iscriversi a Partecipazione Attiva.</p>

<a class="pa-cta" href="mappa.html">Entra nella Mappa &rarr;</a>

<h2>E la prossima volta</h2>

<p>Questo video &egrave; il <em>perch&eacute;</em>. Il <em>cosa</em> arriva dopo: alla fine Daniele lo dice lui stesso.</p>

<blockquote><p>&laquo;La prossima volta magari possiamo andare a vedere un pochettino cosa consiste questa mappa, come si rappresenta, come si pu&ograve; usare.&raquo;</p></blockquote>

<h2>Il video</h2>

<div class="pa-fig">
<div class="pa-yt" id="ytmappa">
<button type="button" onclick="var d=document.getElementById('ytmappa');d.innerHTML='<iframe src=\'https://www.youtube-nocookie.com/embed/ld598nxZJVw?autoplay=1&amp;rel=0\' title=\'La Mappa: perch\u00e9 i cittadini attivi devono vedersi\' frameborder=\'0\' allow=\'accelerometer;autoplay;clipboard-write;encrypted-media;gyroscope;picture-in-picture\' allowfullscreen></iframe>';return false;" aria-label="Guarda il video: La Mappa, la rete dei cittadini attivi, con Daniele Tandura">
<img src="images/mappa-daniele-poster.jpg" alt="La Mappa &mdash; la rete dei cittadini attivi, con Daniele Tandura" width="1280" height="720" loading="lazy">
<span class="pa-yt-play" aria-hidden="true"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="12" fill="rgba(0,0,0,.55)"/><path d="M9.5 7.5v9l7-4.5z" fill="#fff"/></svg></span>
</button>
</div>
<figcaption>La Mappa &mdash; la rete dei cittadini attivi, con Daniele Tandura. Video integrale, 15 minuti e 27 secondi. Il filmato parte solo se lo apri tu.</figcaption>
<details class="pa-trascr">
  <summary>Trascrizione del video</summary>
  <div class="pa-trascr-testo">
    <p>Sono Daniele Tandura, faccio parte dell&rsquo;associazione partecipazione attiva. Il tema di questo breve video si chiama Mappa, questo è il titolo. Però voglio partire un po&rsquo; da lontano, diciamo non pensiamo alla mappa del tesoro, non tanto per cominciare perché se no il tesoro me ne sarei già cercato e magari anche me ne sarei appropriato se ce l&rsquo;avessi. Però parto da lontano in questo senso, parto dalla considerazione che siamo veramente tanti, noi che in questa politica, in questa partitocrazia, in questo sistema sociopolitico che parte dalle lobby, che parte da tutta questa manipolazione, che parte purtroppo dalla collaborazione che viene data dai nostri politici alle varie interessi di altri, non a quelli del cittadino. Diciamo che il minimo vero grande interesse può essere quello della sedia, cioè di</p>
    <p>trovare i modi per essere eletti, rieletti, riconfermati. Quindi siamo lontani dalla democrazia, siamo appunto casomai un&rsquo;oligarchia e questo è molto chiaro. È molto chiaro ed è anche dimostrato che moltissimi hanno questa convinzione, perché chi non va a votare non è una minoranza, non è una piccola minoranza, si tratta di oltre il 40% delle persone. Se uno non vota, cerca di dimostrare in questo modo che chiaramente in questo sistema non ci crede per nulla, anzi, cerca di portare la propria disapprovazione per tutto quello che sta succedendo, su come si muovono le cose in politica italiana. E stiamo in Italia, anche se fuori non è certo meglio, non ci sono segnali molto diversi. Comunque, in questa situazione, oltre il 40% poi dobbiamo considerare quelli che votano per</p>
    <p>la filosofia del male minore, cioè vanno a votare per disperazione perché dicono, vabbè, fra tutti se proprio devo ingoiare la pillola vediamo di prendere il meno male, il meno male, quindi anche lì ci sarà una certa percentuale non piccola di quelli che sanno, chiaramente, come anche capita a me, cioè che se non voti ci sono tutti quelli che ne hanno interesse che lo fanno, tutti quelli che sono lì a prendere appunto il bocconcino, grande o piccolo, la bricciola, la bricciola grossa dai vari politici che loro sostengono e quindi con il loro voto. Ecco che alcuni magari ingenuamente ci credono, può darsi, penso che sia una minoranza e quindi ecco la dimostrazione, dimostrazione che i fuori sistema di quelli che non si sentono in questo sistema</p>
    <p>sociopolitico rappresentati sono veramente tantissimi, più della metà degli italiani, direi, senza tante dubbio. Allora, cosa succede però? Che tutte queste persone non riescono a incidere sul sistema, anche se si associano in vari gruppi più o meno grossi, abbiamo visto che associazioni ce ne sono decine, centinaia, non so se sono migliaia, comunque sono tantissime, che si adoperano in vario modo per fare cose che sono, diciamo, a modifica dell&rsquo;attuale sistema. Può essere una cosa piccola, una cosa grossa, una cosa locale, una cosa nazionale, temi di vario genere, che possono sfociare una LIP che viene mandata al Ministero dall&rsquo;interno, o una richiesta di referendum, possono sfociare in iniziative locali per salvarsi magari da un ceneritore che non è neanche magari a norma, pericoloso o da qualsiasi altra malefatta</p>
    <p>dei nostri politicanti, ospedali fatti nei parchi cittadini come a Torino. Vabbè, se ci penso non mi fermo più, quindi mi fermo subito. Ecco, però le probabilità di riuscita purtroppo abbiamo visto che le cose che arrivano a ottenere, le sensazioni, i gruppi che arrivano ad ottenere un risultato tangibile sono abbastanza poche, sono casi abbastanza rari. Quindi qual è alla fine il messaggio? Il messaggio è che dobbiamo unirci. Il messaggio è sinergia, collaborazione, unione, non so come altro dire. Cioè noi siamo sparpagliati, questo fa molto comodo chiaramente a chi ci comanda, non voglio dire neanche ci governa perché sarebbe un aggettivo, sarebbe un termine troppo un complimento per certa gente. Quindi diciamo che purtroppo dobbiamo unirci, che l&rsquo;unione fa la forza e se ci fosse l&rsquo;unione dei</p>
    <p>risultati ci sarebbero. Allora, in parte questa cosa può essere fatta appunto con associazioni, ma perché parlo di mappa? Parlo di mappa perché con una visione di una carta d&rsquo;Italia, diciamo, una visione chiaramente fatta su digitale, quindi su un sito, dove ciascuno può mettere il proprio nome, o comunque anche solo la propria mail, usare un nome di fantasia, se non vuole mettere i propri dati anagrafici, e dire io appunto in questo modo sono interessato a dare un contributo con una piccola collaborazione, una collaborazione piccola o grande, una mezz&rsquo;ora o fare un volantino perché sono bravo con la grafica, o che so io. Ecco, in questo modo ci si potrebbe conoscere, ci si potrebbe conoscere soprattutto a livello territorio, noi con la mappa cosa facciamo? Sappiamo che</p>
    <p>chiunque va a guardare la mappa può trovare tutte le persone, almeno le mail, delle persone che si sentono appunto fuori sistema, che vorrebbero in qualche maniera cambiare questo stato di cose, ma non sono ancora riuscite a farlo. ecco che trovandosi in appunto in certi territori potendo trovarci, potenti trovarsi di persona, l&rsquo;energia che si crea e la possibilità di operare si moltiplica. Anche le cose fatte a video sono utili, le riunioni con Zoom o simili, sono utili per scambio di idee, anche per scambio di documenti sicuramente, ma la sinergia, la forza, l&rsquo;energia che nasce da un contatto diretto, dal fatto di trovarsi, di scambiare. Nessuno vieta poi di mantenere i propri rapporti, chiaramente ognuno ha le proprie tematiche in cui crede di più, ma poi potrà</p>
    <p>scambiare, potrà collaborare, magari fare un gazebo o fare un volantino o collaborare per andare per qualsiasi cosa, anche tecnica o legale, che ci si possa presentare, qualche dubbio. Ecco che in questo modo la forza aumenta, aumenta di molto, anche solo il fatto di conoscersi. Poi sicuramente se arriviamo ad avere un punto di riferimento che vale per tanti, non per solo un&rsquo;associazione, ma per tante associazioni, per tante gruppe, per tante persone, anche singole, che magari stanno facendo dei percorsi diversi, ecco che tutto questo, tutto questo sicuramente ci dà la possibilità di agire con forza, ci dà la possibilità di raggiungere quel minimo di massa critica. non è sicuramente diciamo, questo è un mezzo e poi bisogna che le persone chiaramente inizino a crederci e effettivamente facciano</p>
    <p>questo piccolo passo dell&rsquo;iscrizione che non comporta niente, non comporta nessuna spesa, un tempo minimo e solo un po&rsquo; una volontà che uno manifesta per dire provo a far qualcosa, non mi lamento solamente perché sappiamo che ci lamentiamo non una, ma forse tante volte durante il giorno, magari non lo diciamo, magari lo pensiamo, magari mandiamo solo un&rsquo;imprecazione, però ecco che a questo punto ci può essere secondo me la base per poter dire facciamo veramente un cambiamento, ecco, per arrivare a un cambiamento, poi sarà lento, sarà difficile, è una proposta, questa è una proposta, mi sembra un mezzo, chiaramente poi ognuno di voi ci penserà, mi sembra un mezzo semplice e un mezzo anche che possa essere convincente, poi appunto io ho passato nel movimento dove ci</p>
    <p>si trovava e siamo andati avanti tanto tempo a incontrarci eccetera eccetera, voi sapete il Movimento 5 Stelle come è andata, però possiamo invece di pensare un partito in questo caso pensiamo ad altri modi per carità non è che parliamo di di voler fare un partito ma parliamo di moltiplicare la forza di tutte le azioni possibili anche magari localizzate possiamo dire va bene c&rsquo;è un problema a Torino ci muoviamo anche da altre province andiamo andiamo andiamo a manforte in qualche momento se c&rsquo;è la chiamata diciamo se vogliamo fare una riunione dove dove dove c&rsquo;è bisogno però soprattutto localmente possiamo veramente fare tantissime cose importanti e questo per adesso mi fermo qui e prossima volta magari possiamo andare a vedere un pochettino cosa consiste questa mappa come</p>
    <p>si rappresenta come si può usare tutto appunto quello che uno può ottenere anche le associazioni anche le associazioni stesse potranno portare un loro messaggio che per i casi più importanti come per eventi per esempio organizzati possono arrivare non solo i loro soci ma anche ad altri quindi momenti particolari possono essere resi noti a tutti a tutti gli iscritti e avere l&rsquo;appoggio perché io sono convinto che molte ma molte iniziative possono avere il contributo di tutti perché chi cerca di cambiare questo sistema si focalizza o in una direzione o nell&rsquo;altra ma dentro di sé non vedo perché possa come dire non condividere azioni che vanno comunque con lo stesso obiettivo cioè quello di migliorare di portare di dare da poco o tanto una direzione un po&rsquo;</p>
    <p>più democratica più giusta a questo nostro sistema attuale grazie</p>
  </div>
</details>
</div>

<p><em>Il video dura 15 minuti e 27 secondi ed &egrave; integrale: nessun taglio. I sottotitoli sono la trascrizione di quello che dice, parola per parola.</em></p>

<p><em>I dati mostrati sullo schermo vengono dall&rsquo;archivio Eligendo del Ministero dell&rsquo;Interno e dal testo ufficiale della Costituzione pubblicato dalla Corte costituzionale.</em></p>
"""

BODY_ARTE_DEL_DONO = r"""<style>.pa-fig{margin:32px 0}.pa-yt{width:100%;max-width:760px;margin:0 auto}.pa-yt button{display:block;width:100%;padding:0;border:0;background:none;cursor:pointer;position:relative;line-height:0}.pa-yt img,.pa-yt iframe{width:100%;aspect-ratio:16/9;height:auto;display:block;border:0;border-radius:14px;box-shadow:0 6px 20px rgba(0,0,0,.12)}.pa-yt-play{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}.pa-yt-play svg{width:78px;height:78px}.pa-yt button:hover .pa-yt-play svg,.pa-yt button:focus .pa-yt-play svg{width:88px;height:88px}.pa-fig figcaption{font-family:montserrat,sans-serif;font-size:.85em;color:#9c5b00;margin-top:14px;text-align:center;font-weight:700;max-width:620px;margin-left:auto;margin-right:auto;line-height:1.5}.pa-trascr{margin:26px auto 0;max-width:760px;border:1px solid #f0e6d3;border-radius:12px;padding:12px 16px;background:#fffdf8}.pa-trascr summary{font-family:montserrat,sans-serif;font-weight:700;color:#8a4e00;cursor:pointer}.pa-trascr-testo{margin-top:12px;font-size:.95em;line-height:1.75}.pa-cta{display:block;max-width:420px;margin:30px auto;text-align:center;background:#e07b00;color:#fff;font-family:montserrat,sans-serif;font-weight:700;padding:16px 22px;border-radius:12px;text-decoration:none}.pa-cta:hover{background:#c26a00}</style>
<h2>Un&rsquo;economia che non parla di soldi</h2>

<p>C&rsquo;&egrave; una parola che, appena la si sente, fa venire voglia di cambiare canale: <em>economia</em>. Bollette, mutui, tasse, inflazione. E ce n&rsquo;&egrave; un&rsquo;altra che invece rimanda dritti al regalo di Natale: <em>dono</em>. Metterle insieme sembra una provocazione.</p>

<p><strong>Stefano Francesco Piva</strong>, membro del Direttivo di Partecipazione Attiva, parte proprio da l&igrave;, e mette in conto la reazione: &laquo;qualcuno penser&agrave;: ma questo &egrave; impazzito, ci vuole parlare di economia senza parlare di soldi&raquo;. &Egrave; il secondo dei sei appuntamenti di settembre sulla WebTV, dopo la Mappa di Daniele Tandura, e dura venticinque minuti.</p>

<div class="pa-fig">
<div class="pa-yt" id="ytdono">
<button type="button" onclick="var d=document.getElementById('ytdono');d.innerHTML='<iframe src=\'https://www.youtube-nocookie.com/embed/1o0GrBV_OZE?autoplay=1&amp;rel=0\' title=\'L’arte del dono, con Stefano Francesco Piva\' frameborder=\'0\' allow=\'accelerometer;autoplay;clipboard-write;encrypted-media;gyroscope;picture-in-picture\' allowfullscreen></iframe>';return false;" aria-label="Guarda il video: L&rsquo;arte del dono, con Stefano Francesco Piva">
<img src="images/dono-piva-poster.jpg" alt="L&rsquo;arte del dono &mdash; pi&ugrave; lo regali, pi&ugrave; aumenta, con Stefano Francesco Piva" width="1280" height="720" loading="lazy">
<span class="pa-yt-play" aria-hidden="true"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="12" fill="rgba(0,0,0,.55)"/><path d="M9.5 7.5v9l7-4.5z" fill="#fff"/></svg></span>
</button>
</div>
<figcaption>L&rsquo;arte del dono &mdash; pi&ugrave; lo regali, pi&ugrave; aumenta, con Stefano Francesco Piva. Video integrale, 25 minuti e 35 secondi. Il filmato parte solo se lo apri tu.</figcaption>
<details class="pa-trascr">
  <summary>Trascrizione del video</summary>
  <div class="pa-trascr-testo">
    <p>Oggi voglio parlarvi dell'economia del dono, ovvero come cambiare il mondo senza aspettare che lo facciano altri. Voglio farlo in modo semplice, talmente semplice che probabilmente qualcuno penserà, ma questo è impazzito, ci vuole parlare di economia senza parlare di soldi. Ebbene sì. Oggi parliamo di economia del dono e già qui abbiamo un problema, perché quando sentiamo la parola economia, normalmente pensiamo ai soldi, banche, bollette, mutui, tasse, stipendi, inflazione e via discorrendo, insomma tutto quello che ci fa venire voglia di spegnere la televisione. Quando invece sentiamo la parola dono, pensiamo al regalo di Natale, il problema è che il regalo di Natale spesso funziona così, ti ho fatto un regalo, grazie, quanto hai speso e abbiamo già distrutto il concetto di dono, perché? Perché il vero dono non dovrebbe essere, io ti do qualcosa e tu mi devi qualcosa. Quello non è un dono, quello è un investimento e infatti il commercialista del dono potrebbe dire, bene ho dato 50 euro, quando prevediamo il ritorno? In definitiva cos'è l'economia del dono? Partiamo dalla domanda più semplice, è un modo diverso di guardare alle relazioni tra le persone, l'economia tradizionale ci insegna soprattutto una cosa, io ti do qualcosa, se tu mi dai qualcosa in cambio, io lavoro, tu mi paghi, io compro, tu vendi, io ti faccio un servizio, tu mi dai del denaro e lo scambio. Ed è una cosa fondamentale, il problema nasce quando pensiamo che tutto debba funzionare attraverso lo scambio.</p>
    <p>Perché nella vita reale non funziona così? Pensiamo alla famiglia. Una mamma prepara la cena. Quanto deve ricevere? Un bonifico? Un buono pasto? La tredicesima? E quando un padre accompagna il figlio a scuola? Fattura elettronica? E quando un amico ti aiuta a traslocare?</p>
    <p>Ti mando regolare ricevuta? No! Esistono tantissime cose che facciamo semplicemente perché riconosciamo un bisogno e decidiamo di contribuire. Questa è una delle basi dell'economia del dono. Donare non significa essere fessi. E qui arriva una precisazione importante. Perché qualcuno potrebbe pensare Ah, quindi l'economia del dono significa dare tutto a tutti. No, assolutamente no. Perché il dono non significa essere ingenuo. Non significa venite tutti.</p>
    <p>Prendetevi casa, macchina, pensione e anche frigorifero. Quello non è un dono. Quello è diventare un bancomat dell'umanità. Il dono significa mettere a disposizione qualcosa che possiedo. Tempo, conoscenza, esperienza, attenzione, capacità, oggetti, risorse, relazioni. E soprattutto significa farlo senza pretendere automaticamente un ritorno equivalente. Il dono è già intorno a noi. La cosa interessante è che l'economia del dono non dobbiamo inventarla. Esiste già. Pensate al volontariato.</p>
    <p>Una persona dedica due ore del proprio tempo a qualcun altro. Non riceve uno stipendio. ma riceve qualcosa di diverso, relazione, riconoscimento, soddisfazione, senso di utilità. Pensiamo alle associazioni, pensiamo alle persone che insegnano gratuitamente qualcosa. Pensiamo al vicino che si presta un attrezzo ad ipotesi. Pensiamo a quello che ci aiuta con il computer e soprattutto pensiamo a una cosa che oggi sembra quasi rivoluzionaria. Condividere una conoscenza senza chiedere soldi, perché abbiamo sviluppato una strana mentalità e se so qualcosa che tu non sai, posso vendertela. L'economia del dono dice, se so qualcosa che può aiutarti, posso anche insegnartela. E attenzione, non significa che tutto debba essere gratuito. Significa che non tutto deve essere necessariamente avere un prezzo.</p>
    <p>Il prezzo non misura il valore. Questo è un punto fondamentale. Abbiamo confuso due parole. Prezzo e valore. Il prezzo è quanto paghi. Il valore è quanto quella cosa significa per te. Una telefonata fatta da una persona sola può costare zero euro, ma per quella persona può valere tantissimo. Un consiglio dato al momento giusto può non avere prezzo. Una parola di incoraggiamento può cambiare una giornata. Un'ora passata ad ascoltare qualcuno può valere più di un regalo.</p>
    <p>Quindi dobbiamo ricordarci, non tutto ciò che ha valore ha necessariamente un prezzo e forse non tutto ciò che ha un prezzo ha necessariamente valore. Questa è una cosa che dovremmo scrivere sul frigorifero, possibilmente accanto alla lista della spesa. Il dono crea relazioni. C'è poi un altro aspetto molto importante. Lo scambio economico normalmente chiude una relazione. Io ti vendo qualcosa, tu mi paghi. Fine. Nel dono succede qualcosa di diverso. Il dono può creare una relazione. Io faccio qualcosa per te, domani magari tu farai qualcosa per qualcun altro, non necessariamente per me.</p>
    <p>Ed ecco la differenza. No, no, io do a te, tu dai a me. Ma io do a te un giorno, tu potrai dare a qualcun altro. È una specie di catena, ma una catena particolare. Non serve a tenere prigioniero qualcuno. Serve a collegare le persone. Il paradosso del dono. Ed eccoci al paradosso. Se io dono qualcosa senza pretendere nulla, come faccio a non essere sfruttato? La risposta è il dono ha bisogno di reciprocità, ma non necessariamente di restituzione.</p>
    <p>Sono due cose completamente diverse. La restituzione dice tu dai, hai dato 10, quindi io voglio indietro 20. Tu hai dato 30, io non voglio. niente indietro perché tu hai solo l'obbligo di aiutare qualcun altro questo crea fiducia. La fiducia, signori, oggi è una delle risorse economiche più importanti il tempo è una moneta prova a fare un esperimento immaginiamo che domani venga una nuova moneta non si chiama euro si chiama ora una ora vale una ora tutti ne riceviamo 24 al giorno ricchi e poveri presidente e pensionato manager e studente nessuno può comprarne 48 nessuno può accumularne 500 e soprattutto quello che non usiamo oggi domani non ce la restituisce nessuno quindi il tempo è probabilmente la nostra risorsa più democratica eppure spesso lo trattiamo come se non valesse nulla ti aiuto 5 minuti non importa ti spiego una cosa non importa ti ascolto non importa invece importa perché stiamo regalando una parte della nostra vita e forse il dono più grande che possiamo fare non è il denaro è proprio il nostro tempo l'economia del dono non è contro il denaro qui voglio essere molto chiaro l'economia del dono non significa che il denaro è cattivo no assolutamente il denaro è uno strumento come un martello con un martello puoi costruire una casa oppure puoi rompere una finestra dipende da come lo usi il problema non è il denaro il problema è quando il denaro diventa l'unico criterio con cui misuriamo tutto quanto vale una persona quanto guadagna quanto produce quanto possiede quanti follower E magari ci dimentichiamo di chiederci quanto bene produce, quante persone ha aiutato, quante relazioni ha costruito, quanto ha contribuito alla comunità. La società del mio. Viviamo in una società che ci ha insegnato molto bene una parola. Mio. La mia casa, la mia macchina, il mio lavoro, il mio telefono, il mio successo, il mio gruppo, la mia idea, il mio partito e perfino, questo l'ho detto prima io, Siamo diventati proprietari persino delle idee. L'economia del dono propone una parola diversa.</p>
    <p>Nostro. Non significa eliminare il mio. Significa ricordarsi che viviamo dentro qualcosa di più grande, una comunità, un territorio, una società, un ambiente, una rete di persone e che moltissime cose che abbiamo non le abbiamo costruite da soli. Nessuno si è fatto da solo. Questa frase, secondo me, merita attenzione. Nessuno si è fatto da solo. Anche chi ha raggiunto grandi risultati ha ricevuto qualcosa dagli altri. Qualcuno gli ha insegnato. Qualcuno gli ha dato fiducia. Qualcuno gli ha dato una opportunità.</p>
    <p>Qualcuno lo ha aiutato quando era in difficoltà. Qualcuno gli ha trasmesso conoscenze. Quindi quando diciamo ho fatto tutto da solo, forse da meno con un piccolo aiuto da parte dell'umanità, per esempio, Perché siamo tutti debitori di qualcuno. La differenza è che alcuni lo riconoscono, altri no. Adesso analizziamo un altro discorso, cioè dal consumatore al contributore. E qui arriviamo a un cambiamento interessante. Siamo stati educati a essere soprattutto consumatori. Compro, utilizzo, consumo, butto, ricompro e ricominciamo. L'economia del dono ci propone di diventare anche contributori. Non solo.</p>
    <p>Che cosa posso ottenere? Ma che cosa posso mettere a disposizione? Questa è una domanda rivoluzionaria. Perché cambia completamente il nostro ruolo. Da consumatore a partecipante, da spettatore a protagonista, da cliente a cittadino. Il dono delle competenze. Ognuno di noi possiede qualcosa che qualcun altro non possiede. C'è chi sa cucinare, chi sa aggiustare una bicicletta, chi sa usare il computer, chi sa ascoltare, chi sa organizzare, chi sa parlare, chi sa insegnare. Chi sa fare ridere. E anche quest'ultima competenza è importante.</p>
    <p>Perché in una società che produce ansia, una persona è capace di far ridere gli altri. È quasi un servizio pubblico. Il problema è che spesso pensiamo, ma io non ho niente da dare. Non è vero. Abbiamo tutti qualcosa. Bisogna solo smettere di pensare che per essere utili devi essere un esperto mondiale, olimpionico. A volte basta sapere una cosa in più della persona che hai davanti. L'economia del dono è la comunità. Immaginiamo un quartiere, c'è una persona anziana che vive da sola, c'è un ragazzo che cerca lavoro, c'è una signora che sa cucinare, c'è un pensionato che sa riparare elettrodomestici, c'è un giovane che sa usare internet, c'è una persona che ha un orto, c'è qualcuno che ha tempo. Se tutte queste persone si mettono in relazione abbiamo creato una piccola economia, non necessariamente fatta di denaro, fatta di scambio, di capacità, di tempo e fiducia.</p>
    <p>Ed ecco che la comunità diventa una specie di grande famiglia, non una famiglia perfetta, perché nelle famiglie come sappiamo ogni tanto volano anche piatti, ma una comunità nella quale le persone non sono soltanto utenti, sono risorse reciproche. Il dono non è solo dare. Attenzione però, c'è un altro errore, pensare che donare significhi sempre dare. Non è così. A volte il dono più grande è ricevere. Sì, perché alcune persone non riescono a chiedere aiuto, pensano, devo farsela da solo e quindi rifiutano il dono. Ma quando permettiamo a qualcuno di aiutarsi, gli stiamo dando una possibilità, gli permettiamo di sentirsi utili. Quindi anche dire, ho bisogno di te, può essere un dono. E questa è una delle cose più difficili da imparare. L'economia del dono comincia da noi.</p>
    <p>A questo punto qualcuno mi potrebbe dire, bellissimo tutto questo, ma come facciamo concretamente? Sì. La risposta per me è semplice. Cominciamo da noi. Non aspettiamo il governo, il comune, l'Europa, la banca, il vicino, il partito, il sindacato, oppure l'associazione, il gruppo WhatsApp. Perché abbiamo già abbastanza gruppi WhatsApp che aspettano che qualcuno faccia qualcosa. Il cambiamento comincia quando una persona decide, io oggi posso fare qualcosa. Faccio un esempio, cinque piccoli doni. Vi propongo cinque cose molto semplici. Primo, donate tempo.</p>
    <p>Un'ora alla settimana a qualcuno, a una persona, a un'associazione, a un progetto, non importa. Un'ora. Secondo, donate conoscenza. Sapete fare qualcosa? Non tenete tutto dentro, la testa, come se fosse un conto corrente svizzero. Terzo, donate ascolto. Ogni tanto, spegnete il telefono. Guardate una persona negli occhi e ascoltatela. Sembra facile. È diventata un'arte.</p>
    <p>Quarto, non donate opportunità. Conoscete qualcuno che cerca lavoro? Qualcuno che ha una competenza? Qualcuno che ha bisogno di essere presentato? Fate una telefonata. A volte, una telefonata vale più di cento curriculum. Quinto, donate fiducia. È forse il dono più difficile. Dire a qualcuno, credo che tu possa farcela. può cambiare la vita di una persona e adesso arriva la parte ironica perché a me piace perché qualcuno potrebbe dire va bene Stefano bellissimo ma io ho già i miei problemi devo pagare le bollette devo fare la spesa o il mutuo o il dentista o il meccanico e tu mi vieni a parlare del dono e io rispondo proprio per questo perché l'economia del dono non nasce quando abbiamo tutto nasce quando capiamo che possiamo contribuire anche con poco non serve essere non se avere un conto corrente enorme non serve avere tre case a volte basta avere un'ora un'idea una competenza un sorriso una telefonata questa è la vera ricchezza forse dobbiamo quindi cambiare anche il concetto di ricchezza essere ricchi non significa soltanto avere molto può significare avere qualcuno da chiamare avere qualcuno che ti chiama avere una competenza da condividere avere tempo per qualcuno avere una comunità alla quale appartenere perché possiamo avere un conto corrente pieno e un'erbucca telefonica vuoto e quella si che è povertà l'economia del dono per me è il futuro e allora arriviamo alla domanda finale perché oggi dobbiamo parlare di economia del dono perché viviamo in una società sempre più tecnologica l'intelligenza artificiale cresce i robot lavorano le macchine fanno sempre più cose la produttività aumenta ma c'è una cosa che nessuna macchina può sostituire completamente.</p>
    <p>La relazione umana. Un algoritmo mi può suggerire una canzone, ma non può sapere davvero perché quella canzone ti ricorda tuo padre. Un'intelligenza artificiale può scrivere una frase, ma una persona può guardarti negli occhi mentre ti dice non sei solo ed è tutta un'altra cosa dall'io al noi. Per me quindi l'economia del dono è soprattutto un passaggio dal io cosa ci guadagno al cosa possiamo costruire insieme, dal è un problema tuo, al vediamo se possiamo lavorare insieme. Quanto vale? Quanto può essere utile? Questa è la mia risposta. Dal cosa mi dai? Al cosa posso dare? E attenzione!</p>
    <p>Non dobbiamo diventare santi. Non dobbiamo trasformarci tutti in madre Teresa di Calcutta. Possiamo continuare a lamentarci. È un diritto costituzionale e non scritto dell'italiano. Non possiamo continuare. Possiamo continuare ad arrabbiarsi. Possiamo continuare a discutere. Possiamo anche essere egoisti qualche volta. L'importante è non trasformare l'egoismo nell'unica regola della nostra vita. Il dono come scelta personale.</p>
    <p>E arriviamo a questo punto centrale per me. L'economia del dono non è soltanto un modello economico. È, prima di tutto, una scelta personale. Non posso obbligare qualcuno a donare, perché se lo obbligo non è più un dono. Posso però decidere io, posso cominciare io, posso dare il buon esempio e magari qualcun altro vedendomi farà lo stesso e qualcun altro ancora e piano piano si crea una rete, non perché qualcuno l'ha ordinato, ma perché qualcuno ha cominciato la domanda che dobbiamo farci, io per primo. Allora vi propongo una piccola sfida. Questa sera invece di chiedervi che cosa mi manca, provate a chiedervi che cosa ho che posso donare. Non necessariamente soldi, magari avete tempo, avete esperienza, avete una stanza che non usate, magari avete un libro, magari avete una competenza, magari avete una rete di contatti, magari avete semplicemente la capacità di ascoltare e se non avete niente, avete sicuramente una cosa, la possibilità di iniziare. Vorrei concludere con un'immagine. Immaginate una società nella quale una persona, almeno una volta, faccia qualcosa per qualcun altro, senza chiedere. Io cosa ci guadagno? Immaginate migliaia di persone che mettono a disposizione un'ora, un'idea, una competenza, una relazione, un aiuto, un sorriso. Non risolveremo tutti i problemi del mondo, però probabilmente avremo un mondo un po' meno freddo e forse è proprio questo il punto. L'economia del dono non vuole eliminare il mercato, non vuole eliminare il denaro, non vuole eliminare il profitto, vuole ricordarsi che la società è qualcosa di più grande del mercato, che una persona vale più del suo conto corrente. che una relazione vale più di una transazione che una comunità vale più della somma dei suoi singoli interessi e soprattutto che nessuno di noi vive veramente da solo perché alla fine tutti riceviamo qualcosa e tutti abbiamo qualcosa da dare quindi forse la domanda non è quanto posso guadagnare la domanda potrebbe essere quanto posso contribuire e magari il proprio momento lo facciamo scopriamo una cosa curiosa che donare non ci rende più poveri spesso ci rende più ricchi di relazioni di fiducia di senso e di umanità e allora possiamo chiudere con una frase molto semplice. Non dobbiamo aspettare che cambi il mondo: possiamo cominciare cambiando il modo in cui noi ci comportiamo una persona alla volta un gesto alla volta un dono alla volta perché il dono alla fine non è quello che esce dalle nostre mani e quello che rimane tra le persone grazie a te che mi hai ascoltato e spero di averti dato qualcosa di importante</p>
  </div>
</details>
</div>

<h2>Il dono non &egrave; un investimento</h2>

<p>Il primo equivoco, dice Piva, sta nel regalo che si fa aspettandosi qualcosa in cambio.</p>

<blockquote><p>&laquo;Il vero dono non dovrebbe essere: io ti do qualcosa e tu mi devi qualcosa. Quello non &egrave; un dono, quello &egrave; un investimento.&raquo;</p></blockquote>

<p>Per far vedere dove porta l&rsquo;equivoco inventa una figura: il <em>commercialista del dono</em>, quello che tiene i conti e a un certo punto chiede &laquo;bene, ho dato 50 euro: quando prevediamo il ritorno?&raquo;.</p>

<p>La prova che il conto non torna, per&ograve;, ce l&rsquo;abbiamo tutti in casa. Una mamma prepara la cena: quanto deve ricevere? Un bonifico, un buono pasto, la tredicesima? Un padre accompagna il figlio a scuola: fattura elettronica? Un amico ti aiuta a traslocare: regolare ricevuta?</p>

<h2>Donare non significa essere fessi</h2>

<p>Qui arriva la precisazione che tiene in piedi il resto, e Piva la mette per primo, prima che la faccia qualcun altro.</p>

<blockquote><p>&laquo;Non significa: venite tutti, prendetevi casa, macchina, pensione e anche frigorifero. Quello non &egrave; un dono, quello &egrave; diventare un bancomat dell&rsquo;umanit&agrave;.&raquo;</p></blockquote>

<p>La distinzione che regge tutto sta in due parole che sembrano sinonimi e non lo sono: <strong>reciprocit&agrave;</strong> e <strong>restituzione</strong>. La restituzione tiene il conto &mdash; hai dato dieci, rivoglio venti. La reciprocit&agrave; no: chi riceve non deve niente a chi ha dato, ha solo l&rsquo;obbligo di aiutare qualcun altro. Non &egrave; una catena che tiene prigionieri: &egrave; una catena che collega.</p>

<h2>Il prezzo non misura il valore</h2>

<p>Il passaggio centrale sono due parole che abbiamo confuso.</p>

<blockquote><p>&laquo;Il prezzo &egrave; quanto paghi. Il valore &egrave; quanto quella cosa significa per te.&raquo;</p></blockquote>

<p>Una telefonata a una persona sola pu&ograve; costare zero euro e valere tantissimo. Un consiglio dato al momento giusto pu&ograve; non avere prezzo. Da cui la frase che, dice lui, andrebbe scritta sul frigorifero accanto alla lista della spesa: <strong>non tutto ci&ograve; che ha valore ha necessariamente un prezzo, e forse non tutto ci&ograve; che ha un prezzo ha necessariamente valore</strong>.</p>

<h2>Una moneta che non si chiama euro</h2>

<p>C&rsquo;&egrave; un esperimento, nel video, che vale da solo il quarto d&rsquo;ora. Immaginate che domani arrivi una moneta nuova. Non si chiama euro: si chiama <em>ora</em>. Un&rsquo;ora vale un&rsquo;ora. Ne riceviamo ventiquattro al giorno tutti quanti: ricchi e poveri, presidente e pensionato, manager e studente.</p>

<blockquote><p>&laquo;Nessuno pu&ograve; comprarne 48. Nessuno pu&ograve; accumularne 500. E quello che non usiamo oggi, domani non ce lo restituisce nessuno.&raquo;</p></blockquote>

<p>&Egrave; la nostra risorsa pi&ugrave; democratica, dice, e la trattiamo come se non valesse nulla: <em>ti aiuto cinque minuti, non importa</em>. Invece importa, perch&eacute; quello che stiamo regalando &egrave; un pezzo della nostra vita.</p>

<h2>E il denaro?</h2>

<p>Su questo Piva &egrave; netto: l&rsquo;economia del dono non &egrave; contro il denaro. Il denaro &egrave; uno strumento, come un martello &mdash; con un martello puoi costruire una casa o rompere una finestra. Il problema comincia quando diventa <strong>l&rsquo;unico criterio con cui misuriamo tutto</strong>: quanto guadagna, quanto produce, quanto possiede, quanti follower. E ci dimentichiamo di chiedere quante persone ha aiutato, quante relazioni ha costruito.</p>

<h2>Cinque cose da donare</h2>

<p>La parte pratica sta in cinque proposte, tutte alla portata di chiunque:</p>

<ul>
<li><strong>tempo</strong> &mdash; un&rsquo;ora alla settimana, a una persona, a un&rsquo;associazione, a un progetto</li>
<li><strong>conoscenza</strong> &mdash; se sapete fare qualcosa, insegnatela, invece di tenerla dentro come un conto corrente svizzero</li>
<li><strong>ascolto</strong> &mdash; spegnere il telefono e guardare una persona negli occhi: sembra facile, &egrave; diventata un&rsquo;arte</li>
<li><strong>opportunit&agrave;</strong> &mdash; una telefonata per chi cerca lavoro vale a volte pi&ugrave; di cento curriculum</li>
<li><strong>fiducia</strong> &mdash; dire a qualcuno &laquo;credo che tu possa farcela&raquo; pu&ograve; cambiargli la vita</li>
</ul>

<h2>Perch&eacute; proprio adesso</h2>

<p>La domanda finale &egrave; perch&eacute; parlarne oggi, mentre l&rsquo;intelligenza artificiale cresce, i robot lavorano e la produttivit&agrave; aumenta.</p>

<blockquote><p>&laquo;C&rsquo;&egrave; una cosa che nessuna macchina pu&ograve; sostituire: la relazione umana. Un algoritmo mi pu&ograve; suggerire una canzone, ma non pu&ograve; sapere davvero perch&eacute; quella canzone ti ricorda tuo padre.&raquo;</p></blockquote>

<p>E la povert&agrave; che gli sta pi&ugrave; a cuore non si misura in euro: <strong>si pu&ograve; avere un conto corrente pieno e una rubrica telefonica vuota</strong>.</p>

<p>Non &egrave; un programma politico e non pretende di esserlo. &Egrave; una scelta personale, e Piva lo dice apertamente: nessuno pu&ograve; essere obbligato a donare, perch&eacute; un dono obbligato non &egrave; pi&ugrave; un dono. Si pu&ograve; solo cominciare, e vedere se qualcun altro fa lo stesso.</p>

<blockquote><p>&laquo;Il dono, alla fine, non &egrave; quello che esce dalle nostre mani: &egrave; quello che rimane tra le persone.&raquo;</p></blockquote>

<p><em>Il video dura 25 minuti e 35 secondi ed &egrave; integrale: nessun taglio. I sottotitoli sono la trascrizione di quello che dice, parola per parola.</em></p>

<p><em>Le considerazioni riportate in questa pagina sono di Stefano Francesco Piva, membro del Direttivo. Partecipazione Attiva le pubblica come contributo al dibattito, non come documento di posizione del movimento.</em></p>
"""


BODY_REFERENDUM_EDUCAZIONE_AFFETTIVA = '''
<article class="article-wrap">

<div class="box-info">
<strong>&#x1F4CC; Di chi &egrave; questo referendum, e perch&eacute; sta sul nostro sito</strong>
Il referendum <strong style="display:inline">non &egrave; di Partecipazione Attiva</strong>. Lo promuove il <strong style="display:inline">Comitato &laquo;S&igrave; Educazione Affettiva nelle scuole&raquo;</strong>, e l&rsquo;iniziativa &egrave; stata annunciata nella <strong style="display:inline">Gazzetta Ufficiale n.&nbsp;174 del 29 luglio 2026</strong>. La raccolta delle firme &egrave; aperta dal <strong style="display:inline">6 agosto 2026</strong>. <strong style="display:inline">Il nostro ruolo &egrave; diffonderlo e invitare a firmare</strong>: n&eacute; il movimento n&eacute; alcun suo dirigente ne sono promotori, e le posizioni del comitato restano quelle di chi le ha scritte.
</div>

<p style="text-align:center;margin:26px 0">
<a href="https://firmereferendum.giustizia.it/referendum/open/dettaglio-open/7500000" target="_blank" rel="noopener noreferrer" style="display:inline-block;background:#8a4e00;color:#fff;font-family:montserrat,sans-serif;font-weight:700;text-decoration:none;padding:16px 26px;border-radius:12px;font-size:1.05em">&#x270D;&#xFE0F; Firma sulla piattaforma del Ministero della Giustizia &rarr;</a>
</p>

<h2>Che cos&rsquo;&egrave; la legge che si vuole cancellare</h2>

<p>Si chiama <strong style="display:inline">legge 9 giugno 2026, n.&nbsp;104</strong>, &laquo;Disposizioni in materia di consenso informato in ambito scolastico&raquo;. &Egrave; stata pubblicata nella Gazzetta Ufficiale n.&nbsp;142 del 22 giugno 2026 ed &egrave; <strong style="display:inline">in vigore dal 7 luglio 2026</strong>. Nel dibattito pubblico viene spesso chiamata &laquo;legge Valditara&raquo;, dal nome del ministro dell&rsquo;Istruzione e del merito.</p>

<p>Questo &egrave; ci&ograve; che prevede, punto per punto:</p>

<ul>
<li><strong style="display:inline">Scuola dell&rsquo;infanzia e scuola primaria:</strong> sono escluse <em>in ogni caso</em> le attivit&agrave; che trattano temi attinenti alla sessualit&agrave;.</li>
<li><strong style="display:inline">Scuole secondarie:</strong> per le attivit&agrave; che toccano affettivit&agrave; e sessualit&agrave; la scuola deve raccogliere il <strong style="display:inline">consenso scritto</strong> delle famiglie, o dello studente se maggiorenne.</li>
<li><strong style="display:inline">Preavviso di almeno 7 giorni</strong>, con l&rsquo;indicazione di finalit&agrave;, obiettivi, argomenti e modalit&agrave; di svolgimento.</li>
<li>I genitori possono <strong style="display:inline">visionare in anticipo i materiali didattici</strong>.</li>
<li>Chi non aderisce ha diritto ad <strong style="display:inline">attivit&agrave; formative alternative</strong>.</li>
<li>Gli <strong style="display:inline">esperti esterni</strong> entrano in classe solo con delibera del collegio dei docenti e approvazione del consiglio d&rsquo;istituto.</li>
</ul>

<h2>Che cosa chiede il referendum</h2>

<p>Il quesito chiede l&rsquo;<strong style="display:inline">abrogazione totale</strong> della legge: non la modifica di un articolo, ma la cancellazione dell&rsquo;intero testo. I promotori sostengono che il meccanismo del consenso preventivo, sommato al divieto assoluto nelle scuole per i pi&ugrave; piccoli, renda di fatto impraticabile l&rsquo;educazione affettiva, e chiedono che siano <strong style="display:inline">i singoli istituti</strong> a programmare queste attivit&agrave;.</p>

<div class="box-info">
<strong>&#x2696;&#xFE0F; Una cosa da sapere prima di firmare</strong>
Poich&eacute; il quesito &egrave; abrogativo e riguarda <strong style="display:inline">l&rsquo;intera legge</strong>, verrebbero meno anche le parti che qualcuno considera un guadagno: la trasparenza obbligatoria dei contenuti, il diritto dei genitori di vedere i materiali in anticipo e le attivit&agrave; alternative garantite a chi non partecipa. Chi firma chiede che quella materia torni a essere regolata come prima della legge 104. &Egrave; giusto saperlo, e ognuno decide di conseguenza.
</div>

<h2>Come si firma</h2>

<p>La raccolta &egrave; <strong style="display:inline">soltanto online</strong>: non ci sono banchetti n&eacute; moduli di carta. Si firma sulla piattaforma pubblica del Ministero della Giustizia, entrando con <strong style="display:inline">SPID, CIE (la carta d&rsquo;identit&agrave; elettronica) o CNS</strong>. Serve un&rsquo;identit&agrave; digitale funzionante e bastano pochi minuti; la firma vale solo per chi &egrave; iscritto nelle liste elettorali.</p>

<p>Un consiglio pratico: se apri il collegamento dentro Facebook, Instagram o WhatsApp l&rsquo;accesso con SPID pu&ograve; non funzionare. Conviene <strong style="display:inline">aprire il link nel browser del telefono</strong> (Safari o Chrome), oppure da computer.</p>

<h2>A che punto siamo</h2>

<p>Per arrivare al voto servono <strong style="display:inline">500.000 firme</strong>, e la raccolta si chiude <strong style="display:inline">a fine settembre 2026</strong>. All&rsquo;inizio di settembre il comitato promotore dichiarava di aver superato le 400.000 sottoscrizioni, e nei giorni successivi la corsa &egrave; proseguita: mancherebbe ormai poco.</p>

<p><strong style="display:inline">Il numero esatto, aggiornato al momento in cui leggi, sta sulla pagina ufficiale</strong> — quella dove si firma. Non lo riportiamo qui perch&eacute; cambia di ora in ora, e un numero vecchio su una pagina come questa non aiuta nessuno.</p>

<p>Se decidi di firmare, conviene farlo <strong style="display:inline">adesso</strong>: quando la raccolta si chiude, si chiude.</p>

<p style="text-align:center;margin:26px 0">
<a href="https://firmereferendum.giustizia.it/referendum/open/dettaglio-open/7500000" target="_blank" rel="noopener noreferrer" style="display:inline-block;background:#8a4e00;color:#fff;font-family:montserrat,sans-serif;font-weight:700;text-decoration:none;padding:16px 26px;border-radius:12px;font-size:1.05em">&#x270D;&#xFE0F; Vai alla pagina ufficiale per firmare &rarr;</a>
</p>

<p style="font-size:.92em;color:#555">Fonti: Gazzetta Ufficiale n.&nbsp;142 del 22 giugno 2026 (testo della legge) e n.&nbsp;174 del 29 luglio 2026 (annuncio dell&rsquo;iniziativa referendaria); piattaforma <em>firmereferendum.giustizia.it</em> del Ministero della Giustizia; sito del Comitato promotore &laquo;S&igrave; Educazione Affettiva nelle scuole&raquo;.</p>

</article>
'''

BODY_VOTO_LIBEGUALE = '''
<article class="article-wrap">

<div class="box-info">
<strong>&#x1F4CC; Di chi sono queste leggi, e perch&eacute; stanno sul nostro sito</strong>
Le tre proposte <strong style="display:inline">non sono di Partecipazione Attiva</strong>: le promuove l&rsquo;<strong style="display:inline">Associazione per la Rappresentanza &laquo;Voto LibEguale&raquo;</strong> (votolibeguale.it), che le ha depositate come leggi di iniziativa popolare sulla piattaforma del Ministero della Giustizia; la raccolta firme online &egrave; aperta dal <strong style="display:inline">15 novembre 2025</strong>. Il legame fra i due movimenti per&ograve; &egrave; stretto: <strong style="display:inline">Stefano Francesco Piva</strong>, membro del Direttivo di Partecipazione Attiva, &egrave; uno dei <strong style="display:inline">sei soci fondatori</strong> di Voto LibEguale ed &egrave; stato eletto <strong style="display:inline">vicepresidente</strong> dell&rsquo;associazione; il portavoce <strong style="display:inline">Luigi Spanu</strong> ha moderato un loro incontro pubblico nel dicembre 2025. <strong style="display:inline">In entrambe le occasioni si sono presentati come membri di Partecipazione Attiva</strong>, non a titolo privato: il movimento conosce e sostiene il loro impegno in Voto LibEguale, ed &egrave; anche per questo che sosteniamo le tre leggi che l&rsquo;associazione promuove.
</div>

<img loading=lazy src="images/voto-libeguale-cover.webp" alt="Una mano segna la preferenza su una scheda elettorale rosa per la Camera dei Deputati" width="1400" height="787" style="width:100%;height:auto;border-radius:14px;margin:8px 0 28px">

<h2>Di cosa si tratta</h2>

<p>Sono <strong style="display:inline">tre distinte leggi di iniziativa popolare</strong> per modificare la legge elettorale di Camera e Senato (il Rosatellum). Ciascuna chiede <strong style="display:inline">50.000 firme</strong> per essere depositata in Parlamento, e si firma online sulla piattaforma <em>firmereferendum.giustizia.it</em> con SPID, CIE o CNS.</p>

<h3>1. Voto di preferenza, primarie e meno firme per le liste</h3>
<p>Chiede di reintrodurre la <strong style="display:inline">preferenza per i candidati</strong> nei listini plurinominali (fino a due nomi, di genere diverso), di ridurre da 1.500-2.000 a <strong style="display:inline">250-500</strong> le firme necessarie per presentare una lista alle elezioni politiche, di abolire l&rsquo;esenzione da questo obbligo per i partiti gi&agrave; in Parlamento, e di richiedere <strong style="display:inline">primarie</strong> per selezionare i candidati come condizione per accedere ai fondi del due per mille.</p>
<p style="text-align:center;margin:20px 0"><a href="https://firmereferendum.giustizia.it/referendum/open/dettaglio-open/5200003" target="_blank" rel="noopener noreferrer" style="display:inline-block;background:#8a4e00;color:#fff;font-family:montserrat,sans-serif;font-weight:700;text-decoration:none;padding:14px 24px;border-radius:12px;font-size:1em">&#x270D;&#xFE0F; Firma questa proposta &rarr;</a></p>

<h3>2. Abolizione delle pluricandidature e delle soglie di sbarramento</h3>
<p>Chiede che <strong style="display:inline">ogni candidato si presenti in un solo collegio</strong>, uninominale o plurinominale (oggi un candidato pu&ograve; presentarsi in fino a 5 collegi plurinominali pi&ugrave; uno uninominale), e l&rsquo;<strong style="display:inline">abolizione delle soglie di sbarramento</strong> (oggi 3% per le liste singole, 10% per le coalizioni).</p>
<p style="text-align:center;margin:20px 0"><a href="https://firmereferendum.giustizia.it/referendum/open/dettaglio-open/5200001" target="_blank" rel="noopener noreferrer" style="display:inline-block;background:#8a4e00;color:#fff;font-family:montserrat,sans-serif;font-weight:700;text-decoration:none;padding:14px 24px;border-radius:12px;font-size:1em">&#x270D;&#xFE0F; Firma questa proposta &rarr;</a></p>

<h3>3. Abrogazione del voto congiunto obbligatorio</h3>
<p>Oggi il voto dato al candidato uninominale vale automaticamente anche per la lista collegata, e viceversa. La proposta chiede di <strong style="display:inline">separare i due voti</strong> (voto disgiunto), abolendo anche il meccanismo per cui il voto al solo candidato uninominale viene ripartito tra le liste della coalizione.</p>
<p style="text-align:center;margin:20px 0"><a href="https://firmereferendum.giustizia.it/referendum/open/dettaglio-open/5200000" target="_blank" rel="noopener noreferrer" style="display:inline-block;background:#8a4e00;color:#fff;font-family:montserrat,sans-serif;font-weight:700;text-decoration:none;padding:14px 24px;border-radius:12px;font-size:1em">&#x270D;&#xFE0F; Firma questa proposta &rarr;</a></p>

<div class="box-info">
<strong>&#x1F4CA; I numeri al 10 settembre 2026</strong>
<p style="margin:14px 0 4px;font-weight:700;font-family:montserrat,sans-serif;font-size:.92em">Voto di preferenza e primarie &mdash; <span data-pa-cont="vle-num-preferenza">2.873 / 50.000 (5.7%)</span></p><span style="display:block;height:10px;border-radius:5px;background:#f0e6d3;overflow:hidden"><span style="display:block;height:100%;width:5.7%;background:#e8900a" data-pa-cont="vle-barra-preferenza"></span></span><p style="margin:14px 0 4px;font-weight:700;font-family:montserrat,sans-serif;font-size:.92em">Pluricandidature e soglie di sbarramento &mdash; <span data-pa-cont="vle-num-pluricandidature">4.837 / 50.000 (9.7%)</span></p><span style="display:block;height:10px;border-radius:5px;background:#f0e6d3;overflow:hidden"><span style="display:block;height:100%;width:9.7%;background:#e8900a" data-pa-cont="vle-barra-pluricandidature"></span></span><p style="margin:14px 0 4px;font-weight:700;font-family:montserrat,sans-serif;font-size:.92em">Voto congiunto obbligatorio &mdash; <span data-pa-cont="vle-num-congiunto">4.466 / 50.000 (8.9%)</span></p><span style="display:block;height:10px;border-radius:5px;background:#f0e6d3;overflow:hidden"><span style="display:block;height:100%;width:8.9%;background:#e8900a" data-pa-cont="vle-barra-congiunto"></span></span><p style="margin-top:14px;color:#666;font-size:.88em">Numeri letti direttamente sulla piattaforma del Ministero: non li aggiorniamo in automatico, il numero vero &egrave; sempre quello sulla pagina di firma.</p>
</div>

<div class="box-info" style="background:#fff4e0;border-color:#ffb84d">
<strong>&#x1F534; Il 10 settembre il Senato ha respinto la preferenza pura</strong><br><br>
Nella stessa seduta in cui discuteva lo Stabilicum, il Senato ha bocciato (68 s&igrave; contro 99 no) il subemendamento che avrebbe abolito i capilista bloccati introducendo il voto di preferenza per tutti i candidati: il governo si era rimesso all&rsquo;Aula, e il centrodestra ha votato compatto contro. &Egrave; lo stesso punto al centro della <strong style="display:inline">prima delle tre leggi qui sopra</strong> (voto di preferenza e primarie): per via parlamentare la proposta non &egrave; passata, e la via delle leggi di iniziativa popolare resta l&rsquo;unica in cui a deciderlo sono direttamente <strong style="display:inline">50.000 firme di cittadini</strong>, non i gruppi in Aula.
<p class="fonte" style="margin-top:10px"><em>Dettagli del voto: <a href="stabilicum-senato-settembre2026.html">Stabilicum al Senato: il nodo ballottaggio</a>.</em></p>
</div>

<h2>Perch&eacute; lo sosteniamo</h2>

<p>Partecipazione Attiva segue da tempo il tema della legge elettorale, anche nel dibattito sullo Stabilicum. Due leggi elettorali precedenti, il <strong style="display:inline">Porcellum</strong> e l&rsquo;<strong style="display:inline">Italicum</strong>, sono state dichiarate incostituzionali dalla Corte Costituzionale (sentenze <strong style="display:inline">1/2014</strong> e <strong style="display:inline">35/2017</strong>), e sull&rsquo;attuale Rosatellum pendono ricorsi in Cassazione. Condividiamo la richiesta di fondo &mdash; <strong style="display:inline">restituire agli elettori la possibilit&agrave; di scegliere chi li rappresenta</strong>, invece di liste bloccate decise dalle segreterie &mdash; e per questo sosteniamo la raccolta firme. Non ci esprimiamo punto per punto su ogni singola soluzione tecnica proposta (per esempio l&rsquo;ampiezza esatta della riduzione delle firme, o il dettaglio del meccanismo di voto disgiunto): quelle restano scelte di chi ha scritto il testo.</p>

<p style="font-size:.92em;color:#555">Fonti: piattaforma <em>firmereferendum.giustizia.it</em> del Ministero della Giustizia (ID iniziativa 5200000, 5200001, 5200003); sito del promotore <em>votolibeguale.it</em>.</p>

<p><em>Le tre leggi sono promosse dall&rsquo;Associazione per la Rappresentanza &laquo;Voto LibEguale&raquo;; i contenuti e le richieste sono suoi. Partecipazione Attiva le <strong>sostiene</strong> nella loro richiesta di fondo e invita a firmare: non ne e&rsquo; promotrice come movimento. Il legame per&ograve; c&rsquo;&egrave; ed &egrave; noto: Stefano Francesco Piva, del Direttivo, &egrave; cofondatore e vicepresidente di Voto LibEguale, e lui come il portavoce Luigi Spanu si sono presentati alle attivit&agrave; dell&rsquo;associazione come membri di Partecipazione Attiva, non a titolo privato. Sostenerle non implica l&rsquo;adesione del movimento a ogni singola soluzione tecnica scelta dai proponenti.</em></p>

</article>
'''

BODY_RCAUTO_PAOLO = r"""<style>.pa-fig{margin:32px 0}.pa-yt{width:100%;max-width:760px;margin:0 auto}.pa-yt button{display:block;width:100%;padding:0;border:0;background:none;cursor:pointer;position:relative;line-height:0}.pa-yt img,.pa-yt iframe{width:100%;aspect-ratio:16/9;height:auto;display:block;border:0;border-radius:14px;box-shadow:0 6px 20px rgba(0,0,0,.12)}.pa-yt-play{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}.pa-yt-play svg{width:78px;height:78px}.pa-yt button:hover .pa-yt-play svg,.pa-yt button:focus .pa-yt-play svg{width:88px;height:88px}.pa-fig figcaption{font-family:montserrat,sans-serif;font-size:.85em;color:#9c5b00;margin-top:14px;text-align:center;font-weight:700;max-width:620px;margin-left:auto;margin-right:auto;line-height:1.5}.pa-trascr{margin:26px auto 0;max-width:760px;border:1px solid #f0e6d3;border-radius:12px;padding:12px 16px;background:#fffdf8}.pa-trascr summary{font-family:montserrat,sans-serif;font-weight:700;color:#8a4e00;cursor:pointer}.pa-trascr-testo{margin-top:12px;font-size:.95em;line-height:1.75}.pa-cta{display:block;max-width:420px;margin:30px auto;text-align:center;background:#e07b00;color:#fff;font-family:montserrat,sans-serif;font-weight:700;padding:16px 22px;border-radius:12px;text-decoration:none}.pa-cta:hover{background:#c26a00}</style>
<h2>Stessa auto, stessa guida, prezzo diverso</h2>

<p>Chi guida un&rsquo;auto a Napoli paga l&rsquo;RC Auto molto pi&ugrave; di chi la guida ad Aosta. Secondo l&rsquo;IVASS, nel primo trimestre 2026 il prezzo medio effettivamente pagato per un&rsquo;autovettura &egrave; stato di <strong>599,1 euro a Napoli</strong> e di <strong>342,0 euro ad Aosta</strong>: 257 euro di differenza, circa una volta e tre quarti. E la distanza non cambia fra chi non ha mai causato un incidente: in prima classe di merito si pagano 573,7 euro a Napoli e 315,2 ad Aosta.</p>

<p><strong>Paolo Neri</strong>, del Comitato Direttivo di Partecipazione Attiva, spiega in un quarto d&rsquo;ora la proposta di legge del movimento per superare questa disparit&agrave;. &Egrave; il terzo dei sei appuntamenti di settembre sulla WebTV.</p>

<div class="pa-fig">
<div class="pa-yt" id="ytrcauto">
<button type="button" onclick="var d=document.getElementById('ytrcauto');d.innerHTML='<iframe src=\'https://www.youtube-nocookie.com/embed/Hr41AfHuCLg?autoplay=1&amp;rel=0\' title=\'RC Auto: perché a Napoli si paga di più, con Paolo Neri\' frameborder=\'0\' allow=\'accelerometer;autoplay;clipboard-write;encrypted-media;gyroscope;picture-in-picture\' allowfullscreen></iframe>';return false;" aria-label="Guarda il video: RC Auto, perch&eacute; a Napoli si paga di pi&ugrave;, con Paolo Neri">
<img src="images/rcauto-paolo-poster.jpg" alt="RC Auto &mdash; la proposta di legge di Partecipazione Attiva, con Paolo Neri" width="1280" height="720" loading="lazy">
<span class="pa-yt-play" aria-hidden="true"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="12" fill="rgba(0,0,0,.55)"/><path d="M9.5 7.5v9l7-4.5z" fill="#fff"/></svg></span>
</button>
</div>
<figcaption>RC Auto: perch&eacute; a Napoli si paga di pi&ugrave;, con Paolo Neri. Video integrale, 15 minuti e 44 secondi. Il filmato parte solo se lo apri tu.</figcaption>
<details class="pa-trascr">
  <summary>Trascrizione del video</summary>
  <div class="pa-trascr-testo">
    <p>Buongiorno a tutti coloro che dimostrano di avere la curiosità di sapere come Partecipazione Attiva voglia risolvere il discorso delle disparità territoriali tra le tariffe della responsabilità civile auto dove la gente paga il triplo rispetto a quella di un'altra provincia comunque andrò a dilungarmi un po', evitando soprattutto i particolari tecnici il più possibile, mi presento, mi chiamo Paolo Neri e sono membro del direttivo di Partecipazione Attiva. Voglio appunto illustrarvi, evitando il più possibile dettagli tecnici, un'iniziativa intrapresa da Partecipazione Attiva per eliminare le disparità territoriali delle tariffe della responsabilità civile auto tra le province italiane.</p>
    <p>Non si può infatti ritenere giusto che i premi delle polizze siano fissati dalle compagnie con il criterio dell'effetto del rischio che ha una provincia rispetto a un'altra provincia italiana. questo modo sono penalizzati tutti gli abitanti della provincia in modo indiscriminato e tutti gli abitanti ovviamente assicurati, ce l'hanno tutti la macchina, anche quelli però che sono onesti e non rubano le assicurazioni. Poi viene trascurato un principio fondamentale dove non si ritiene più che la responsabilità penale, ma anche civile, sia soprattutto e necessariamente individuale.</p>
    <p>Quindi se io sbaglio vado a pagare quello mio sbaglio, ma se non sbaglio non vedo perché devo subire il cosiddetto effetto rischio calcolato dalle assicurazioni su quella, su tutta la provincia dove abito io. L'assicurazione non deve essere legata al codice d'avviamento postale.</p>
    <p>Sul tema della responsabilità civile auto è stata già presentata in Parlamento dall'onorevole Borrelli di Alleanza Verdi e Sinistra una proposta di legge che per noi condivisibile, ma che invece è stata respinta. Quindi dobbiamo evitare che l'apposita Commissione parlamentare respinga anche la nostra.</p>
    <p>In effetti ci dovremmo essere riusciti a delineare i presupposti affinché si è accolta se essa andare soprattutto in contrasto con la lobby delle assicurazioni, prevedendo tra l'altro se è possibile un confronto preventivo con l'ANIA, che è l'associazione nazionale tra le imprese assicuratrici. Una cosa da sottolineare è che la nostra proposta non prevede nessun costo aggiuntivo per gli assicurati non intacca i ricavi delle compagnie perché usa come massa di manovra le risorse economiche già utilizzate dal sistema ed è a costo zero per il bilancio dello Stato e poi soprattutto non lede il concetto di libertà di impresa Tutta l'architettura della nostra proposta parte dall'analisi dell'indipendenza ed autonomia finanziaria dell'Istituto di Vigilanza delle Assicurazioni, conosciuto con l'acronimo di IVASS, il cui funzionamento e mantenimento è assicurato per legge dai contributi di obbligatori che le stesse compagnie vigilate versano all'istituto stesso in una percentuale sui ricavi fissata dal MEF con decreto annuale su indicazioni dello stesso IVASS.</p>
    <p>In effetti la procedura è la stessa per le altre autorità indipendenti, come ad esempio l'ARERA, autorità di regolazione per energia, reti e ambiente, che riceve contributi per il suo funzionamento dalle aziende dalle stesse vigilate che operano nei settori di energia, gas, acqua, rifiuti e teleriscaldamento. L'IVASS è un'autorità di diritto pubblico, indipendente come va abbiamo detto dal punto di vista amministrativo, e non effettua però una vera e propria programmazione finanziaria, ma presenta al MEF solo una stima delle proprie esigenze per l'anno successivo da coprire con i contributi imposti con decreto alle compagnie dal MEF.</p>
    <p>Il risultato è che il sistema genera ogni anno un'eccedenza di fondi dopo che siano state sostenute tutte le spese di funzionamento, compreso gli stipendi dei 367 dipendenti. E che succede?</p>
    <p>Che nel 2025 abbiamo raggiunto il record. L'Ivas ha ricevuto circa 112 milioni di euro attraverso i contributi e altre entrate minori la rimanenza dopo aver sostenuto le spese è stata di 58 milioni di euro che però non sono tutti destinati poi ad andare al tesoro visto che non sono state spese perché una grossa fetta rimane all'IVASS vincolata per soddisfare contratti pluriennali ed altre esigenze non facilmente tra l'altro verificabili in quanto, in virtù della sua autonomia amministrativa, tra l'altro secondo noi pure mal interpretata, va in deroga alla normativa in vigore sulla trasparenza.</p>
    <p>Dei 58 milioni quindi avanzate passati dalla gestione del 2025, l'IVASS ha vincolato per le sue esigenze 44 milioni e mezzo di Euro e solo 15 milioni di Euro sono resti disponibili per il MEF. Queste considerazioni già potrebbero abbassare per cercare di modificare il sistema.</p>
    <p>C'è poi da sottolineare che fino al 2014 il MEF, nei decreti annuali, specificava che la parte responsabilità civile auto dei ricavi delle compagnie non era da utilizzare per calcolare i contributi di vigilanza, quelli che servono per mantenere l'IVASS. Nei successivi decreti, infatti, ministeriali, questa precedenza non compare e per tale scopo vengono citati i ricavi solo in modo generico ovviamente poi le compagnie questi contributi li gestiscono come spese di gestione scaricabili fiscalmente sorvolo su un fatto importante che le compagnie di assicurazione così come tutte le altre attività imprenditoriali private e privatistiche, soprattutto quella a partecipazione statale, dovrebbero osservare l'articolo 41 della Costituzione che vincola al bene collettivo il diritto comunque sempre garantito alla libertà di iniziativa economica privata che non deve però tendere semplicemente all'aumento dei profitti dell'azienda.</p>
    <p>Nel caso delle tariffe RC Auto, così come per le bollette per le utenze, fino ad arrivare al prezzo dei carburanti, il principio fissato dall'articolo 41, che diceva che le aziende devono pensare al bene collettivo, non sembra affatto rispettato, né garantito in modo sensibile dalle autorità di garanzia di settore. Tra l'altro, questo principio, affermato dall'articolo 41, è stato più volte ribattito dalla Corte Costituzionale con delle sentenze che, sostanzialmente, non sono state eseguite dai governi di turno.</p>
    <p>In effetti, le tariffe R.C. auto aumentano senza sosta e si cade, addirittura nello sconforto, si prende atto che nel 2025 le Generali ed Unipol, due compagnie così prese a caso, abbiano realizzato rispetto all'anno precedente, nel 2024, le Generali un utile di più 14,5% con dividendi per gli azionisti di un più 400,7%. Unipol addirittura ha raggiunto un più 36,8% di utile con dividendi arrivati ad un più 31,8%.</p>
    <p>Alla fine comunque il sistema della RC Auto ha raggiunto i massimi livelli di sfiducia nel sentimento dei cittadini. i quali subiscono anche l'ingiustizia della differenza territoriale delle tariffe RC Auto. Ed ecco appunto che i cittadini per autodifesa secondo noi ricorrono a via di fuga come le targhe estere per limitare i danni al portafoglio quando si vede addirittura che un premio di mercato del mezzo assicurato.</p>
    <p>Per Partecipazione Attiva è giunta l'ora di dare il segnale ai cittadini che lo Stato, le istituzioni, le amministrazioni pubbliche facciano qualcosa di concreto per gli interessi degli stessi cittadini. Una delle proposte prevede che tutte le eccedenze di amministrazione dell'IVASS siano versate integralmente ogni anno al MEF per realizzare il fondo perequativo RC Auto, il quale gradualmente andrà a ridurre i premi fino alla parità nazionale, annullando per il cittadino l'effetto rischio territoriale. Poi viene sottolineato che il decreto dovrà specificare chiaramente che i contributi obbligatori dovranno essere calcolati solo sui ricavi provenienti dai rami diversi. della RC auto. Per evitare poi che il fondo resti senza alimentazione, perché il MEF potrebbe sempre calibrare le aliquote, le percentuali, solo per coprire i costi dell'IVASS, è fissata una quota minima del 40% dei ricavi da destinare al fondo. Indipendentemente dal eccedenze di amministrazione qualora ci fossero. In pratica il fondo garantisce alle compagnie la copertura immediata del rischio territoriale senza ridurre i loro ricavi e questo per non incorrere nell'edere la libertà di impresa. L'assicurato gode di una riduzione immediata del premio senza penalizzazioni, perché sono coperte le differenze dal fondo perequativo. Con il tempo, sotto la sorveglianza e la responsabilità dell'IVASS, la quota parte della tariffa RC auto legata al rischio territoriale si ridurrà fino a raggiungere la parità tariffaria. Il fondo gestito dal MEF cesserà la sua funzione e verrà soppresso. La transizione verso il riordino del settore prevede fino a 18 mesi per chiudere i sospesi dell'IVASS che dovrà poi rendere i conti annualmente e relazionare il Parlamento dopo la certificazione. della Corte dei Conti. Nella nostra proposta di legge sono previste misure poi complementari a costo zero, come un sistema antifrode centralizzato, una tabella unica per i risarcimento e una rete di riparazione certificata. Misure, tra l'altro, sempre ipotizzate, ma mai messe in atto la proposta rc auto di Partecipazione Attiva vuole essere un atto di giustizia e trasparenza con i presupposti messi a criterio della nostra proposta di legge che sono difficilmente confutabili si spera nel parere favorevole della commissione parlamentare preposta al suo esame Partecipazione Attiva crede che questa sua proposta di legge sia da considerarsi un passo importante per avvicinare l'istituzione ai cittadini e infondere con atti concreti un po' di quella fiducia persa in tutti questi anni grazie alle continue vessazioni subite solo per consentire ai soliti noti di ottenere il maggiori profitti. La nostra proposta di legge che è stata redatta vuole raggiungere per adesso l'uniformità territoriale delle tariffe RC auto, ma come avrete intuito ci sono ben altri aspetti che riguardano anche altri settori che sono sempre regolamentati da leggi specifiche e particolari che dovrebbero essere tutte riviste. Lo sforzo sarà appunto di portare tutti i settori nell'ambito del rispetto dell'articolo 41 della Costituzione, cioè sia all'imprenditoria privata e privatistica, sia al profitto, ma tutto nel rispetto prioritario del bene collettivo che può essere il posto di lavoro assicurato, tariffe eque, ecc. ringrazio tutti voi per l'attenzione un saluto</p>
  </div>
</details>
</div>

<h2>Il principio: paga chi sbaglia</h2>

<blockquote><p>&laquo;Se io sbaglio vado a pagare quello mio sbaglio, ma se non sbaglio non vedo perch&eacute; devo subire il cosiddetto effetto rischio calcolato dalle assicurazioni su quella, su tutta la provincia dove abito io.&raquo;</p></blockquote>

<p>Per Paolo il premio dovrebbe dipendere dalla responsabilit&agrave; di chi guida, non dal luogo in cui abita. Il criterio del rischio provinciale colpisce tutti i residenti allo stesso modo, compresi quelli che non hanno mai fatto un incidente. La sua sintesi sta in una riga: &laquo;L&rsquo;assicurazione non deve essere legata al codice d&rsquo;avviamento postale.&raquo;</p>

<h2>La proposta: un fondo perequativo</h2>

<p>La proposta di legge di Partecipazione Attiva prevede un <strong>fondo perequativo RC Auto</strong>, gestito dal Ministero dell&rsquo;Economia, che compensi le differenze territoriali e riduca gradualmente i premi fino alla parit&agrave; nazionale. Secondo Paolo non comporta costi aggiuntivi per gli assicurati, non intacca i ricavi delle compagnie ed &egrave; a costo zero per il bilancio dello Stato, perch&eacute; usa &laquo;come massa di manovra le risorse economiche gi&agrave; utilizzate dal sistema&raquo;.</p>

<p>Da dove verrebbero quelle risorse lo dice nel video: la proposta vuole che &laquo;tutte le eccedenze di amministrazione dell&rsquo;IVASS siano versate integralmente ogni anno al MEF per realizzare il fondo perequativo&raquo;.</p>

<h2>Dove vanno oggi le eccedenze dell&rsquo;IVASS</h2>

<p>L&rsquo;IVASS, l&rsquo;autorit&agrave; che vigila sulle assicurazioni, si finanzia con i <strong>contributi di vigilanza</strong> versati da compagnie e intermediari. La misura la fissa ogni anno il Ministro dell&rsquo;Economia con decreto, su proposta dell&rsquo;Istituto.</p>

<p>Al 31 dicembre 2025 l&rsquo;avanzo di amministrazione dell&rsquo;IVASS era di <strong>59,5 milioni di euro</strong>: 44,5 vincolati &mdash; trattamento di fine rapporto, oneri futuri del personale, fondi per rischi e oneri &mdash; e 15,0 disponibili. Oggi l&rsquo;avanzo disponibile resta all&rsquo;Istituto e finanzia il bilancio dell&rsquo;anno dopo: nel bilancio di previsione 2026 l&rsquo;avanzo che concorre al pareggio &egrave; di 15,1 milioni. La proposta chiede di cambiare questa destinazione e portare le eccedenze nel fondo.</p>

<p>In fondo al video Paolo aggiunge una precisazione scritta sulla programmazione finanziaria dell&rsquo;IVASS.</p>

<h2>L&rsquo;articolo 41</h2>

<blockquote><p>&laquo;L&rsquo;iniziativa economica privata &egrave; libera. Non pu&ograve; svolgersi in contrasto con l&rsquo;utilit&agrave; sociale [&hellip;]&raquo;</p><p><em>Costituzione, articolo 41</em></p></blockquote>

<p>Paolo lo richiama per ricordare che la libert&agrave; d&rsquo;impresa delle compagnie resta garantita, ma dentro un limite: il bene collettivo. Nel caso delle tariffe RC Auto, come per le bollette e per il prezzo dei carburanti, secondo lui quel limite dovrebbe pesare di pi&ugrave;.</p>

<blockquote><p>&laquo;La proposta RC auto di Partecipazione Attiva vuole essere un atto di giustizia e trasparenza.&raquo;</p></blockquote>

<p>La campagna del movimento sull&rsquo;RC Auto &egrave; raccolta nella pagina <a href="rcauto.html">RC Auto uguale per tutti</a>.</p>

<p><em>Il video dura 15 minuti e 44 secondi ed &egrave; integrale: nessun taglio. In fondo, una precisazione scritta di Paolo Neri.</em></p>

<p><em>Fonti delle cifre in questa pagina: IVASS, indagine IPER sui prezzi effettivi della garanzia r.c. auto, primo trimestre 2026 (tavole 12 e 16); IVASS, Bilancio di esercizio 2025 e Bilancio di previsione 2026. Le considerazioni del video sono di Paolo Neri, membro del Comitato Direttivo di Partecipazione Attiva.</em></p>
"""


ART_RCAUTO_PAOLO_OLD = {
  'slug'         : 'rcauto-paolo-neri.html',
  'autore'       : 'neri',
  'data_iso'     : '2026-09-10',
  'data_human'   : '10 settembre 2026',
  'data_badge'   : '10 SETTEMBRE 2026',
  'lettura_min'  : 5,
  'categoria_hero': '\U0001F697 RC Auto',
  'og_image'     : 'images/organigramma/paolo-neri.webp',
  'h1'           : 'RC Auto: perch&eacute; a Napoli si paga di pi&ugrave;',
  'sottotitolo'  : 'Stessa auto, stessa guida, prezzo diverso. Paolo Neri, del Comitato Direttivo, spiega la proposta di legge di Partecipazione Attiva: un premio legato a chi guida, non al codice postale.',
  'meta_desc'    : 'A Napoli l&rsquo;RC Auto costa 599 euro, ad Aosta 342 (IVASS). Paolo Neri spiega la proposta di Partecipazione Attiva: un fondo perequativo verso la parit&agrave;.',
  'card_cat'     : 'RC AUTO',
  'card_title'   : 'RC Auto: perch&eacute; a Napoli si paga di pi&ugrave;',
  'card_desc'    : 'Stessa auto, stessa guida, prezzo diverso: a Napoli 599 euro, ad Aosta 342. Paolo Neri spiega la proposta di legge del movimento, nel terzo dei sei appuntamenti di settembre sulla WebTV.',
  'ticker_emoji' : '\U0001F697',
  'ticker_tema'  : 'WEBTV',
  'ticker_testo' : 'RC Auto: perch&eacute; a Napoli si paga di pi&ugrave; &mdash; Paolo Neri spiega la proposta di legge sulla WebTV',
  'body'         : BODY_RCAUTO_PAOLO,
}

BODY_PENSATTIVO_APE_VIDEO = r"""<style>.pa-lead{font-size:1.12em!important;color:#8a4e00!important;font-weight:600}.pa-box{background:#fff8ee;border:2px solid #ffd580;border-radius:16px;padding:24px 28px;margin:28px 0}.pa-box h3{font-family:montserrat,sans-serif;color:#9c5b00;font-size:1em;font-weight:800;text-transform:uppercase;letter-spacing:.5px;margin:0 0 10px}.pa-dl{display:flex;align-items:center;gap:16px;border:2px solid #e8900a;border-radius:14px;padding:20px 22px;margin:30px 0;background:#fff8ee}.pa-dl .ico{flex:0 0 auto;width:46px;height:46px;border-radius:10px;background:#5f3500;color:#fff;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:.72em;font-family:montserrat,sans-serif}.pa-dl .t{flex:1 1 auto;font-family:montserrat,sans-serif;font-size:.84em;color:#555;line-height:1.5}.pa-dl .t b{color:#8a4e00;display:block;margin-bottom:3px}.pa-dl a.btn{flex:0 0 auto;background:#e8900a;color:#2b1a00;text-decoration:none;padding:11px 20px;border-radius:50px;font-family:montserrat,sans-serif;font-weight:700;font-size:.84em}</style>

<p class="pa-lead">Il volume completo esce presto. Nell&rsquo;attesa, PensAttivo &mdash; la mascotte del movimento &mdash; ne illustra a grandi linee il contenuto in undici minuti: il problema dell&rsquo;astensione, le radici storiche del sorteggio, come funzionano le direttive vincolanti, le tre leggi costituzionali e i costi.</p>

<div style="position:relative;padding-bottom:56.25%;height:0;overflow:hidden;border-radius:10px;margin:1.5em 0">
  <iframe
    src="https://www.youtube-nocookie.com/embed/KHBT1XlljnQ"
    title="Il Progetto APE spiegato da PensAttivo"
    style="position:absolute;top:0;left:0;width:100%;height:100%;border:0"
    loading="lazy"
    allowfullscreen>
  </iframe>
</div>

<div class="pa-box">
<h3>Perch&eacute; conta proprio in campagna elettorale</h3>
<p>Ogni cinque anni gli elettori affidano un mandato, e per cinque anni non hanno pi&ugrave; voce: oggi chi ignora una promessa fatta per ottenere un voto non deve darne conto a nessuno. &Egrave; il vuoto che l&rsquo;APE prova a colmare: le direttive delle assemblee sorteggiate sono vincolanti non nel senso che impongono una decisione, ma nel senso che chi le riceve &mdash; Governo, Regioni, Comuni &mdash; deve attuarle oppure motivare pubblicamente il rifiuto, con un voto a maggioranza assoluta. Proprio nei periodi elettorali, quando i programmi si moltiplicano, &egrave; pensato per restare acceso anche dopo il voto: un canale permanente che tiene gli eletti indirizzati verso quello che hanno promesso, o verso quello che i cittadini chiedono loro attraverso l&rsquo;Ufficio Popolare Territoriale.</p>
</div>

<div class="pa-dl">
<div class="ico">PDF</div>
<div class="t"><b>La sintesi pubblica del volume</b>7 pagine: il problema dell&rsquo;astensione, le radici storiche del sorteggio, come funziona l&rsquo;APE, le tre leggi costituzionali, il quadro dei costi, le domande frequenti e le criticit&agrave; dichiarate dagli stessi proponenti. Il volume completo &mdash; 207 pagine, con il testo integrale delle tre leggi costituzionali &mdash; &egrave; di prossima pubblicazione.</div>
<a class="btn" href="documenti/APE_Sintesi_Pubblica.pdf" target="_blank" rel="noopener">Scarica la sintesi</a>
</div>

<h2>Una chiamata unitaria, non di Partecipazione Attiva</h2>
<p>Siamo nella fase di massima diffusione: si parla a tutti i cittadini, e in particolare alle tante piccole associazioni &mdash; come lo &egrave; Partecipazione Attiva &mdash; che da sole pesano poco e insieme possono incidere. Per questo Partecipazione Attiva ha aperto una rete che invita singoli cittadini, associazioni, movimenti e comitati civici a condividere questi principi, con peso paritario per ogni soggetto aderente: nessuna gerarchia, nessuna propriet&agrave; del progetto. Non &egrave; la proposta di un movimento che chiede sostegno: &egrave; una chiamata a costruire insieme, da attivisti e sostenitori alla pari, uno strumento istituzionale vero attraverso cui i cittadini abbiano finalmente voce.</p>

<p><a href="rete-ape.html" style="color:#9c5b00;font-weight:700">&rarr; Scopri la Rete APE e come aderire</a></p>

<p style="margin-top:28px">Il progetto per esteso &mdash; il sorteggio, i tre livelli, il ciclo dell&rsquo;istanza, i costi dettagliati, cosa insegna il mondo &mdash; &egrave; sulla pagina dedicata: <a href="ape.html" style="color:#9c5b00;font-weight:700">APE &mdash; Assemblea Popolare Ecumenica</a>.</p>

<p><em>Questo video &egrave; condotto da un personaggio animato con voce sintetica generata da intelligenza artificiale. Le idee e i numeri riportati vengono dal documento del progetto APE.</em></p>
"""


ART_PENSATTIVO_APE_VIDEO_OLD = {
  'slug'         : 'pensattivo-progetto-ape-video.html',
  'autore'       : 'pa',
  'data_iso'     : '2026-09-18',
  'data_human'   : '18 settembre 2026',
  'data_badge'   : '18 SETTEMBRE 2026',
  'lettura_min'  : 4,
  'categoria_hero': '\U0001F41D Progetto APE',
  'og_image'     : 'images/pensattivo-progetto-ape-card.jpg',
  'h1'           : 'PensAttivo racconta il Progetto APE',
  'sottotitolo'  : 'In undici minuti, l&rsquo;Assemblea Popolare Ecumenica spiegata a grandi linee. Esce la sintesi pubblica del volume, e si apre la fase di massima diffusione: cittadini e piccole associazioni, alla pari, per uno strumento che tenga gli eletti fedeli a quanto promesso.',
  'meta_desc'    : 'PensAttivo spiega in video il Progetto APE. Sintesi pubblica scaricabile e chiamata aperta a cittadini e associazioni per uno strumento che vincoli gli eletti.',
  'card_cat'     : 'PROGETTO APE',
  'card_title'   : 'PensAttivo racconta il Progetto APE: la chiamata &egrave; aperta',
  'card_desc'    : 'PensAttivo racconta l&rsquo;APE in undici minuti. Esce la sintesi pubblica, e si apre la fase di massima diffusione: cittadini e associazioni, alla pari, per un vero strumento che tenga gli eletti fedeli al voto.',
  'ticker_emoji' : '\U0001F41D',
  'ticker_tema'  : 'PROGETTO APE',
  'ticker_testo' : 'Il Progetto APE spiegato in video da PensAttivo &mdash; esce la sintesi pubblica, aperta la chiamata a cittadini e associazioni',
  'body'         : BODY_PENSATTIVO_APE_VIDEO,
}

BODY_SPANU_ANALFABETISMO = r"""<p>Il <strong>18 settembre 2026</strong> il nostro portavoce nazionale <strong>Luigi Spanu</strong> &egrave; intervenuto a un incontro live del <strong>Comitato Iniziative Popolari</strong> (presieduto da <strong>Mattia Orioli</strong>, al quale Partecipazione Attiva ha aderito), nel ciclo di incontri sulla legge elettorale iniziato a Genova e proseguito a luglio a Roma. Il tema della serata: <strong>analfabetismo elettorale e crisi dei partiti</strong>.</p>

<div style="position:relative;padding-bottom:56.25%;height:0;overflow:hidden;border-radius:10px;margin:1.5em 0">
  <iframe
    src="https://www.youtube-nocookie.com/embed/-aPNyfpepwY"
    title="Spanu: Analfabetismo elettorale e crisi dei partiti — le due proposte di Partecipazione Attiva"
    style="position:absolute;top:0;left:0;width:100%;height:100%;border:0"
    loading="lazy"
    allowfullscreen>
  </iframe>
</div>

<p style="margin:0 0 1.5em"><a href="https://www.youtube.com/watch?v=-aPNyfpepwY" target="_blank" rel="noopener noreferrer" style="color:#9c5b00;font-weight:700">&#x25B6;&#xFE0E; Guarda il video sul canale del Comitato Iniziative Popolari &rarr;</a></p>

<p>Spanu ha portato l&rsquo;analisi di Partecipazione Attiva sulle leggi elettorali che si sono succedute dal 1993 a oggi &mdash; che secondo la sua analisi hanno progressivamente tolto ai cittadini il diritto di scegliere direttamente i propri parlamentari &mdash; e ha presentato <strong>due proposte</strong> del movimento.</p>

<h2>Riformare i partiti dall&rsquo;interno</h2>

<p>La prima proposta &egrave; una <strong>legge di iniziativa popolare (LIP) per la riforma dei partiti</strong>, gi&agrave; segnalata &mdash; ha detto Spanu &mdash; dal presidente delle ACLI in un incontro precedente del ciclo. L&rsquo;obiettivo &egrave; impedire che nei partiti prevalga la leadership delle segreterie (quello che Spanu chiama <strong>&laquo;leaderismo&raquo;</strong> e <strong>&laquo;capocrazia&raquo;</strong>) a scapito della democrazia interna fra iscritti e attivisti.</p>

<p>Il collegamento con l&rsquo;attualit&agrave;: la nuova legge elettorale approvata al Senato, ora in discussione alla Camera, mantiene le <strong>liste bloccate</strong> e la figura del capolista &mdash; che secondo Spanu rafforzano proprio quella capocrazia. Una riforma dei partiti che garantisca liste costruite in modo democratico, ha detto, &egrave; la condizione perch&eacute; la legge elettorale conti davvero qualcosa per gli iscritti.</p>

<h2>L&rsquo;analfabetismo elettorale: una piattaforma nelle scuole</h2>

<p>La seconda proposta riguarda quello che Spanu chiama <strong>analfabetismo elettorale</strong>: i cittadini conoscono le leggi elettorali solo a ridosso del voto, quando ormai &egrave; tardi per incidere. La proposta &egrave; una <strong>piattaforma educativa e formativa</strong>, da introdurre nelle scuole superiori come &laquo;palestra di impegno civico partecipativo&raquo;.</p>

<p>Come modello, Spanu ha citato una buona pratica del movimento <strong>Pi&ugrave; Democrazia</strong> in Trentino sull&rsquo;alfabetizzazione elettorale, che si richiama ai principi del Consiglio d&rsquo;Europa sulla promozione della democrazia. Ha citato anche <strong>Decidim</strong>, la piattaforma open source per la partecipazione dei cittadini alle decisioni di Comuni e Regioni, nata al Comune di Barcellona e adottata in Italia &mdash; con il nome <strong>ParteciPa</strong> a livello nazionale (partecipa.gov.it) &mdash; dal Comune di Milano e dalle Regioni Emilia-Romagna, Puglia e Sicilia: uno strumento che esiste, ha detto Spanu, ma che le amministrazioni attivano solo se i cittadini lo chiedono &mdash; e per chiederlo bisogna prima sapere che esiste.</p>

<div class="pa-box">
<h3>L&rsquo;anteprima: il Progetto APE</h3>
<p>Nella parte finale dell&rsquo;intervento, Spanu ha anticipato il <strong>Progetto APE</strong> (Assemblea Popolare Ecumenica), la proposta di riforma costituzionale di Partecipazione Attiva: tre leggi &mdash; istituzione dell&rsquo;APE, abolizione del Senato, referendum propositivo &mdash; pensate per affiancare la democrazia rappresentativa con uno strumento di democrazia diretta, senza sostituirla. Il progetto per esteso &egrave; sulla pagina dedicata: <a href="ape.html" style="color:#9c5b00;font-weight:700">APE &mdash; Assemblea Popolare Ecumenica</a>, raccontato anche in video da <a href="pensattivo-progetto-ape-video.html" style="color:#9c5b00;font-weight:700">PensAttivo</a>.</p>
</div>

<p><em>Il video &egrave; stato pubblicato dal canale YouTube del Comitato Iniziative Popolari. Il resoconto qui sopra riprende gli argomenti dell&rsquo;intervento di Luigi Spanu; per il ragionamento per esteso, con le sue parole, si rimanda al video integrale.</em></p>
"""


BODY_APE_DOPO_IL_VOTO = r'''<style>.pa-fig{margin:32px 0}.pa-yt{width:100%;max-width:760px;margin:0 auto}.pa-yt button{display:block;width:100%;padding:0;border:0;background:none;cursor:pointer;position:relative;line-height:0}.pa-yt img,.pa-yt iframe{width:100%;aspect-ratio:16/9;height:auto;display:block;border:0;border-radius:14px;box-shadow:0 6px 20px rgba(0,0,0,.12)}.pa-yt-play{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}.pa-yt-play svg{width:78px;height:78px}.pa-yt button:hover .pa-yt-play svg,.pa-yt button:focus .pa-yt-play svg{width:88px;height:88px}.pa-fig figcaption{font-family:montserrat,sans-serif;font-size:.85em;color:#9c5b00;margin-top:14px;text-align:center;font-weight:700;max-width:620px;margin-left:auto;margin-right:auto;line-height:1.5}.pa-trascr{margin:26px auto 0;max-width:760px;border:1px solid #f0e6d3;border-radius:12px;padding:12px 16px;background:#fffdf8}.pa-trascr summary{font-family:montserrat,sans-serif;font-weight:700;color:#8a4e00;cursor:pointer}.pa-trascr-testo{margin-top:12px;font-size:.95em;line-height:1.75}.pa-cta{display:block;max-width:420px;margin:30px auto;text-align:center;background:#e07b00;color:#fff;font-family:montserrat,sans-serif;font-weight:700;padding:16px 22px;border-radius:12px;text-decoration:none}.pa-cta:hover{background:#c26a00}</style><style>.pa-lead{font-size:1.12em!important;color:#8a4e00!important;font-weight:600}.pa-box{background:#fff8ee;border:2px solid #ffd580;border-radius:16px;padding:24px 28px;margin:28px 0}.pa-box h3{font-family:montserrat,sans-serif;color:#9c5b00;font-size:1em;font-weight:800;text-transform:uppercase;letter-spacing:.5px;margin:0 0 10px}</style>

<div style="position:relative;padding-bottom:56.25%;height:0;overflow:hidden;border-radius:10px;margin:0 0 1.5em">
  <iframe
    src="https://www.youtube-nocookie.com/embed/tsJSC29VpAs"
    title="E dopo il voto? La proposta APE spiegata: che cos’è e come funziona"
    style="position:absolute;top:0;left:0;width:100%;height:100%;border:0"
    loading="lazy"
    allowfullscreen>
  </iframe>
</div>

<p class="pa-lead">Si discute tanto di legge elettorale, cioè di come scegliamo chi ci rappresenta. Ma dopo il voto, per cinque anni, che cosa può fare un cittadino? Oggi chi ignora una promessa elettorale o una proposta dei cittadini non deve darne conto a nessuno.</p>

<p>In questo video spieghiamo, con i documenti alla mano, l’<strong>APE – Assemblea Popolare Ecumenica</strong>: una proposta di riforma costituzionale ideata da <strong>Angelo Nicotra</strong>, presidente di Partecipazione Attiva. È pensata per chi non segue la politica tutti i giorni: ogni parola tecnica è spiegata, e c’è un esempio concreto.</p>

<div class="pa-box">
<h3>In breve</h3>
<ul>
<li><strong>Chi ne fa parte:</strong> cittadini comuni scelti per sorteggio dalle liste elettorali, con equilibrio di età, genere e territorio. Chi negli ultimi due anni è stato iscritto a un partito o ha avuto cariche politiche non può essere estratto. Chi accetta riceve un’indennità e permessi di lavoro retribuiti.</li>
<li><strong>Com’è fatta:</strong> tre livelli alla pari – Comune, Regione, nazionale – per oltre 6.500 assemblee e più di 46.000 cittadini sorteggiati. In ogni Comune, uno sportello fisico e digitale dove chiunque può portare una proposta.</li>
<li><strong>Come funziona:</strong> la proposta accolta diventa una direttiva. Chi la riceve deve attuarla, oppure respingerla con un voto a maggioranza assoluta e una motivazione pubblica. Entro un anno si verifica in pubblico l’attuazione.</li>
<li><strong>Se nessuno risponde:</strong> dopo 120 giorni di silenzio di Governo o Camera, due terzi dei sorteggiati nazionali oppure 500.000 cittadini possono chiedere un referendum propositivo, valido senza quorum. Se passa, il Governo ha 180 giorni per attuare la proposta.</li>
<li><strong>Cosa non è:</strong> non fa leggi, non governa, non sostituisce nessun organo. Si aggiunge alle istituzioni.</li>
<li><strong>Il pacchetto:</strong> tre leggi costituzionali, tutte insieme o nessuna – crea le assemblee, abolisce il Senato, introduce il referendum propositivo. Il Senato costa oggi 541 milioni di euro l’anno; secondo le nostre stime il sistema delle assemblee ne costerebbe 252, con un risparmio prudenziale di circa 250 milioni.</li>
</ul>
</div>

<p>Nel video diciamo anche i punti deboli che noi stessi riconosciamo: la tutela del posto di lavoro di chi viene sorteggiato, le rinunce, la preparazione di chi deve decidere su bilanci e sanità. Chi trova un errore, o una soluzione migliore, rende un servizio al progetto.</p>

<p>L’abbiamo proposto noi, ma il progetto non è nostro: la <a href="rete-ape.html">Rete APE</a> è aperta a singoli cittadini, comitati, associazioni, movimenti e piccoli partiti, con lo stesso peso per ogni aderente. L’adesione è gratuita. Il libro di Angelo Nicotra sul progetto, <em>«Morte della democrazia delegativa, viva la democrazia partecipativa»</em>, è in preparazione.</p>

<a class="pa-cta" href="rete-ape.html">Aderisci alla Rete APE</a>

<p><strong>I documenti:</strong> la <a href="ape.html">proposta APE per intero</a>, <a href="pensattivo-progetto-ape-video.html">il Progetto APE raccontato da PensAttivo</a>, e per la legge elettorale la <a href="https://www.camera.it/leg19/126?idDocumento=2822&amp;leg=19" rel="noopener" target="_blank">scheda dell’A.C. 2822 sul sito della Camera</a>.</p>

<details class="pa-trascr">
<summary>Trascrizione del video</summary>
<div class="pa-trascr-testo"><p>Buongiorno, qui è Partecipazione Attiva. Prima una cosa: la mia voce è fatta con l'intelligenza artificiale. I fatti no: vengono dai documenti, e ve li mostro uno per uno.</p><p>In queste settimane si parla molto di legge elettorale, cioè delle regole con cui votiamo i nostri rappresentanti. Il testo, approvato dalla Camera a luglio e modificato dal Senato, è tornato alla Camera il quindici settembre per l'ultimo passaggio. Tutto il dibattito ruota intorno a una domanda: come scegliamo chi ci rappresenta.</p><p>Quasi nessuno si fa la domanda successiva. Dopo il voto, che cosa può fare un cittadino? Per cinque anni, molto poco. Qualche strumento c'è: le petizioni, cioè richieste scritte al Parlamento; le proposte di legge scritte dai cittadini, con almeno cinquantamila firme; il referendum per cancellare una legge. Ma una proposta di legge dei cittadini obbliga il Parlamento a riceverla, non ad approvarla. Una promessa fatta in campagna elettorale, oggi, si può ignorare a costo zero.</p><p>Su questo vuoto lavora una proposta: l'APE, Assemblea Popolare Ecumenica. È una riforma costituzionale, cioè una modifica della Costituzione, ideata da Angelo Nicotra, presidente di Partecipazione Attiva. Ecumenica non ha niente di religioso: vuol dire aperta a tutti, senza distinzione di età, di ceto, di idee politiche.</p><p>Nicotra ha scritto anche un libro sul progetto, con tutti i dettagli e il testo completo della riforma. Si intitola «Morte della democrazia delegativa, viva la democrazia partecipativa», e si sta lavorando per farlo uscire presto.</p><p>Prima di tutto, che cosa non è. Non è un partito, e non presenta candidati. Non fa leggi, non governa, non prende il posto del Parlamento, delle Regioni o dei Comuni. Non è contro le istituzioni: si aggiunge a loro, come un canale permanente fra i cittadini e chi governa.</p><p>Come è fatta. Le assemblee sono formate da cittadini comuni, scelti non con le elezioni ma per sorteggio. Si estrae dalle liste elettorali, cioè fra tutti quelli che hanno diritto di voto, badando che ci sia il giusto equilibrio di età, di uomini e donne, di territori. Succede già con i giudici popolari dei processi in Corte d'Assise: nessuno fa campagna per diventarlo. Chi negli ultimi due anni è stato iscritto a un partito, o ha avuto cariche politiche, non può essere estratto.</p><p>Chi viene estratto può rinunciare. Chi accetta riceve un'indennità e ha diritto a permessi di lavoro pagati: così può partecipare anche chi lavora, e non solo chi ha tempo libero.</p><p>Le assemblee sono su tre livelli: una per il Comune, una per la Regione, una nazionale. In tutto, oltre seimilacinquecento assemblee, con più di quarantaseimila cittadini sorteggiati. Nessuna comanda sulle altre: ognuna parla alla sua istituzione, quella del Comune al sindaco e alla giunta, quella nazionale al Governo. In ogni Comune, poi, c'è uno sportello, fisico e digitale, dove qualunque cittadino può portare una proposta e ricevere una ricevuta.</p><p>Come funziona. Facciamo un esempio, inventato per capirci. Un gruppo di genitori chiede un attraversamento pedonale sicuro davanti alla scuola. I genitori portano la proposta allo sportello del Comune, e la proposta viene registrata in modo pubblico. L'assemblea del Comune la esamina; se la approva, la trasforma in una richiesta formale, che si chiama direttiva. A quel punto il Comune ha due strade. O la realizza, oppure la respinge: ma per respingerla deve votare a maggioranza assoluta, cioè con più della metà dei suoi componenti, e spiegare pubblicamente perché. Quello che oggi non esiste è proprio questo: non può più far finta di niente.</p><p>Per questo le direttive si chiamano vincolanti: non obbligano a dire sì, obbligano a rispondere. Se la proposta viene accolta, entro un anno l'istituzione deve dire in pubblico a che punto sono i lavori. I tempi sono fissati per legge: anche quando una proposta arriva a livello nazionale, ci vogliono al massimo centotrentacinque giorni.</p><p>Resta un caso: il Governo o la Camera che, per centoventi giorni, non fanno niente, né attuano la direttiva né spiegano il rifiuto. Allora si può chiedere un referendum propositivo, cioè un voto in cui sono i cittadini a decidere se quella proposta va fatta. Lo possono chiedere due terzi dei sorteggiati nazionali, oppure cinquecentomila cittadini con le loro firme. Vale senza quorum: non serve che vada a votare la metà degli elettori, conta il risultato di chi vota. Se il referendum passa, il Governo ha centottanta giorni per attuare la proposta.</p><p>C'è una parte che va detta per intero. La riforma sta in tre leggi costituzionali, che entrano in vigore tutte insieme o nessuna. La prima crea le assemblee, la seconda abolisce il Senato, la terza introduce il referendum propositivo. Resterebbe la sola Camera dei deputati, che continuerebbe a fare le leggi. Il Senato costa oggi cinquecentoquarantuno milioni di euro l'anno. Tutto il sistema delle assemblee, secondo le nostre stime, ne costerebbe duecentocinquantadue. Il risparmio, stimato con prudenza, è di circa duecentocinquanta milioni l'anno.</p><p>Un organo di garanzia controlla che i sorteggi siano regolari e che le risposte delle istituzioni siano serie. Dichiariamo anche i punti deboli: il posto di lavoro di chi viene sorteggiato, le tante rinunce, la preparazione di chi deve decidere su bilanci e sanità.</p><p>Chi porta avanti il progetto? L'abbiamo proposto noi, ma il progetto non è nostro. Abbiamo aperto una rete, la Rete APE, per cittadini singoli, comitati, associazioni, movimenti e piccoli partiti che non siedono in Parlamento. Ogni aderente pesa uguale, piccolo o grande che sia, e l'adesione è gratuita. Tra i principi scritti: nessuna distinzione di idee politiche, e nessun partito o potere economico che la controlli.</p><p>Oggi è soltanto una proposta. Per diventare realtà deve approvarla il Parlamento, con la procedura che serve per cambiare la Costituzione. La strada scelta è la proposta di legge dei cittadini: servono cinquantamila firme, e puntiamo a raccoglierne dieci volte tante.</p><p>Si può discutere tutto: il sorteggio, il costo, il Senato. Chi trova un errore, o una soluzione migliore, rende un servizio al progetto. Ma la domanda resta aperta, qualunque legge elettorale passi: tra un voto e l'altro, chi ascolta i cittadini? Se la proposta vi convince, aderite alla Rete APE: è gratuita. Trovate tutti i documenti sul nostro sito: l'indirizzo è scritto qui accanto. Grazie per l'ascolto.</p></div>
</details>

<p style="font-size:.88em;color:#666;margin-top:24px"><em>La voce del video è sintetica, generata con l’intelligenza artificiale. I fatti e i numeri vengono dai documenti del progetto APE e dagli atti della Camera dei deputati.</em></p>
'''

BODY_STABILICUM_CONVEGNO_MILANO = r'''<p>Luned&igrave; <strong>28 settembre 2026</strong>, alla <strong>Camera del Lavoro di Milano</strong>, si &egrave; svolto il convegno <strong>&laquo;Dalla parte della Costituzione &ndash; contro una legge elettorale che cambia gli equilibri democratici&raquo;</strong>. Dalle 17 alle 19.30 hanno parlato pi&ugrave; di trenta ospiti: costituzionalisti, ex magistrati, giornalisti, storici e politici.</p>

<p>L&rsquo;hanno convocato i costituzionalisti di <strong>Costituzione e Democrazia</strong>, la <strong>Fondazione Demo</strong> e <strong>Articolo 21</strong>, con il sostegno della <strong>Rete per un voto libero e uguale</strong>. La data non era casuale: nelle stesse ore la riforma tornava alla Camera per l&rsquo;ultima lettura.</p>

<p>Il punto di partenza era l&rsquo;appello <em>&laquo;Torniamo alla Costituzione&raquo;</em>, firmato da <strong>160 costituzionalisti</strong>.</p>

<p class="fonte"><em>Fonti: <a href="https://www.articolo21.org/2026/09/dalla-parte-della-costituzione-convegno-alla-camera-del-lavoro-di-milano-il-28-settembre/" target="_blank" rel="noopener noreferrer">Articolo 21, programma del convegno, 24 settembre 2026</a>; <a href="https://www.ilfattoquotidiano.it/2026/09/28/legge-elettorale-riforma-convegno-milano-notizie/8521146/" target="_blank" rel="noopener noreferrer">Simone Bauducco, Il Fatto Quotidiano, 28 settembre 2026</a>.</em></p>

<h2>Le voci della sala</h2>

<ul>
<li><strong>Maria Agostina Cabiddu</strong>, costituzionalista: la legge elettorale &egrave; una legge ordinaria, ma sono le regole del gioco e <em>&laquo;dovrebbe essere condivisa&raquo;</em>.</li>
<li><strong>Gianni Cuperlo</strong>, deputato Pd: l&rsquo;obbligo per le coalizioni di indicare prima del voto il nome del futuro premier <em>&laquo;mette chiaramente in discussione&raquo;</em> l&rsquo;articolo 92 della Costituzione.</li>
<li><strong>Peter Gomez</strong>, direttore del sito del Fatto Quotidiano: se chi ha il 42,02% prende cento parlamentari in pi&ugrave; di chi ha il 42,01%, <em>&laquo;c&rsquo;&egrave; qualcosa che non torna&raquo;</em>.</li>
<li><strong>Francesca Biondi</strong>, costituzionalista: la riforma spinge alla competizione <em>&laquo;tra personalit&agrave;, non tra proposte&raquo;</em>.</li>
<li><strong>Massimo Giannini</strong>, giornalista: l&rsquo;obiettivo &egrave; una <em>&laquo;capocrazia&raquo;</em>.</li>
<li><strong>Andrea Giorgis</strong>, costituzionalista e senatore Pd: <em>&laquo;un attacco al pluralismo&raquo;</em>.</li>
<li><strong>Gherardo Colombo</strong>, ex magistrato: <em>&laquo;tutto dipender&agrave; dal Presidente del Consiglio e il Parlamento sar&agrave; svilito&raquo;</em>.</li>
</ul>

<p class="fonte"><em>Fonti: Il Fatto Quotidiano, 28 settembre 2026 (<a href="https://www.ilfattoquotidiano.it/2026/09/28/legge-elettorale-riforma-convegno-milano-notizie/8521146/" target="_blank" rel="noopener noreferrer">resoconto</a> e <a href="https://www.ilfattoquotidiano.it/2026/09/28/legge-elettorale-colombo-parlamento-notizie/8521171/" target="_blank" rel="noopener noreferrer">intervento di Colombo</a>); <a href="https://www.alanews.it/2026/09/28/politica/video/milano-alla-camera-del-lavoro-il-convegno-contro-la-legge-elettorale-ce-da-preoccuparsi" target="_blank" rel="noopener noreferrer">Alanews, video del 28 settembre 2026</a> (Cabiddu, Cuperlo).</em></p>

<h2>E adesso: la strada della Consulta</h2>

<p>I promotori vogliono portare la legge davanti alla <strong>Corte costituzionale</strong> prima delle prossime elezioni, per evitare che il nuovo Parlamento venga eletto con una legge in parte illegittima. La strada &egrave; quella gi&agrave; percorsa contro il Porcellum e l&rsquo;Italicum: una causa davanti al giudice civile, che pu&ograve; mandare la questione alla Consulta.</p>

<p>Non tutti la vedono cos&igrave;: secondo <em>Libero</em>, l&rsquo;opposizione <em>&laquo;punta sui giudici&raquo;</em>.</p>

<p class="fonte"><em>Fonti: Articolo 21, programma del convegno; <a href="https://www.liberoquotidiano.it/news/politica/49248189/contro-legge-elettorale-pd-gia-punta-giudici/" target="_blank" rel="noopener noreferrer">Fausto Carioti, Libero, 28 settembre 2026</a>.</em></p>

<h2>Cosa dice davvero il testo</h2>

<p>Dal dossier ufficiale dei Servizi Studi di Camera e Senato sull&rsquo;A.C. 2822-B (16 settembre 2026):</p>

<ul>
<li><strong>Premio fisso:</strong> 70 seggi alla Camera e 35 al Senato per chi arriva primo con almeno il <strong>42%</strong> dei voti, ma solo se vince in <strong>tutte e due le Camere</strong>. Altrimenti il premio non va a nessuno.</li>
<li><strong>Tetto:</strong> 220 deputati su 400 e 113 senatori su 200.</li>
<li><strong>Preferenze:</strong> fino a tre, ma il capolista resta bloccato.</li>
<li><strong>Candidato premier:</strong> ogni forza politica lo indica nel programma; il nome non compare sulla scheda.</li>
<li><strong>Firme:</strong> 6.000 per collegio per presentare una lista (oggi 1.500), con esenzioni per chi &egrave; gi&agrave; in Parlamento.</li>
</ul>

<p><strong>Da dove viene il &laquo;cento&raquo; di Gomez.</strong> Il premio vale 70 + 35 = <strong>105 seggi</strong>. Chi supera la soglia li prende tutti, chi si ferma un soffio sotto non ne prende nessuno.</p>

<p><strong>Un controllo sul timore di Colombo.</strong> Per eleggere i cinque giudici della Consulta che spettano al Parlamento servono, dal quarto scrutinio, i <strong>tre quinti dei componenti</strong>: 360 voti su 600. Con il tetto della legge chi vince arriva al massimo a <strong>333</strong>: da solo non basta. Per i membri laici del Csm la regola &egrave; meno rigida: dal terzo scrutinio bastano i tre quinti <strong>dei votanti</strong>, non dei componenti. L&igrave; il peso di una maggioranza larga si sentirebbe di pi&ugrave;.</p>

<p>La Camera riesamina solo le modifiche del Senato. Secondo l&rsquo;Ansa il voto finale &egrave; atteso verso l&rsquo;<strong>8 ottobre</strong>.</p>

<p class="fonte"><em>Fonti: <a href="http://documenti.camera.it/leg19/dossier/Pdf/AC0469f.pdf" target="_blank" rel="noopener noreferrer">Servizi Studi di Camera e Senato, dossier A.C. 2822-B, 16 settembre 2026</a>, pp. 7-9; <a href="https://www.ansa.it/sito/notizie/politica/2026/09/23/legge-elettorale-da-domani-al-30-i-voti-in-commissione-poi-laula_b80acc4a-faf9-4a63-b8f7-c8cefab787fb.html" target="_blank" rel="noopener noreferrer">Ansa, 23 settembre 2026</a>; Costituzione, artt. 92 e 135; <a href="https://www.cortecostituzionale.it/documenti/download/pdf/CC_SS_fonti_lc_22111967_n_2_rev.pdf" target="_blank" rel="noopener noreferrer">legge costituzionale 2/1967, art. 3</a>; <a href="https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:1958-03-24;195" target="_blank" rel="noopener noreferrer">legge 195/1958, art. 22</a>.</em></p>

<h2>La nostra posizione</h2>

<p>Seguiamo lo Stabilicum dall&rsquo;inizio. La nostra posizione l&rsquo;abbiamo scritta in tre punti, e il convegno di Milano li tocca tutti.</p>

<p><strong>1. Il metodo.</strong> Non siamo contrari alla stabilit&agrave; di governo: &egrave; un obiettivo legittimo. Ma una legge elettorale &egrave; la regola con cui i cittadini esercitano la sovranit&agrave;, e <strong>non pu&ograve; essere scritta da una sola parte, a proprio vantaggio</strong> (<a href="stabilicum-nota-spanu-17lug2026.html">la nota del portavoce Luigi Spanu, 17 luglio</a>).</p>

<p><strong>2. Chi sceglie gli eletti.</strong> Con il capolista bloccato, nella grande maggioranza dei collegi un partito elegge un solo deputato, e quel deputato &egrave; il capolista. Le tre preferenze, l&igrave;, non spostano nulla: sono <strong>l&rsquo;ombra di una preferenza</strong>. Il nome lo sceglie la segreteria, non chi vota (<a href="preferenze-stabilicum-luglio2026.html">La preferenza che non ti fa scegliere</a>).</p>

<p><strong>3. Il criterio.</strong> Una legge elettorale &egrave; giusta solo se la accetteresti <strong>senza sapere in anticipo se vincerai o perderai</strong> (<a href="legge-elettorale-giusta.html">Una legge elettorale giusta</a>). Fra i cinque requisiti che ne derivano c&rsquo;&egrave; questo: chi vince non deve potersi impadronire <strong>da solo</strong> degli organi di garanzia.</p>

<p>Su quest&rsquo;ultimo punto, con onest&agrave;: il timore espresso a Milano va misurato. Con il tetto di 333 parlamentari la maggioranza non arriva da sola ai 360 voti necessari per i giudici della Consulta: l&igrave; il nostro criterio regge. &Egrave; meno solido sul Csm, dove dal terzo scrutinio contano i votanti. E non regge sulle firme: lo Stabilicum le porta a 6.000 per collegio ed esenta chi &egrave; gi&agrave; in Parlamento. &Egrave; la direzione opposta a quella che sosteniamo.</p>

<p>Per questo sosteniamo le tre leggi di iniziativa popolare di <strong>Voto LibEguale</strong>. Chiedono la preferenza vera, da 250 a 500 firme per presentare una lista e nessuna esenzione per i partiti gi&agrave; in Parlamento (Voto LibEguale: tre leggi da firmare).</p>
'''

BODY_SITO_APE = r'''<style>.pa-box{background:#fff8ee;border:2px solid #ffd580;border-radius:16px;padding:24px 28px;margin:28px 0}.pa-box h3{font-family:montserrat,sans-serif;color:#9c5b00;font-size:1em;font-weight:800;text-transform:uppercase;letter-spacing:.5px;margin:0 0 10px}.pa-cta{display:block;max-width:420px;margin:30px auto;text-align:center;background:#8a4e00;color:#fff;font-family:montserrat,sans-serif;font-weight:700;padding:16px 22px;border-radius:12px;text-decoration:none}.pa-cta:hover{background:#6e3e00}</style>
<p class="pa-lead">Da oggi il Progetto APE &ndash; Assemblea Popolare Ecumenica &ndash; ha una casa sua: <a href="https://www.assembleapopolareecumenica.it/"><strong>www.assembleapopolareecumenica.it</strong></a>.</p>

<p>L&rsquo;APE &egrave; la proposta ideata da <strong>Angelo Nicotra</strong>, presidente di Partecipazione Attiva: un canale permanente attraverso cui i cittadini, sorteggiati e alla pari, possono obbligare le istituzioni ad ascoltare e a rispondere. Il nostro movimento l&rsquo;ha fatta propria e la porta avanti. Ma da oggi la proposta ha un indirizzo che non &egrave; il nostro, ed &egrave; una scelta voluta.</p>

<h2>Perch&eacute; un sito a parte</h2>

<p><strong>&laquo;Ecumenica&raquo; vuol dire aperta a tutti, senza distinzioni.</strong> L&rsquo;APE non &egrave; un partito e non appartiene a un partito. Chiede a ogni cittadino di partecipare con lo stesso peso degli altri. Un&rsquo;idea cos&igrave; non pu&ograve; abitare sotto il simbolo di uno solo, nemmeno sotto il nostro.</p>

<p>Per questo il sito nuovo non porta i nostri colori n&eacute; il nostro marchio. &Egrave; uno spazio neutro, dove chiunque pu&ograve; riconoscersi: <strong>un&rsquo;unione d&rsquo;intenti, non di simboli, bandiere o ideologie</strong>. Chi aderisce alla Rete APE entra alla pari, che sia un singolo cittadino, un comitato, un&rsquo;associazione, un movimento o un partito. Conta quello che si vuole ottenere insieme, non da dove si arriva.</p>

<div class="pa-box">
<h3>Cosa cambia, e cosa no</h3>
<ul>
<li><strong>Cambia la casa:</strong> la proposta, i documenti e la Rete APE hanno ora un sito tutto loro.</li>
<li><strong>Non cambia l&rsquo;impegno:</strong> Partecipazione Attiva resta tra i promotori della Rete APE e continuer&agrave; a parlarne anche qui.</li>
<li><strong>Non cambiano i contenuti:</strong> i testi sono gli stessi, aggiornati insieme sui due siti.</li>
</ul>
</div>

<h2>Cosa si trova sul sito</h2>

<ul>
<li>la proposta spiegata per intero, con il video di PensAttivo;</li>
<li>la sintesi pubblica del volume e il documento integrale, da scaricare;</li>
<li>la <strong>Rete APE</strong>, con il modulo per aderire online: gratuito, alla pari, con una conferma via email;</li>
<li>un indirizzo di contatto dedicato: <a href="mailto:info@assembleapopolareecumenica.it">info@assembleapopolareecumenica.it</a>.</li>
</ul>

<a class="pa-cta" href="https://www.assembleapopolareecumenica.it/">Visita il sito dell&rsquo;APE</a>

<p>Chi vuole aderire pu&ograve; farlo anche da qui, dalla pagina della <a href="rete-ape.html">Rete APE</a>: il modulo &egrave; lo stesso.</p>
'''

BODY_LEGGE_FIRMATA = r'''<style>.pa-cta{display:block;max-width:420px;margin:30px auto;text-align:center;background:#8a4e00;color:#fff;font-family:montserrat,sans-serif;font-weight:700;padding:16px 22px;border-radius:12px;text-decoration:none}.pa-cta:hover{background:#6e3e00}.pa-fig figcaption{font-family:montserrat,sans-serif;font-size:.8em;color:#9c5b00;margin-top:10px;text-align:center}</style>
<figure class="pa-fig" style="margin:0 0 30px"><img src="images/ape-dopo-il-voto-infografica.webp" alt="Infografica APE «Ma dopo il voto? La democrazia continua con la partecipazione dei cittadini»: una mano mette la scheda nell'urna davanti a Montecitorio; i sei passaggi della proposta: proporre, esaminare, formulare una direttiva, ottenere una risposta, verificare, attivare ulteriori strumenti." loading="lazy" width="1672" height="941" style="width:100%;height:auto;border-radius:14px;box-shadow:0 6px 20px rgba(0,0,0,.12)"><figcaption>Infografica a cura dell’Assemblea Popolare Ecumenica. Illustrazione generata con l’intelligenza artificiale.</figcaption></figure>

<p>La nuova legge stabilisce come eleggere il Parlamento. Resta aperta una questione fondamentale: come possono i cittadini incidere sulle decisioni pubbliche dopo aver votato? È qui che si inserisce la proposta dell’Assemblea Popolare Ecumenica (APE).</p>

<p>Giovedì 8 ottobre 2026 la Camera ha approvato in via definitiva la nuova legge elettorale, che i giornali chiamano «Stabilicum» (per i critici, «Melonellum»). Il giorno dopo, 9 ottobre, in serata, il presidente della Repubblica Sergio Mattarella l’ha promulgata, senza rinviarla alle Camere e senza una lettera di osservazioni. L’iter parlamentare è concluso; per l’entrata in vigore occorre ancora la pubblicazione in Gazzetta Ufficiale. La riforma sostituirà il sistema elettorale attuale (il Rosatellum) con nuove regole per l’elezione di Camera e Senato.</p>

<p>La legge introduce un sistema proporzionale con un premio di maggioranza per la coalizione che raggiunge il 42% dei voti (la soglia, nel corso dell’esame, è stata alzata dal 40%), capilista bloccati e fino a tre preferenze con obbligo di alternanza di genere. Prevede inoltre che le coalizioni indichino prima del voto il candidato alla Presidenza del Consiglio, con la precisazione che restano «salve» le prerogative del Presidente della Repubblica. La maggioranza sostiene che il nuovo sistema favorisca la stabilità dei governi. Le opposizioni, e diversi giuristi, lo giudicano incostituzionale su alcuni punti e preparano ricorsi in una trentina di distretti di Corte d’appello, per portare la questione alla Corte costituzionale: tra i punti contestati ci sono il premio di maggioranza al Senato assegnato su base nazionale, la mancanza di alternanza di genere tra i capilista bloccati e le firme richieste per presentare le liste: alcune migliaia per collegio (6mila secondo i giornali), da cui sono esentati i partiti già rappresentati in Parlamento. Non tutti i commentatori ritengono probabile una bocciatura: alcuni si aspettano che la Consulta, se interverrà, corregga la legge con una pronuncia direttamente applicabile, senza annullarla. Secondo le previsioni riportate dai giornali, la decisione della Corte potrebbe arrivare entro febbraio, ma i tempi non sono certi. Anche la data delle elezioni è aperta: i giornali parlano di primavera 2027 oppure di fine legislatura, in autunno.</p>

<p>Il confronto su queste regole è importante. Ma c’è una domanda che rimane, qualunque sia la valutazione della riforma e qualunque forza politica vinca le prossime elezioni.</p>

<p>Che cosa può fare un cittadino quando, dopo il voto, una questione che riguarda la sua comunità non trova risposta?</p>

<h2>Il voto è indispensabile. Ma non risolve tutto.</h2>

<p>Con le elezioni scegliamo i nostri rappresentanti e affidiamo loro il compito di assumere decisioni, governare e legiferare. È una funzione essenziale della democrazia rappresentativa.</p>

<p>Tuttavia, tra un’elezione e la successiva, emergono problemi nuovi, proposte trascurate, servizi che non funzionano e decisioni sulle quali i cittadini vorrebbero poter intervenire in modo più concreto.</p>

<p>Una persona può scrivere al proprio Comune, partecipare a un incontro pubblico, firmare una petizione o rivolgersi a un rappresentante eletto. Sono strumenti utili, ma non garantiscono, di per sé, un percorso istituzionale stabile nel quale una proposta dei cittadini venga esaminata e riceva una risposta pubblica, motivata e verificabile.</p>

<p>Il punto non è pretendere che ogni richiesta venga accolta. Nessuna democrazia può promettere questo: le risorse sono limitate, gli interessi possono essere diversi e le decisioni devono rispettare la legge e i diritti di tutti.</p>

<p>Il punto è un altro: una proposta ragionevole può essere respinta, ma dovrebbe essere possibile conoscere le ragioni della decisione e verificare che la questione sia stata realmente esaminata.</p>

<h2>La stabilità di un governo non è la stessa cosa della partecipazione</h2>

<p>Una legge elettorale può cercare di rendere più chiaro il risultato delle urne e di favorire la formazione di una maggioranza. È una questione istituzionale distinta da quella della partecipazione dei cittadini.</p>

<p>Anche un governo che durasse per l’intera legislatura dovrebbe affrontare il problema del rapporto con la popolazione. E anche un Parlamento composto in modo proporzionale dovrebbe trovare strumenti per ascoltare, valutare e discutere le proposte che arrivano dalla società.</p>

<p>La stabilità riguarda la capacità delle istituzioni di governare nel tempo. La partecipazione riguarda anche la possibilità dei cittadini di contribuire alle scelte pubbliche nel tempo.</p>

<p>Sono due esigenze diverse. Una non sostituisce l’altra.</p>

<p>Per questo il dibattito sulla legge elettorale può essere l’occasione per porre una domanda più ampia: vogliamo limitarci a scegliere chi decide, oppure vogliamo anche costruire procedure attraverso le quali continuare a partecipare alle decisioni?</p>

<h2>APE: una proposta per intervenire anche dopo il voto</h2>

<p>L’Assemblea Popolare Ecumenica nasce attorno a questa seconda domanda. APE non è un partito, non presenta candidati e non si propone di sostituire il Parlamento o gli enti locali.</p>

<p>La sua proposta è una riforma costituzionale che introduce un percorso istituzionale permanente di partecipazione, attraverso assemblee di cittadini selezionati mediante sorteggio, ai diversi livelli territoriali.</p>

<p>L’obiettivo è trasformare la partecipazione da semplice manifestazione di una richiesta in un procedimento riconoscibile, con passaggi e responsabilità definiti.</p>

<p>In sintesi, il percorso proposto prevede:</p>

<ol><li><strong>Proporre</strong>: i cittadini portano all’attenzione dell’assemblea una questione di interesse pubblico.</li><li><strong>Esaminare</strong>: la proposta viene discussa, approfondita e valutata.</li><li><strong>Formulare una direttiva</strong>: l’assemblea elabora un’indicazione rivolta alle istituzioni competenti.</li><li><strong>Ottenere una risposta</strong>: l’istituzione interessata è chiamata ad attuare la direttiva oppure a respingerla con una decisione e una motivazione pubbliche, secondo le procedure previste dalla riforma.</li><li><strong>Verificare</strong>: diventa possibile controllare che cosa è stato deciso e che cosa è stato fatto.</li><li><strong>Attivare ulteriori strumenti</strong>: in caso di mancata risposta entro i termini previsti dalla proposta, è contemplato un possibile percorso verso un referendum propositivo.</li></ol>

<p>Questi sono gli elementi essenziali del modello proposto da APE. Per diventare diritto vigente, la riforma dovrebbe naturalmente seguire il procedimento costituzionale previsto per la sua approvazione.</p>

<h2>Non un’altra promessa: una procedura da discutere</h2>

<p>Una proposta di riforma istituzionale deve essere giudicata anche per le sue difficoltà concrete.</p>

<p>Come si scelgono i cittadini sorteggiati? Come si garantiscono informazioni attendibili e un confronto tra posizioni differenti? Come si evitano pressioni organizzate? Quali materie possono essere sottoposte alla procedura? Come si tutelano i diritti fondamentali e le competenze degli organi eletti?</p>

<p>Sono domande necessarie, non obiezioni da mettere a tacere. Una partecipazione credibile deve prevedere regole trasparenti, garanzie, limiti e controlli. Deve inoltre rispettare la responsabilità degli eletti, che non viene cancellata dal coinvolgimento dei cittadini.</p>

<p>È su questi aspetti che una proposta come APE deve essere conosciuta, esaminata e discussa pubblicamente.</p>

<h2>La domanda da cui ripartire</h2>

<p>La firma della nuova legge elettorale chiude una fase del confronto politico: quella sulle regole con cui saranno eletti i prossimi parlamentari. Non chiude, però, la discussione sul rapporto tra cittadini e istituzioni.</p>

<p>Alle prossime elezioni gli italiani saranno chiamati a scegliere i propri rappresentanti secondo le nuove regole, una volta entrate in vigore. Ma il giorno dopo il voto torneranno le questioni concrete dei territori, dei servizi, del lavoro, dell’ambiente e delle decisioni che incidono sulla vita quotidiana.</p>

<p>Chi le porterà nelle istituzioni? Come saranno esaminate? Quale risposta potranno ricevere i cittadini? E come potranno verificare gli esiti?</p>

<p>Non basta porre queste domande: occorre discutere strumenti capaci di dare loro una risposta istituzionale.</p>

<p>È questa la ragione per cui APE ritiene necessario aprire un confronto sulla partecipazione permanente. Non perché una parte politica debba essere sostituita da un’altra, ma perché la democrazia può essere discussa e migliorata anche nel rapporto quotidiano tra cittadini e istituzioni.</p>

<p>Il voto sceglie chi decide. La partecipazione permette ai cittadini di continuare a farsi ascoltare da chi è stato scelto.</p>

<p>La questione, quindi, non è soltanto quale legge elettorale avremo. È anche quale spazio vogliamo riconoscere ai cittadini tra un’elezione e l’altra.</p>

<p>APE invita a conoscere la proposta, verificarne le regole e discuterne apertamente. Perché la partecipazione democratica non dovrebbe cominciare e finire nel giorno in cui si vota.</p>

<a class="pa-cta" href="rete-ape.html">Scopri la Rete APE</a>

<p>Per approfondire la proposta o parlarne con altri: la <a href="rete-ape.html">Rete APE</a> ha una chat WhatsApp aperta a chi sostiene il progetto (<a href="https://chat.whatsapp.com/Kglv6h9DNnV5L3INuDhs7t" rel="noopener" target="_blank">entra qui</a>). Attenzione: il tuo numero di telefono sarà visibile agli altri partecipanti e l'ingresso viene approvato dagli amministratori.</p>
'''

BODY_CHI_CONTROLLA = r'''<style>.pa-fig figcaption{font-family:montserrat,sans-serif;font-size:.8em;color:#9c5b00;margin-top:10px;text-align:center}.pa-fonti{font-family:montserrat,sans-serif;font-size:.84em;color:#555;line-height:1.6}</style>
<figure class="pa-fig" style="margin:0 0 30px"><img src="images/legge-elettorale-chi-controlla-il-potere.webp" alt="Illustrazione: cinque cittadini visti di spalle davanti a un palazzo istituzionale al tramonto, accanto a un'urna in cui una mano inserisce la scheda. Il titolo dice «Il voto è l'inizio. Poi serve verificare: stessi criteri per tutti». A destra le sei funzioni dell'Osservatorio civico degli impegni pubblici: registrare, collegare alle fonti, seguire, indicare lo stato, dare spazio alle spiegazioni, correggere in pubblico." loading="lazy" width="2000" height="1125" style="width:100%;height:auto;border-radius:14px;box-shadow:0 6px 20px rgba(0,0,0,.12)"><figcaption>Illustrazione a cura dell’Assemblea Popolare Ecumenica. Generata con l’intelligenza artificiale.</figcaption></figure>

<p>La legge elettorale è importante. Stabilisce come si trasformano i voti in seggi, come vengono scelti i rappresentanti e quali maggioranze possono governare. Ma c’è una domanda che viene prima di ogni riforma e resta dopo ogni elezione: una volta scelti i rappresentanti, chi controlla che rispettino gli impegni presi con i cittadini?</p>

<p>Il problema della democrazia non si esaurisce nella cabina elettorale. Comincia anche il giorno dopo, quando i programmi diventano decisioni, le promesse devono tradursi in provvedimenti e chi è stato eletto esercita il potere.</p>

<p>Per questo una buona legge elettorale è necessaria, ma non basta. Senza cittadini capaci di verificare, confrontare e chiedere conto delle decisioni pubbliche, anche le regole elettorali migliori rischiano di lasciare un vuoto tra il voto e il controllo democratico.</p>

<h2>Il mandato dei cittadini non è una delega in bianco</h2>

<p>In Italia la Costituzione stabilisce, all’articolo 67, che ogni parlamentare rappresenta la Nazione ed esercita le proprie funzioni senza vincolo di mandato.</p>

<p>È una garanzia importante: un parlamentare non è un semplice esecutore degli ordini del partito, né può essere giuridicamente costretto a votare sempre secondo le indicazioni ricevute. Deve poter valutare le decisioni e assumersi la responsabilità delle proprie scelte.</p>

<p>Questo non significa, però, che i partiti non possano darsi regole, elaborare programmi o chiedere coerenza ai propri eletti. I partiti sono strumenti essenziali della partecipazione politica. La disciplina di gruppo può rendere possibile l’attuazione di un programma sottoposto agli elettori.</p>

<p>La questione nasce quando la disciplina diventa un mezzo per impedire ogni dissenso, quando il confronto interno viene sostituito dall’obbedienza o quando le decisioni dei rappresentanti non vengono più spiegate ai cittadini.</p>

<p>La libertà del parlamentare non deve diventare un alibi per sottrarsi alla responsabilità politica. Ma la coerenza con un programma non può trasformarsi nella rinuncia a pensare e valutare autonomamente.</p>

<p>Il punto di equilibrio è questo: libertà di mandato, trasparenza delle decisioni e responsabilità pubblica.</p>

<p class="pa-fonti">Fonte: <a href="https://www.senato.it/istituzione/la-costituzione/parte-ii/titolo-i/sezione-i/articolo-67" target="_blank" rel="noopener nofollow">Costituzione italiana, articolo 67 – Senato della Repubblica</a>.</p>

<h2>Quando il dissenso diventa un problema per il partito</h2>

<p>La storia parlamentare italiana offre diversi esempi delle tensioni tra autonomia dei rappresentanti e disciplina politica.</p>

<p>Nel 2010, durante il conflitto interno al Popolo della Libertà, Gianfranco Fini e i suoi sostenitori entrarono in rotta di collisione con la leadership del partito. Nel 2014, il senatore del Partito Democratico Corradino Mineo fu sostituito nella commissione Affari costituzionali del Senato nel corso del confronto sulle riforme istituzionali. Nel 2015, durante l’iter dell’Italicum, il Partito Democratico sostituì alcuni componenti dissenzienti nelle commissioni parlamentari.</p>

<p>Sono vicende differenti per contesto, responsabilità e conseguenze. Non vanno sovrapposte né usate per attribuire automaticamente torti o ragioni a una parte politica. Mostrano però un problema ricorrente: quanto spazio resta al dissenso quando un partito considera indispensabile approvare una decisione?</p>

<p>Un partito ha il diritto di cercare una linea comune e di chiedere ai propri rappresentanti di rispettarla. Ma i cittadini hanno altrettanto diritto di conoscere le ragioni di una sostituzione, di un voto contrario o di un cambiamento di posizione.</p>

<p>Se la discussione viene ridotta a un conflitto tra fedeltà e tradimento, il merito delle decisioni rischia di scomparire. E quando il merito scompare, il controllo democratico diventa più difficile.</p>

<p class="pa-fonti">Fonti:</p>
<ul class="pa-fonti">
<li><a href="https://www.repubblica.it/politica/2014/06/11/news/pd_mineo_escluso_da_commissione_affari_costituzionali-88708545/" target="_blank" rel="noopener nofollow">La Repubblica, Corradino Mineo escluso dalla Commissione Affari costituzionali, 11 giugno 2014</a></li>
<li><a href="https://www.ansa.it/sito/notizie/politica/2015/04/22/italicumaventino-opposizioni.-ma-renziavanti-su-tutto_2689f661-35ff-4430-9b71-1538fb4038da.html" target="_blank" rel="noopener nofollow">ANSA, Italicum e protesta delle opposizioni, 22 aprile 2015</a></li>
</ul>

<h2>Cambiare gruppo parlamentare: un diritto, ma anche una responsabilità</h2>

<p>Un’altra questione riguarda il passaggio dei parlamentari da un gruppo all’altro.</p>

<p>Secondo l’analisi di Openpolis, nella XVII legislatura, dal 2013 al 2018, si registrarono 569 cambi di gruppo che coinvolsero 348 parlamentari.</p>

<p>Il dato non dimostra, da solo, che ogni cambio fosse ingiustificato. Possono esistere divergenze politiche reali, scissioni, cambiamenti di linea e conflitti di coscienza. L’articolo 67 tutela proprio l’autonomia dei parlamentari.</p>

<p>Ma il numero pone una domanda legittima: quanto è rimasto riconoscibile, durante la legislatura, il rapporto tra il voto espresso dai cittadini e le scelte compiute dai loro rappresentanti?</p>

<p>Chi cambia gruppo non perde automaticamente la legittimità del proprio mandato. Ha però una responsabilità politica: spiegare pubblicamente perché lo fa, quali divergenze sono intervenute e in che modo la nuova posizione si rapporta agli impegni assunti davanti agli elettori.</p>

<p>La stessa regola deve valere per tutti, indipendentemente dal partito coinvolto. Non basta denunciare il trasformismo quando riguarda gli avversari e giustificare ogni scelta quando riguarda i propri.</p>

<p class="pa-fonti">Fonte: <a href="https://www.openpolis.it/esercizi/i-cambi-di-gruppo/" target="_blank" rel="noopener nofollow">Openpolis, I cambi di gruppo</a>.</p>

<h2>Le penali contro il dissenso risolvono il problema?</h2>

<p>Nel Movimento 5 Stelle, soprattutto nelle prime fasi della sua esperienza parlamentare, la richiesta di rispettare gli impegni e le regole interne assunse forme particolarmente rigide.</p>

<p>Nel 2018, il codice etico previsto per i candidati alle elezioni politiche contemplava, in determinate circostanze, una penale di 100.000 euro per chi avesse violato gli impegni indicati dal codice. Non si trattava di una regola universale applicabile indistintamente a ogni parlamentare, ma di una previsione legata a quello specifico codice e ai suoi destinatari.</p>

<p>Nel giugno 2022, Open riferì che la penale da 100.000 euro non era mai stata applicata, neppure dopo la scissione legata a Luigi Di Maio. La questione va inoltre distinta dai meccanismi interni relativi alla restituzione di una parte degli emolumenti: erano strumenti differenti, con presupposti diversi.</p>

<p>Al di là delle singole vicende, il problema è evidente. Si può chiedere a un candidato di assumere impegni politici e di rispettare regole organizzative. Ma quando una sanzione economica viene collegata al comportamento parlamentare, occorre interrogarsi sulla sua compatibilità con la libertà del mandato e sulla possibilità che diventi uno strumento di pressione.</p>

<p>La questione è stata oggetto di analisi giuridiche anche in rapporto all’articolo 67 della Costituzione. Non è corretto trasformare ogni controversia in una sentenza definitiva sull’illegittimità di qualsiasi regola interna; è invece necessario distinguere gli impegni politici, le obbligazioni contrattuali e i limiti costituzionali.</p>

<p>Una cosa, però, dovrebbe essere chiara: la coerenza politica si giudica soprattutto davanti ai cittadini, attraverso le scelte e le spiegazioni pubbliche, non soltanto attraverso una sanzione economica.</p>

<p class="pa-fonti">Fonti:</p>
<ul class="pa-fonti">
<li><a href="https://www.open.online/2022/06/23/scissione-m5s-di-maio-multa/" target="_blank" rel="noopener nofollow">Open, 23 giugno 2022, sulla penale da 100.000 euro e la scissione del Movimento 5 Stelle</a></li>
<li><a href="https://www.forumcostituzionale.it/wordpress/wp-content/uploads/2018/06/gianfrancesco.pdf" target="_blank" rel="noopener nofollow">Forum di Quaderni costituzionali, contributo sulla penale e l’articolo 67 della Costituzione</a></li>
</ul>

<h2>Il caso Draghi: quando la decisione degli iscritti incontra il Parlamento</h2>

<p>Nel febbraio 2021, il Movimento 5 Stelle sottopose agli iscritti sulla piattaforma Rousseau la domanda relativa alla partecipazione a un governo guidato da Mario Draghi.</p>

<p>I voti favorevoli furono 44.177, quelli contrari 30.360, per un totale di 74.537 votanti. La partecipazione corrispose a circa il 62% dei circa 119.500 aventi diritto. Il 59,3% favorevole, spesso citato nelle cronache, era quindi la percentuale calcolata sui votanti, non sull’intera platea degli aventi diritto.</p>

<p>Il 17 febbraio, durante il voto di fiducia al Senato, 15 senatori del Movimento 5 Stelle votarono contro. Il giorno successivo furono annunciate le espulsioni.</p>

<p>È una vicenda che mette in evidenza un conflitto difficile: da un lato, la volontà della maggioranza degli iscritti; dall’altro, l’autonomia costituzionale dei parlamentari e la loro responsabilità personale nel voto.</p>

<p>La consultazione aveva espresso un orientamento politico degli iscritti. Non poteva cancellare, sul piano costituzionale, la libertà del mandato parlamentare. Allo stesso tempo, chi aveva votato contro una decisione sostenuta dalla maggioranza aveva il dovere politico di spiegare le proprie ragioni, così come il gruppo aveva il dovere di chiarire le ragioni delle sanzioni adottate.</p>

<p>Nel dicembre 2021, il Consiglio di garanzia del Senato accolse i ricorsi di sei senatori espulsi: Barbara Lezzi, Elio Lannutti, Rosa Silvana Abate, Luisa Angrisani, Margherita Corrado e Fabio Di Micco. La vicenda riguardò anche l’assenza di un adeguato procedimento interno di secondo grado. Non è corretto presentarla come una decisione che avrebbe vietato in assoluto qualsiasi espulsione da un gruppo: il caso riguardava specifiche contestazioni e specifiche procedure.</p>

<p>La lezione non è che una maggioranza non possa prendere decisioni, né che ogni dissenso sia necessariamente giusto. È che le regole interne devono essere chiare, le procedure devono consentire un ricorso effettivo e nessuna maggioranza politica può cancellare le garanzie costituzionali.</p>

<p class="pa-fonti">Fonte: <a href="https://www.ilfattoquotidiano.it/2021/12/23/m5s-il-consiglio-di-garanzia-del-senato-reintegra-nel-gruppo-6-senatori-anti-draghi-lex-ministra-lezzi-continuero-a-dire-no-alla-fiducia/6435500/" target="_blank" rel="noopener nofollow">Il Fatto Quotidiano, 23 dicembre 2021, il reintegro dei sei senatori</a>.</p>

<h2>Preferenze o liste bloccate: la scelta non elimina il problema</h2>

<p>Quando si discute di legge elettorale, una delle questioni centrali è come vengono scelti gli eletti.</p>

<p>Con le liste bloccate, l’ordine dei candidati è stabilito dal partito. Questo può rafforzare il controllo delle segreterie sulla selezione del personale politico e ridurre la possibilità per gli elettori di scegliere direttamente la persona da eleggere.</p>

<p>Con le preferenze, invece, gli elettori possono indicare il candidato prescelto all’interno della lista. È una possibilità importante, ma non una garanzia automatica di maggiore democrazia.</p>

<p>Le campagne personali possono richiedere risorse economiche significative. In alcuni contesti, reti di potere locale, clientele e scambi di favore possono condizionare la competizione. Il rischio di compravendita del voto non scompare semplicemente perché l’elettore può scrivere un nome sulla scheda.</p>

<p>Non esiste, dunque, un meccanismo elettorale capace di risolvere da solo ogni problema. La scelta delle candidature, la trasparenza dei finanziamenti, la qualità dell’informazione, le regole sui conflitti d’interesse e il controllo dell’operato degli eletti contano quanto il modo in cui vengono assegnati i seggi.</p>

<p>La domanda non dovrebbe essere soltanto: «Chi decide i nomi sulla scheda?». Dovrebbe essere anche: «Come possiamo verificare, durante tutta la legislatura, ciò che fanno le persone che abbiamo contribuito a eleggere?».</p>

<h2>Il voto segreto e il limite delle accuse senza prove</h2>

<p>Il problema della responsabilità politica emerge anche quando un voto parlamentare produce un risultato inatteso.</p>

<p>Nell’aprile 2013, durante l’elezione del Presidente della Repubblica, Romano Prodi ottenne 395 voti al quarto scrutinio, un risultato inferiore alle attese di chi lo aveva sostenuto. La vicenda fu accompagnata da accuse e ricostruzioni sui cosiddetti “franchi tiratori”.</p>

<p>Ma il voto era segreto. Non è quindi possibile identificare con certezza tutti coloro che votarono diversamente dalle indicazioni del proprio schieramento. Il numero di 101, spesso richiamato nelle ricostruzioni giornalistiche, non deve essere presentato come un conteggio certo e verificato dei responsabili.</p>

<p>Questo episodio ricorda un principio essenziale: criticare una decisione è legittimo; attribuire responsabilità personali richiede prove. La trasparenza non consiste nel sostituire i fatti con sospetti, ma nel rendere distinguibili i fatti accertati, le ipotesi e le interpretazioni.</p>

<p class="pa-fonti">Fonte: <a href="https://www.ansa.it/ansamed/it/notizie/stati/italia/2013/04/19/Quirinale-senza-esito-anche-4-voto_8582344.html" target="_blank" rel="noopener nofollow">ANSAmed, 19 aprile 2013, il quarto scrutinio per il Quirinale</a>.</p>

<h2>Che cosa manca dopo le elezioni?</h2>

<p>Abbiamo partiti che selezionano candidati, elezioni che assegnano seggi, gruppi parlamentari che organizzano il lavoro e istituzioni che approvano le decisioni. Tutto questo è necessario.</p>

<p>Ma manca spesso uno strumento semplice, accessibile e continuativo che permetta ai cittadini di seguire il percorso che va dalle promesse alle decisioni effettive.</p>

<p>Un programma elettorale può contenere decine o centinaia di impegni. Durante la legislatura, alcuni vengono attuati, altri modificati, altri abbandonati e altri ancora diventano impossibili per ragioni sopravvenute. Per capire che cosa è accaduto non basta una dichiarazione del partito, un post sui social o un titolo di giornale.</p>

<p>Servono documenti, date, atti parlamentari, provvedimenti approvati e spiegazioni verificabili. Occorre distinguere ciò che è stato promesso da ciò che è stato fatto, ciò che è stato proposto da ciò che è stato approvato, ciò che dipende direttamente da un governo da ciò che richiede decisioni di altri soggetti.</p>

<p>E soprattutto, lo stesso metodo deve essere applicato a tutti.</p>

<p>Non soltanto al partito che non ci piace. Non soltanto all’amministrazione avversaria. Non soltanto quando emerge uno scandalo.</p>

<p>Il controllo democratico è credibile soltanto se non cambia criterio a seconda di chi esercita il potere.</p>

<h2>La proposta APE: un Osservatorio civico degli impegni pubblici</h2>

<p>È da questa esigenza che nasce la proposta di un Osservatorio civico degli impegni pubblici, un possibile strumento promosso dall’Assemblea Popolare Ecumenica.</p>

<p>Non un nuovo partito, non una classifica costruita per favorire una parte e nemmeno un tribunale parallelo. Un metodo di lavoro accessibile ai cittadini per verificare, con fonti pubbliche, il rapporto tra impegni dichiarati e decisioni effettive.</p>

<p>L’Osservatorio dovrebbe:</p>

<ul>
<li><strong>Registrare</strong> gli impegni pubblici, indicando chi li ha assunti, quando e con quali parole.</li>
<li><strong>Collegare</strong> ogni impegno alle fonti originali, come programmi elettorali, atti parlamentari, leggi, delibere e documenti istituzionali.</li>
<li><strong>Seguire</strong> l’evoluzione delle decisioni, distinguendo gli annunci dalle proposte, le proposte dagli atti approvati e gli atti approvati dalla loro concreta attuazione.</li>
<li><strong>Indicare lo stato di avanzamento</strong>, spiegando che cosa risulta realizzato, che cosa è ancora in corso, che cosa è stato modificato e che cosa non è stato attuato.</li>
<li><strong>Dare spazio alle spiegazioni</strong>, comprese le ragioni addotte per un cambiamento di posizione o per il mancato raggiungimento di un obiettivo.</li>
<li><strong>Correggere pubblicamente gli errori</strong>, mantenendo un metodo verificabile e consentendo a chiunque di controllare le fonti.</li>
</ul>

<p>Non sarebbe un servizio già esistente da dare per operativo: è una proposta da costruire, con criteri pubblici, verifiche documentali e risorse adeguate.</p>

<p>Il suo valore non starebbe nel proclamare chi ha ragione, ma nel mettere i cittadini nelle condizioni di giudicare autonomamente.</p>

<p>Un impegno non mantenuto non dimostra automaticamente malafede. Può essere cambiato il contesto, può essere mancata una maggioranza, può essere intervenuto un ostacolo reale. Ma ogni cambiamento dovrebbe poter essere ricostruito e spiegato. Allo stesso modo, un annuncio non dovrebbe essere presentato come un risultato già ottenuto.</p>

<p>È così che si passa dalla propaganda alla verifica.</p>

<h2>APE non serve a sostituire i cittadini, ma a renderli più liberi</h2>

<p>La partecipazione non può limitarsi a scegliere ogni pochi anni chi governerà. Non significa neppure che i cittadini debbano occuparsi di ogni atto amministrativo o trasformarsi in esperti di diritto parlamentare.</p>

<p>Significa poter accedere a informazioni comprensibili e verificabili, confrontare gli impegni con i risultati e porre domande precise a chi esercita responsabilità pubbliche.</p>

<p>Significa anche riconoscere i risultati positivi, quando ci sono, senza negare i problemi; criticare gli errori senza inventare colpe; valutare le decisioni senza trasformare ogni confronto in uno scontro tra tifoserie.</p>

<p>La democrazia non si rafforza chiedendo ai cittadini di fidarsi sempre. Si rafforza creando le condizioni perché possano controllare.</p>

<p>Una legge elettorale può migliorare la rappresentanza, rendere più chiara la scelta degli eletti e favorire maggioranze più stabili. Ma non può garantire, da sola, che le promesse vengano mantenute, che le decisioni siano trasparenti o che il dissenso venga trattato correttamente.</p>

<p>Per questo la discussione sulla legge elettorale deve accompagnarsi a una domanda più ampia: quali strumenti hanno i cittadini per seguire il potere dopo averlo affidato ai propri rappresentanti?</p>

<p>È qui che la proposta APE trova il suo significato. Non nell’indicare un nuovo gruppo da sostenere contro gli altri, ma nel promuovere un metodo comune di verifica, valido per tutti e fondato su fatti documentabili.</p>

<p><strong>APE diventa necessaria non perché ogni legge elettorale sia inevitabilmente sbagliata, ma perché nessuna legge elettorale può sostituire una cittadinanza attiva.</strong></p>

<p>Il voto è un momento fondamentale della democrazia. Ma la democrazia non finisce quando si chiudono le urne: continua ogni volta che un cittadino può sapere che cosa è stato deciso, verificare che cosa è stato fatto e chiedere conto delle responsabilità.</p>

<p>La domanda finale, allora, non è soltanto chi scegliamo. È come continuiamo a controllare, insieme, chi abbiamo scelto.</p>

<p><em>Assemblea Popolare Ecumenica (APE) — Partecipare, verificare, chiedere conto.</em></p>

<a class="pa-cta" href="rete-ape.html" style="display:block;max-width:420px;margin:30px auto;text-align:center;background:#8a4e00;color:#fff;font-family:montserrat,sans-serif;font-weight:700;padding:16px 22px;border-radius:12px;text-decoration:none">Scopri la Rete APE</a>
'''

BODY_POPOLO_SOVRANO = r'''<p><strong>«Non è che possiamo fare una politica solamente per le categorie privilegiate.»</strong> Antonio Cristiano parla da <strong>Piazza Cavour, a Napoli</strong>, davanti a uno spazio che doveva diventare un parco giochi gratuito. Cinque minuti, un solo ragionamento: chi vive nei quartieri si sente ascoltato da chi decide?</p>

<h2>&#127916; Il video</h2>
<div style="max-width:420px;margin:0 auto 26px"><video controls preload="metadata" playsinline poster="images/popolo-sovrano-antonio-poster.webp" style="width:100%;display:block;border-radius:14px;box-shadow:0 8px 26px rgba(0,0,0,.18);background:#000"><source src="video/popolo-sovrano-antonio-cristiano.mp4" type="video/mp4">Il tuo browser non supporta il video.</video></div>

<h2>Che cosa dice, in cinque punti</h2>
<ol>
<li><strong>I quartieri.</strong> In una zona &laquo;pi&ugrave; chic&raquo; lo spazio sarebbe curato; in citt&agrave;, dice, c&rsquo;&egrave; &laquo;un attacco da parte delle istituzioni contro le classi meno agiate&raquo;.</li>
<li><strong>La RC Auto.</strong> Da quindici anni a Napoli costa cifre che definisce sbalorditive; racconta che molti, per difendersi, comprano auto di poco valore e le intestano ad agenzie in Polonia per poi noleggiarle.</li>
<li><strong>Lobby e sanit&agrave;.</strong> Secondo lui la politica aiuta &laquo;solo le lobby&raquo;; porta l&rsquo;esempio delle file nella sanit&agrave; pubblica e dell&rsquo;intramoenia.</li>
<li><strong>Parcheggi e paletti.</strong> Nel Rione Sanit&agrave; i vicoletti sono stretti: il Comune mette paletti che, dice, costano dai 150 ai 300 euro l&rsquo;uno, senza aver pensato a parcheggi alternativi.</li>
<li><strong>Banche.</strong> Le definisce &laquo;super tutelate&raquo; e dice che i conti correnti in Italia costano pi&ugrave; che in tutta Europa.</li>
</ol>

<p>La conclusione &egrave; un appello: proteste <strong>pacifiche, giuste, equilibrate e moderate</strong>, e una politica che faccia &laquo;una presa di coscienza&raquo;, perch&eacute; &laquo;la corda non si pu&ograve; tirare troppo&raquo; e una politica pi&ugrave; equilibrata evita &laquo;feriti, morti&raquo;. Chi &egrave; d&rsquo;accordo, chiede, scriva un commento e condivida il video.</p>

<div class="box-info"><strong>Una precisazione.</strong> Questo &egrave; il parere personale di Antonio Cristiano. Le cifre che cita (paletti, RC Auto, conti correnti) sono sue e <strong>non sono state verificate da Partecipazione Attiva</strong>.</div>

<h2>Che cosa facciamo noi</h2>
<p>Le lamentele restano lamentele finch&eacute; nessuno le mette in fila. Partecipazione Attiva mette in rete cittadini e associazioni, dal quartiere alla legge: <strong>iscriversi &egrave; gratis</strong>, e sulla <strong>Mappa</strong> ogni persona e associazione diventa visibile a chi vive vicino.</p>
<p><a class="btn-iscr" href="index.html#iscriviti" style="display:inline-block;padding:13px 28px;border-radius:50px;font-weight:700;text-decoration:none;margin:4px 8px 4px 0">Iscriviti, &egrave; gratis</a> <a href="mappa.html" style="display:inline-block;padding:13px 28px;border-radius:50px;font-weight:700;text-decoration:none;border:2px solid #c25f00;color:#9c5b00;margin:4px 0">Mettiti sulla Mappa</a></p>

<details><summary><strong>Trascrizione completa</strong></summary>
<p>Ecco qua, ci troviamo a Piazza Cavour, qua doveva essere praticamente un parco giochi e invece avete visto come stiamo combinati. Adesso se lo stesso posto non stava dove sta il Rione Sanità ma stava in un posto più chic sarebbe stato tutto bello, curato, perché là ci sono le classi privilegiate. Insomma, noi stiamo vivendo a Napoli e anche nelle altre città un momento storico dove c'è proprio un attacco da parte delle istituzioni contro le classi meno agiate e soprattutto a Napoli.</p>
<p>Facciamo per esempio un esempio. Qua dovrebbe venire un parco gioco, gratuito ovviamente, per tutti i cittadini, già tutto intorno, già ci sono le strisce blu, perché ovviamente le categorie che hanno la possibilità economica si devono fermare proprio vicino al parco e le categorie meno privilegiate devono stare indietro. Insomma, per farvi un altro esempio, da 15 anni l'RC Auto a Napoli è salita, con dei prezzi sbalorditivi.</p>
<p>Che cosa ha dovuto fare questo popolo per legittima difesa? Ha dovuto praticamente comprare le auto, ovviamente serve auto di poco valore, intestarle alle agenzie in Polonia per poi noleggiare le stesse da loro. Vedete un po' questo popolo che cosa è costretto a fare? Allora io invito proprio le istituzioni a tener conto di questo, perché le persone sono stanche, non è che possiamo fare una politica solamente per le categorie privilegiate, qua c'è una tendenza politica ad aiutare solo le lobby, lo facciamo con le guerre aiutando i fornitori di armi Lo facciamo con la sanità facendo in modo che chi non ha i soldi non si può curare nelle sanità pubbliche o che deve attendere delle file enormi ed è costretto ad andare nelle cliniche o in molti casi deve pagare l'azienda privata tipo come l'intramoenia all'interno delle strutture pubbliche pagate dai cittadini cioè mi sembra un po' esagerato questo modo di gestire una comunità, una civiltà praticamente.</p>
<p>Come si può immaginare che il popolo possa accettare tutta una serie di umiliazioni? Come è possibile? Io credo che non sia possibile. Faccio un altro esempio. Questo quartiere qua dietro, che si chiama Rione Sanità, è stato costruito quando l'auto non stava neanche nell'immaginazione. Quindi i vicoletti sono stretti. Che fa il Comune? Piazza, i paletti per non far parcheggiare e un povero Cristo che deve tornare a casa, magari ha giusto i soldi per mettere la benzina, non può neanche più parcheggiare.</p>
<p>Ma prima di mettere i paletti, che costano dai 150 ai 300 euro ogni paletto a noi comunità. Vi siete preoccupati di fare i parcheggi alternativi? No, non vi siete preoccupati. È perché giustamente le classi privilegiate hanno il loro garage, non hanno problemi. Il problema è che gira e rigira va sempre alla categoria meno agiata. E poi di cosa vogliamo parlare? delle banche che sono super tutelate: pensa che hanno fatto l'obbligo del POS all'interno dei negozi perché le società bancarie ogni trasferimento economico ci devono guadagnare.</p>
<p>Abbiamo i conti correnti che costano di più di tutta l'Europa, ma secondo voi è normale. Ora dico io, è giustissimo che esistano delle manifestazioni soprattutto per l'energia elettrica che è salita a dei prezzi esagerati, il caro benzina che rende la vita ai trasportatori impossibile, le proteste ci devono essere, ovviamente devono essere delle proteste pacifiche, giuste, equilibrate, moderate, però è anche giusto che voi politici iniziasse a fare una presa di coscienza cioè la corda non si può tirare troppo a favore solo delle classi privilegiate ok, lo dico da misero sociologo che sono perché quando uno dà troppo vantaggio alle classi agiate poi succedono le rivoluzioni e ci sono feriti, morti, cose che si possono anche evitare facendo una politica più equilibrata che dia la dovuta dignità a tutti i cittadini.</p>
<p>Se siete d'accordo a queste parole si può anche protestare facendo un semplice commento sotto e condividendo questo video. Può darsi che qualche politico inizia ad avere una presa di coscienza. Ciao.</p>
</details>
'''

BODY_RAI_VOTO_LIBERO = r'''<p><strong>Luigi Spanu</strong>, portavoce di Partecipazione Attiva, ha promosso il <strong>12 novembre 2026</strong> un incontro online sulla qualit&agrave; della nostra democrazia: un confronto fra realt&agrave; che lavorano per un servizio pubblico radiotelevisivo libero e per un voto davvero libero e uguale. Qui sotto riportiamo due testi: la <strong>nota introduttiva</strong> letta da Spanu prima di dare la parola agli ospiti e la <strong>nota post-incontro</strong> della dott.ssa <strong>Rosanna Oliva de Conciliis</strong>, relatrice dell&rsquo;evento, che ci ha chiesto di pubblicarla.</p>

<div class="box-info" style="border-left-color:#8a4e00"><strong>&#128196; Come leggere questa pagina</strong> I due testi sono riportati come ci sono stati consegnati, con le parole dei rispettivi autori. <strong>Sono le loro considerazioni:</strong> Partecipazione Attiva le pubblica e non ha verificato una per una le date e le circostanze che citano. Il testo del Regolamento europeo richiamato &egrave; consultabile su <a href="https://eur-lex.europa.eu/eli/reg/2024/1083/oj" target="_blank" rel="noopener nofollow" style="color:#9c5b00;font-weight:700">EUR-Lex &rarr;</a></div>

<h2>La nota introduttiva di Luigi Spanu</h2>
<p><em>Prima di dare la parola agli ospiti, vorrei leggervi una breve nota introduttiva.</em></p>
<p>In queste settimane, in Parlamento, si decidono due intese:</p>
<ul>
<li>la prima riguarda la <strong>riforma della RAI</strong> (CdA nominato a maggioranza politica, decadenza automatica, canone usato come leva);</li>
<li>la seconda le intese sull&rsquo;<strong>autonomia differenziata</strong> (CdM n. 192 del 14 ottobre, con Liguria, Lombardia, Piemonte e Veneto).</li>
</ul>
<p>Due riforme che sembrano distanti, ma hanno lo stesso effetto: frammentare ci&ograve; che la Costituzione vuole unitario &ndash; l&rsquo;informazione indipendente (art. 21), il servizio pubblico (art. 43), l&rsquo;unit&agrave; della Repubblica (art. 5).</p>
<p>L&rsquo;Europa ce lo ha gi&agrave; detto con chiarezza: il <strong>Regolamento 2024/1083 &ndash; European Media Freedom Act</strong> &ndash; all&rsquo;art. 5 impone che il servizio pubblico sia indipendente, stabile e sottratto alla spartizione politica. La riforma in discussione va esattamente nella direzione opposta.</p>
<p>Quindi l&rsquo;indipendenza della RAI non &egrave; un&rsquo;opinione: &egrave; un obbligo di legge europea, direttamente applicabile in Italia dall&rsquo;8 agosto 2025.</p>
<p><strong>Dall&rsquo;8 agosto 2025 la RAI &egrave; fuori legge.</strong></p>
<p>L&rsquo;art. 5 impone che i media di servizio pubblico siano:</p>
<ul>
<li><strong>editorialmente e funzionalmente indipendenti</strong>;</li>
<li>forniscano una <strong>pluralit&agrave; di informazioni in modo imparziale</strong>;</li>
<li>abbiano vertici nominati con criteri stabiliti prima, con procedure trasparenti, aperte, effettive e non discriminatorie;</li>
<li>prevedano anche <strong>risorse adeguate, sostenibili e prevedibili</strong>, per garantire la pianificazione pluriennale;</li>
<li>siano sottoposti a un monitoraggio sul rispetto dei principi dell&rsquo;art. 5, che deve essere affidato a uno o pi&ugrave; <strong>organismi indipendenti</strong>.</li>
</ul>

<h2>La nota post-incontro della dott.ssa Rosanna Oliva de Conciliis</h2>
<p>Ho partecipato con grande piacere all&rsquo;incontro online organizzato il 12 novembre da Luigi Spanu, Portavoce di Partecipazione Attiva &mdash; associazione impegnata per una politica trasparente e partecipata nel solco della Costituzione &mdash; un prezioso momento di confronto tra realt&agrave; attive per la qualit&agrave; della nostra democrazia.</p>
<p>A nome dell&rsquo;associazione <strong>Aspettare stanca</strong>, dal 2006 impegnata su questo obiettivo e forti della recente esperienza nella <strong>Rete per un voto libero e uguale</strong>, ho ribadito che un voto davvero libero e paritario non dipende solo dalla formula elettorale, ma anche dalle cosiddette &laquo;leggi di contorno&raquo; (par condicio, regole sui sondaggi, trasparenza) e soprattutto da un <strong>Servizio pubblico radiotelevisivo libero dalla propaganda di parte</strong>.</p>
<p>Nel ricordare con affetto e gratitudine la senatrice <strong>Valeria Fedeli</strong> per le norme di garanzia di genere nelle elezioni europee, ho richiamato l&rsquo;impegno comune con <strong>Donatella Martini</strong> (DonneinQuota e Gruppo per una RAI libera e democratica) per denunciare la grave paralisi che da tempo blocca la <strong>Commissione di vigilanza RAI</strong>.</p>
<p>Grazie a Luigi Spanu e a Partecipazione Attiva per aver raccolto questa proposta e aver aperto uno spazio di dialogo cos&igrave; necessario!</p>
<p><a href="https://www.facebook.com/share/p/1J9Sk47s71/" target="_blank" rel="noopener nofollow" style="color:#9c5b00;font-weight:700">La nota originale sulla pagina Facebook della dott.ssa Oliva de Conciliis &rarr;</a></p>

<h2>Che cosa facciamo noi</h2>
<p>Un servizio pubblico libero e un voto libero e uguale si difendono insieme, e da soli non si difende nulla. Partecipazione Attiva mette in rete cittadini e associazioni, dal quartiere alla legge: <strong>iscriversi &egrave; gratis</strong>, e sulla <strong>Mappa</strong> ogni persona e associazione diventa visibile a chi vive vicino.</p>
<p><a class="btn-iscr" href="index.html#iscriviti" style="display:inline-block;padding:13px 28px;border-radius:50px;font-weight:700;text-decoration:none;margin:4px 8px 4px 0">Iscriviti, &egrave; gratis</a> <a href="mappa.html" style="display:inline-block;padding:13px 28px;border-radius:50px;font-weight:700;text-decoration:none;border:2px solid #c25f00;color:#9c5b00;margin:4px 0">Mettiti sulla Mappa</a></p>
'''

BODY_ASSEMBLEA_AEA = r'''<p>Si &egrave; tenuta <strong>venerd&igrave; 13 novembre 2026 a Roma</strong>, presso la <strong>Fondazione Matteotti</strong>, la <strong>V Assemblea confederale di Autonomie e Ambiente (AeA)</strong>, sul tema <strong>&laquo;Autonomie europee: la cura degli estremismi&raquo;</strong>. Partecipazione Attiva era presente con il suo portavoce, <strong>Luigi Spanu</strong>, che ne d&agrave; conto in questa pagina.</p>

<figure class="pa-fig"><img src="images/assemblea-autonomie-ambiente-13-novembre-2026.webp" width="1600" height="900" alt="Foto di gruppo dei partecipanti alla V Assemblea confederale di Autonomie e Ambiente, Roma, Fondazione Matteotti, 13 novembre 2026" loading="lazy"><figcaption>Le delegazioni presenti alla Fondazione Matteotti, Roma, 13 novembre 2026.</figcaption></figure>

<h2>Come si &egrave; svolta</h2>
<p>Una <strong>sessione pubblica dalle 11:00 alle 14:00</strong> e una <strong>sessione pomeridiana riservata ai delegati</strong>. Tema centrale: il contrasto a nazionalismi, populismi ed estremismi attraverso le autonomie locali, la partecipazione territoriale e la cooperazione europea, con un approfondimento pomeridiano sull&rsquo;impegno per la pace.</p>
<p>Erano presenti le forze e i movimenti della rete Autonomie e Ambiente, delegazioni come <strong>Union Valdôtaine</strong> e <strong>Partecipazione Attiva</strong>, attivisti per la democrazia e realt&agrave; civiche e territoriali italiane ed europee (tra cui Valle d&rsquo;Aosta, Toscana, Romagna, Occitania, Friuli-Venezia Giulia, Veneto, Lombardia e Campania).</p>

<h2>Il video dell&rsquo;assemblea</h2>
<p>L&rsquo;intervento di Luigi Spanu &egrave; a circa <strong>2:40:00</strong> dall&rsquo;inizio della registrazione.</p>
<div style="position:relative;width:100%;aspect-ratio:16/9;margin:18px 0;border-radius:14px;overflow:hidden;box-shadow:0 6px 20px rgba(0,0,0,.12)"><iframe src="https://www.youtube-nocookie.com/embed/CrLwch_snvI?start=9600&amp;rel=0" title="V Assemblea confederale di Autonomie e Ambiente, Roma, 13 novembre 2026" width="100%" height="100%" style="position:absolute;inset:0;border:0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen loading="lazy"></iframe></div>
<p><a href="https://youtu.be/CrLwch_snvI" target="_blank" rel="noopener" style="color:#9c5b00;font-weight:700">Guarda l&rsquo;assemblea completa su YouTube &rarr;</a></p>

<h2>Le delegazioni ritratte nella foto</h2>
<p><em>Da sinistra a destra, dal basso verso l&rsquo;alto.</em></p>
<ul>
<li>Luigi Spanu (Partecipazione Attiva &ndash; Roma)</li>
<li>Thomas Agnolli (attivista del Comitato Iniziative Popolari &ndash; Veneto)</li>
<li>Lorenzo Giovenali (attivista per la democrazia &ndash; Lombardia)</li>
<li>Enrico Bocca (Lombardia Civica)</li>
<li>Alessandro Citarella (Comitato Charta di Melfi, Meridionalisti Democratici, Autonomia Napolitana)</li>
<li>Riccardo Galimberti (OraToscana, RiBella Firenze)</li>
<li>Enrico Chiapparoli (Lombardia Civica)</li>
<li>Lidia Silvia Fancello (Sardigna Pro S&rsquo;Europa)</li>
<li>Fr&eacute;d&eacute;ric Piccoli (Union Valdôtaine)</li>
<li>Mauro Vaiani (OraToscana, Civici di Prato per le autonomie)</li>
<li>Milian Racca (Liberi Elettori Piemonte)</li>
<li>Sabrina Tomasi (Sardegna chiama Sardegna &ndash; SCS)</li>
<li>Larentu Argiolas (Sardegna chiama Sardegna &ndash; SCS)</li>
<li>Roberto Visentin (Patto per l&rsquo;Autonomia)</li>
<li>Giovanni Poggiali (M.A.R. Movimento per l&rsquo;Autonomia della Romagna, Rum&acirc;gna Unida)</li>
</ul>

<h3>Delegati collegati da remoto (in ordine alfabetico)</h3>
<ul>
<li>Andrea Acquarone (autonomista della Liguria)</li>
<li>Samuele Albonetti (Rum&acirc;gna Unida)</li>
<li>Davide Cappelli (M.A.R. Movimento per l&rsquo;Autonomia della Romagna)</li>
<li>Marcantonio Farris Sotgiu (Sardigna Pro S&rsquo;Europa)</li>
<li>Diego Genta (Movement Arpitania)</li>
<li>Gino Giammarino (Comitato Charta di Melfi)</li>
<li>Andrea Isoardi (Assemblada Occitana Valadas)</li>
<li>Marco Lo Dico (Siciliani Liberi)</li>
<li>Alfonso Nobile (Siciliani Liberi)</li>
<li>Mattia Pepino (Assemblada Occitana Valadas)</li>
<li>Stefano Pesaresi (Rum&acirc;gna Unida)</li>
<li>Paolo Vinardi (Movement Arpitania)</li>
</ul>

<p>Qui il <a href="pa-assemblea-autonomie-ambiente-2026.html" style="color:#9c5b00;font-weight:700">nostro annuncio della partecipazione di PA all&rsquo;assemblea</a>.</p>

<h2>Che cosa facciamo noi</h2>
<p>Partecipazione Attiva mette in rete cittadini e associazioni, dal quartiere alla legge: <strong>iscriversi &egrave; gratis</strong>, e sulla <strong>Mappa</strong> ogni persona e associazione pu&ograve; farsi trovare.</p>
<p><a class="btn-iscr" href="index.html#iscriviti" style="display:inline-block;padding:13px 28px;border-radius:50px;font-weight:700;text-decoration:none;margin:4px 8px 4px 0">Iscriviti, &egrave; gratis</a> <a href="mappa.html" style="display:inline-block;padding:13px 28px;border-radius:50px;font-weight:700;text-decoration:none;margin:4px 0;border:2px solid #9c5b00;color:#9c5b00">Vai alla Mappa</a></p>
'''

BODY_WEBTV_INVITO = r'''<p>Tante persone si impegnano ogni giorno per il proprio territorio. Alcune lo fanno in gruppo, altre portano avanti da sole una battaglia che serve a tutti. Eppure troppo spesso chi lavora per il bene comune fatica a farsi ascoltare, e a pochi chilometri di distanza si affrontano gli stessi problemi senza conoscersi.</p>

<div style="position:relative;width:100%;aspect-ratio:16/9;margin:18px 0;border-radius:14px;overflow:hidden;box-shadow:0 6px 20px rgba(0,0,0,.12)"><iframe src="https://www.youtube-nocookie.com/embed/4tqF8N7LcR0?rel=0" title="PA Web TV: un invito a chi lavora per il bene comune" style="position:absolute;inset:0;width:100%;height:100%;border:0" loading="lazy" allow="accelerometer;autoplay;clipboard-write;encrypted-media;gyroscope;picture-in-picture" allowfullscreen></iframe></div>
<p><a href="https://youtu.be/4tqF8N7LcR0" target="_blank" rel="noopener" style="color:#9c5b00;font-weight:700">Guarda il video su YouTube &rarr;</a></p>

<h2>Perch&eacute; nasce questa iniziativa</h2>
<p>Ci sono associazioni, gruppi civici e singole persone che ogni giorno si occupano della propria comunit&agrave;: ma lo fanno spesso senza che nessuno li ascolti e senza sapere che altri, a poca distanza, stanno affrontando le stesse difficolt&agrave;. Un luogo dove raccontarsi e ascoltarsi serve a questo: a farsi conoscere, a scoprire di non essere soli e, quando c&rsquo;&egrave; un obiettivo comune, a unire le forze per far sentire la propria voce.</p>

<h2>Uno spazio come l&rsquo;agor&agrave;</h2>
<p>Per questo PA Web TV, la web TV di Partecipazione Attiva, mette a disposizione uno spazio. Pensatelo come un&rsquo;agor&agrave;, la piazza dove i cittadini dell&rsquo;antica Grecia si incontravano e prendevano la parola.</p>

<h2>Chi pu&ograve; partecipare</h2>
<p>Associazioni, gruppi civici e singole persone, anche chi porta avanti da solo una battaglia a beneficio di tutti. Siete voi a scegliere che cosa raccontare: il lavoro di ogni giorno, un progetto da far conoscere, una battaglia in corso, sul territorio o a livello nazionale. Lo spazio &egrave; apartitico e aperto a tutti.</p>

<h2>Come partecipare</h2>
<p>Scriveteci dalla sezione <a href="index.html#contatti">Contatti</a> del sito, indicando chi siete e che cosa vorreste raccontare. Ci sentiremo per concordare insieme la puntata. Dovunque siate, questo spazio &egrave; anche vostro.</p>

<p><small>Illustrazioni e voce del video sono generate con l&rsquo;intelligenza artificiale. Voce: ElevenLabs.</small></p>'''


BODY_VOTO_FUORI_SEDE = r'''<p><strong>Il diritto di voto è universale. Perché il suo esercizio deve essere condizionato?</strong></p>
<p>La nuova legge sul voto fuori sede rappresenta un passo avanti, ma lascia aperta una questione fondamentale: è il cittadino che deve adattarsi alle esigenze organizzative dello Stato o è lo Stato che deve garantire al cittadino l&rsquo;effettivo esercizio dei suoi diritti?</p>
<p>In questa pagina teniamo separate due cose: prima <strong>i fatti</strong>, cioè che cosa dice la legge, poi <strong>la posizione di Partecipazione Attiva</strong>, cioè la nostra opinione.</p>

<style>.pa-fig{margin:32px 0}.pa-yt{width:100%;max-width:760px;margin:0 auto}.pa-yt button{display:block;width:100%;padding:0;border:0;background:none;cursor:pointer;position:relative;line-height:0}.pa-yt img,.pa-yt iframe{width:100%;aspect-ratio:16/9;height:auto;display:block;border:0;border-radius:14px;box-shadow:0 6px 20px rgba(0,0,0,.12)}.pa-yt-play{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}.pa-yt-play svg{width:78px;height:78px}.pa-yt button:hover .pa-yt-play svg,.pa-yt button:focus .pa-yt-play svg{width:88px;height:88px}.pa-fig figcaption{font-family:montserrat,sans-serif;font-size:.85em;color:#9c5b00;margin-top:14px;text-align:center;font-weight:700;max-width:620px;margin-left:auto;margin-right:auto;line-height:1.5}.pa-trascr{margin:26px auto 0;max-width:760px;border:1px solid #f0e6d3;border-radius:12px;padding:12px 16px;background:#fffdf8}.pa-trascr summary{font-family:montserrat,sans-serif;font-weight:700;color:#8a4e00;cursor:pointer}.pa-trascr-testo{margin-top:12px;font-size:.95em;line-height:1.75}.pa-cta{display:block;max-width:420px;margin:30px auto;text-align:center;background:#e07b00;color:#fff;font-family:montserrat,sans-serif;font-weight:700;padding:16px 22px;border-radius:12px;text-decoration:none}.pa-cta:hover{background:#c26a00}</style>
<h2>Il video</h2>

<div class="pa-fig">
<div class="pa-yt" id="ytvoto">
<button type="button" onclick="var d=document.getElementById('ytvoto');d.innerHTML='<iframe src=\'https://www.youtube-nocookie.com/embed/IPFxYoUiNqI?autoplay=1&amp;rel=0\' title=\'Voto fuori sede: i fatti e le proposte\' frameborder=\'0\' allow=\'accelerometer;autoplay;clipboard-write;encrypted-media;gyroscope;picture-in-picture\' allowfullscreen></iframe>';return false;" aria-label="Guarda il video: Voto fuori sede, i fatti e le proposte">
<img src="images/anteprime/voto-fuori-sede-poster.jpg" alt="Voto fuori sede: i fatti e le proposte &mdash; video di Partecipazione Attiva" width="1280" height="720" loading="lazy">
<span class="pa-yt-play" aria-hidden="true"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="12" fill="rgba(0,0,0,.55)"/><path d="M9.5 7.5v9l7-4.5z" fill="#fff"/></svg></span>
</button>
</div>
<figcaption>Voto fuori sede: i fatti e le proposte. Video di 5 minuti e 9 secondi, con voce e grafiche generate con l&rsquo;intelligenza artificiale (voce: ElevenLabs). Il filmato parte solo se lo apri tu.</figcaption>
<details class="pa-trascr">
  <summary>Trascrizione del video</summary>
  <div class="pa-trascr-testo">
    <p>Il diritto di voto è universale. Perché, per votare dove viviamo temporaneamente, devono contare la durata del soggiorno e il confine di una regione? La legge del nove ottobre duemilaventisei, la numero centottanta, è in vigore dal ventiquattro ottobre. Con l&rsquo;articolo otto, il voto fuori sede diventa una disciplina stabile. Vale per le elezioni politiche, le europee e i referendum abrogativi e costituzionali. L&rsquo;articolo otto non si applica alle elezioni regionali e comunali. Vediamo cosa dice, e dove secondo noi si può fare meglio.</p>
    <p>Per votare fuori sede bisogna chiedere l&rsquo;iscrizione in un elenco del comune di temporaneo domicilio. Per studio o lavoro, il domicilio deve essere in una regione diversa da quella di iscrizione elettorale. La permanenza prevista deve durare almeno nove mesi. Chi ha già questi requisiti può fare domanda entro il trentuno dicembre, per le consultazioni dell&rsquo;anno successivo. Quindi, per le consultazioni del duemilaventisette, entro il trentuno dicembre duemilaventisei. Se la condizione di fuori sede si realizza dopo il trentuno dicembre, la domanda va fatta entro trenta giorni da quando si hanno i requisiti, e comunque non oltre il quarantacinquesimo giorno prima del voto. In questo caso vale per le consultazioni dell&rsquo;anno in corso. Alla domanda vanno allegate la copia di un documento di riconoscimento in corso di validità e la documentazione che attesta la condizione di fuori sede.</p>
    <p>Per le cure documentate, il periodo di assistenza sanitaria o di trattamento deve durare almeno tre mesi e comprendere il giorno del voto. La struttura sanitaria deve trovarsi in una regione diversa da quella del comune nelle cui liste elettorali si è iscritti. Lo stesso vale per i caregiver familiari, e per i genitori o i familiari conviventi che accompagnano o assistono un minore in cura. In questi casi la domanda si può presentare fino al quarantacinquesimo giorno prima del voto. Se i requisiti mancano, si vota nel proprio comune di iscrizione.</p>
    <p>Il comma dodici spiega anche quali liste e candidati trovi sulla scheda. Alle elezioni politiche, se sei iscritto nelle liste elettorali di Napoli e vieni ammesso al voto fuori sede a Milano, sulla scheda trovi le liste e i candidati della circoscrizione e del collegio cui appartiene Milano.</p>
    <p>Fin qui, i fatti. Da qui, la posizione di Partecipazione Attiva. Non diciamo che la legge sia incostituzionale. Diciamo che si può fare di più.</p>
    <p>Pensiamo a due lavoratori iscritti nelle liste elettorali di Napoli, domiciliati a Milano. Il primo ha una permanenza prevista di nove mesi. Il secondo, di otto. Stessa città, stessa distanza dal seggio, stessi diritti costituzionali. Il primo può chiedere di votare a Milano. Il secondo, no. Un contratto può durare otto mesi. Perché quel mese di differenza dovrebbe decidere dove puoi votare?</p>
    <p>C&rsquo;è poi la questione dei confini regionali. Un elettore iscritto nelle liste di Torino è domiciliato a Cuneo, nella stessa regione. Per votare deve tornare a Torino. Un elettore iscritto nelle liste di Reggio Calabria, domiciliato a Messina, ha attraversato un confine regionale. Se ha gli altri requisiti, può chiedere di votare a Messina. Conta il confine amministrativo, non la distanza.</p>
    <p>L&rsquo;articolo quarantotto dice che il voto è personale, eguale, libero e segreto. L&rsquo;articolo tre affida alla Repubblica il compito di rimuovere gli ostacoli economici e sociali alla partecipazione. Noi non mettiamo in discussione la segretezza, il controllo dell&rsquo;identità, il divieto di doppio voto. Garantite queste cose, perché non permettere di votare in un comune diverso, qualunque sia il motivo?</p>
    <p>Non tutti quelli che non votano hanno scelto di non farlo. Quanti rinunciano per il lavoro, per le cure, per il costo di un viaggio? Non lo sappiamo con precisione. Ma l&rsquo;astensione voluta e l&rsquo;impedimento materiale non sono la stessa cosa.</p>
    <p>Da qui si può partire. Superare le soglie di durata e il vincolo regionale. Prevedere procedure semplici per gli imprevisti e collegare in sicurezza gli uffici elettorali. L&rsquo;obiettivo è consentire a chi è fuori sede di votare dove si trova, qualunque sia il motivo del soggiorno. Alle elezioni, sulla scheda troverebbe le liste e i candidati della circoscrizione e del collegio del comune in cui è iscritto. Sono soluzioni da studiare, senza toccare le garanzie costituzionali.</p>
    <p>Il diritto di voto appartiene al cittadino, non al comune in cui risiede. La partecipazione non può essere soltanto invocata. Deve essere resa possibile. Partecipazione Attiva, Movimento Popolare dei Cittadini Italiani. L&rsquo;articolo completo, con le fonti, è sul sito partecipazione attiva punto it.</p>
  </div>
</details>
</div>

<h2>I fatti: che cosa dice la legge</h2>
<p>La <a href="https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:2026-10-09;180" target="_blank" rel="noopener">legge 9 ottobre 2026, n. 180</a> (Gazzetta Ufficiale n. 235 del 9 ottobre 2026), in vigore dal 24 ottobre 2026, con l&rsquo;articolo 8 introduce in modo stabile la possibilit&agrave; di votare fuori sede per le elezioni politiche, per le europee e per i referendum previsti dagli articoli 75 e 138 della Costituzione (abrogativi e costituzionali). L&rsquo;articolo 8 non si applica alle elezioni regionali e comunali.</p>
<p>Chi vuole votare fuori sede deve chiedere l&rsquo;iscrizione nell&rsquo;elenco degli elettori fuori sede del <strong>comune di temporaneo domicilio</strong>. I requisiti:</p>
<ul>
<li><strong>Studio o lavoro</strong> (comma 2): domicilio temporaneo in un comune di una regione diversa da quella in cui si trova il comune di iscrizione elettorale, con una permanenza prevista di almeno nove mesi.</li>
<li><strong>Cure documentate</strong> (comma 4): assistenza sanitaria, terapia o trattamento medico per un periodo di almeno tre mesi, nel quale ricada la data della consultazione, presso una struttura sanitaria situata in una regione diversa da quella del comune nelle cui liste elettorali si &egrave; iscritti.</li>
<li><strong>Caregiver familiari</strong> (comma 5): le stesse regole valgono per i caregiver familiari e per i genitori o i familiari conviventi che accompagnano o assistono un minore in cura, per un periodo di almeno tre mesi nel quale ricada la data della consultazione.</li>
</ul>
<p>Le scadenze:</p>
<ul>
<li><strong>Studio o lavoro</strong>: la domanda si presenta entro il 31 dicembre di ogni anno, per le consultazioni dell&rsquo;anno successivo. Chi ha gi&agrave; i requisiti, quindi, deve presentarla <strong>entro il 31 dicembre 2026</strong> per votare nel 2027 (comma 2).</li>
<li><strong>Chi diventa fuori sede dopo il 31 dicembre</strong>: la domanda va fatta entro trenta giorni da quando si hanno i requisiti, e comunque non oltre il quarantacinquesimo giorno prima della consultazione; vale per le consultazioni dell&rsquo;anno in corso (comma 3).</li>
<li><strong>Cure e caregiver</strong>: non oltre il quarantacinquesimo giorno prima della consultazione (commi 4 e 5).</li>
</ul>
<p>La domanda si presenta al comune di temporaneo domicilio, di persona o per via telematica, con la copia di un documento di riconoscimento in corso di validit&agrave; e la documentazione che attesta la condizione di elettore fuori sede (comma 6). Secondo la circolare del Ministero dell&rsquo;Interno, l&rsquo;iscrizione nell&rsquo;elenco ha durata annuale: chi vuole votare fuori sede anche l&rsquo;anno dopo deve presentare una nuova domanda nei termini. Se i requisiti mancano, si vota nel comune di iscrizione elettorale (comma 9).</p>
<p>Il comma 12 dice anche quali liste e candidati si trovano sulla scheda: gli elettori fuori sede votano per le liste e i candidati della circoscrizione e del collegio in cui &egrave; situato il comune di temporaneo domicilio. Alle elezioni politiche, chi &egrave; iscritto nelle liste elettorali di Napoli e viene ammesso al voto fuori sede a Milano trova sulla scheda le liste e i candidati della circoscrizione e del collegio cui appartiene Milano.</p>

<h2>La posizione di Partecipazione Attiva</h2>
<p>Fin qui, i fatti. Da qui in poi &egrave; la nostra opinione. Non diciamo che la legge sia incostituzionale: diciamo che si pu&ograve; fare di pi&ugrave;. Accogliamo positivamente l&rsquo;introduzione stabile del voto fuori sede, una novit&agrave; attesa da anni, senza considerarla un punto di arrivo.</p>

<h3>Ma perch&eacute; proprio nove mesi?</h3>
<p>Immaginiamo due lavoratori, entrambi iscritti nelle liste elettorali di Napoli e temporaneamente domiciliati a Milano. Il primo ha una permanenza prevista di nove mesi, il secondo di otto. Lavorano nella stessa citt&agrave;, sostengono analoghe spese, affrontano le stesse difficolt&agrave; per rientrare nel comune di iscrizione e sono cittadini italiani titolari degli stessi diritti costituzionali. Eppure il primo pu&ograve; chiedere di votare a Milano, il secondo no.</p>
<p>Quale differenza sostanziale giustifica questa disparit&agrave; nelle modalit&agrave; di esercizio del diritto di voto? Un contratto pu&ograve; durare otto mesi. Perch&eacute; quel mese di differenza dovrebbe decidere dove si pu&ograve; votare?</p>
<p>Lo stesso ragionamento vale per un caregiver che assiste un familiare per due mesi anzich&eacute; tre, o per chi si trova improvvisamente a dover assistere una persona cara a poche settimane dalle elezioni. La malattia non rispetta le scadenze amministrative; le necessit&agrave; familiari non seguono il calendario elettorale.</p>

<h3>Il paradosso dei confini regionali</h3>
<p>Un&rsquo;altra questione riguarda l&rsquo;obbligo di trovarsi in una regione diversa da quella di iscrizione elettorale. Prendiamo due elettori: uno iscritto nelle liste di Torino e temporaneamente domiciliato a Cuneo, nella stessa regione; l&rsquo;altro iscritto nelle liste di Reggio Calabria e temporaneamente domiciliato a Messina. Il primo, che pure si trova lontano dal proprio comune, per votare deve tornare a Torino. Il secondo, se ha gli altri requisiti, pu&ograve; chiedere di votare a Messina, perch&eacute; ha attraversato un confine regionale.</p>
<p>Non sono dunque la distanza, il costo del viaggio o la difficolt&agrave; di raggiungere il proprio seggio a determinare l&rsquo;accesso alla procedura, ma un confine amministrativo. &Egrave; davvero questo il criterio pi&ugrave; appropriato per agevolare l&rsquo;esercizio di un diritto costituzionale?</p>

<h3>Prima viene il diritto, poi l&rsquo;organizzazione</h3>
<p>L&rsquo;articolo 48 della Costituzione stabilisce: &laquo;Il voto &egrave; personale ed eguale, libero e segreto. Il suo esercizio &egrave; dovere civico&raquo;. L&rsquo;articolo 3 assegna inoltre alla Repubblica il compito di rimuovere gli ostacoli economici e sociali che limitano di fatto la libert&agrave; e l&rsquo;eguaglianza dei cittadini e impediscono il pieno sviluppo della persona umana e l&rsquo;effettiva partecipazione di tutti all&rsquo;organizzazione politica, economica e sociale del Paese. La questione, quindi, non riguarda soltanto la titolarit&agrave; formale di un diritto, ma le condizioni concrete che ne consentono l&rsquo;esercizio.</p>
<p>Nessuno contesta la necessit&agrave; di garantire la segretezza del voto, impedire il doppio voto, verificare l&rsquo;identit&agrave; degli elettori e tutelare la regolarit&agrave; delle consultazioni: sono condizioni imprescindibili di qualsiasi sistema democratico. Ma una volta assicurate queste garanzie, perch&eacute; non studiare un sistema che permetta a ogni elettore italiano di votare anche in un comune diverso da quello di iscrizione, qualunque sia il motivo per cui si trova altrove?</p>

<h3>Astensionismo: quanti non vogliono votare e quanti non riescono a farlo?</h3>
<p>Da anni il dibattito pubblico si interroga sulla disaffezione dei cittadini verso la politica e le istituzioni. Ma siamo certi che tutti coloro che non si recano alle urne abbiano scelto di non votare? Quanti rinunciano per ragioni economiche, lavorative, familiari, sanitarie o per la difficolt&agrave; di affrontare un viaggio? Non conosciamo con precisione la dimensione di questo fenomeno, ma sarebbe un errore confondere l&rsquo;astensionismo voluto con quello determinato da impedimenti materiali. Prima di chiedere ai cittadini perch&eacute; non partecipano, sarebbe opportuno domandarsi che cosa abbia fatto lo Stato per metterli nelle condizioni di partecipare.</p>

<h3>Una proposta per andare oltre</h3>
<p>La nuova normativa dimostra che &egrave; possibile organizzare il voto fuori sede attraverso la collaborazione tra comuni, la verifica delle liste elettorali e il rilascio di attestazioni di ammissione al voto. Perch&eacute; non partire da questo sistema per costruire progressivamente una disciplina pi&ugrave; inclusiva? Si potrebbero valutare:</p>
<ul>
<li>il superamento dei requisiti legati alla durata del soggiorno;</li>
<li>l&rsquo;eliminazione del vincolo dei confini regionali;</li>
<li>la possibilit&agrave; di votare fuori sede indipendentemente dalle motivazioni personali;</li>
<li>procedure semplificate per le situazioni impreviste;</li>
<li>sistemi interoperabili tra gli uffici elettorali, con adeguate garanzie di sicurezza;</li>
<li>la possibilit&agrave; per chi &egrave; fuori sede di votare dove si trova, qualunque sia il motivo del soggiorno, con le liste e i candidati della circoscrizione e del collegio del comune in cui &egrave; iscritto.</li>
</ul>
<p>Sono soluzioni da approfondire sotto il profilo giuridico, tecnico, organizzativo ed economico, senza compromettere le garanzie costituzionali del voto. L&rsquo;obiettivo deve essere rendere la partecipazione democratica sempre pi&ugrave; accessibile.</p>

<h3>Una democrazia che va incontro ai cittadini</h3>
<p>Come Partecipazione Attiva riteniamo che la qualit&agrave; di una democrazia non si misuri soltanto dalla presenza dei diritti nella Costituzione, ma dalla concreta possibilit&agrave; dei cittadini di esercitarli. Non chiediamo un trattamento privilegiato per alcune categorie: chiediamo che si lavori affinch&eacute; tutti i cittadini possano esercitare i propri diritti con pari opportunit&agrave;. La partecipazione non pu&ograve; essere soltanto invocata. Deve essere resa possibile. Il diritto di voto appartiene al cittadino, non al comune in cui risiede.</p>
<p><em>Partecipazione Attiva &ndash; Movimento Popolare dei Cittadini Italiani</em></p>

<h2>Fonti normative e istituzionali</h2>
<ul>
<li>Costituzione della Repubblica Italiana, articoli 3 e 48.</li>
<li><a href="https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:2026-10-09;180" target="_blank" rel="noopener">Legge 9 ottobre 2026, n. 180, articolo 8</a> (Gazzetta Ufficiale, Serie Generale, n. 235 del 9 ottobre 2026).</li>
<li><a href="https://dait.interno.gov.it/elezioni/circolari/circolare-dait-n65-del-15-ottobre-2026" target="_blank" rel="noopener">Ministero dell&rsquo;Interno, circolare DAIT n. 65 del 15 ottobre 2026</a>, con il modello di domanda di iscrizione nell&rsquo;elenco degli elettori fuori sede.</li>
</ul>'''


BODY_GUIDA_LADU = r'''<p><strong>Segnaliamo una guida in parole semplici sulla nuova legge elettorale, scritta dal prof. Marco Ladu per Libertà e Giustizia.</strong></p>
<p>Lo scorso 27 ottobre Partecipazione Attiva, su invito del prof. Marco Ladu, ha partecipato al dibattito pubblico sul tema <em>«L’attacco alle democrazie costituzionali e la deriva autoritaria nel mondo contemporaneo»</em>, promosso da Libertà e Giustizia – Osservatorio Autoritarismo e dall’Università di Brescia.</p>

<h2>Chi è Marco Ladu</h2>
<p>Marco Ladu è professore associato di diritto costituzionale e pubblico presso l’Università eCampus. Si occupa di forma di governo, democrazia rappresentativa e trasformazioni dei sistemi politici.</p>
<p>Nel suo intervento al dibattito di Brescia, pubblicato da Libertà e Giustizia con il titolo <a href="https://www.libertaegiustizia.it/2026/11/04/il-premierato-di-fatto-tra-legge-elettorale-e-organi-di-garanzia-in-difficolta/" target="_blank" rel="noopener">«La forza conformativa della legge elettorale: perché rischiamo un “premierato di fatto”»</a>, sostiene che le regole elettorali possono incidere sugli equilibri costituzionali e concentrare il potere politico.</p>

<h2>La guida</h2>
<p><em>«Conoscere le regole della democrazia. Una guida per capire la nuova legge elettorale»</em> è la prima uscita della collana «Guide per capire» di Libertà e Giustizia. È dedicata alla legge 9 ottobre 2026, n. 180, il cosiddetto Stabilicum o Melonellum, e ai rischi che secondo l’autore e l’associazione può presentare per la democrazia costituzionale.</p>
<p>Con un linguaggio piano, esempi concreti e schemi grafici, la guida parte da tre domande:</p>
<ul>
<li>a che cosa serve una legge elettorale;</li>
<li>attraverso quali meccanismi i voti diventano seggi in Parlamento;</li>
<li>perché, a parità di voti, regole diverse possono dare un Parlamento molto diverso.</li>
</ul>
<p>Illustra poi le principali novità della legge: il premio di maggioranza, le soglie di sbarramento, la reintroduzione delle preferenze e i suoi limiti, le condizioni di accesso alla competizione elettorale e l’indicazione obbligatoria della persona proposta per la guida del Governo.</p>
<p><strong>Conoscere le regole della democrazia è il primo passo per difenderla.</strong> Vi invitiamo a leggere la guida e, se volete, a farla circolare.</p>
<p>👉 <a href="https://www.libertaegiustizia.it/2026/12/04/conoscere-le-regole-della-democrazia-una-guida-per-capire-la-nuova-legge-elettorale/" target="_blank" rel="noopener"><strong>Leggi e scarica la guida sul sito di Libertà e Giustizia</strong></a></p>
<p><small>Fonte: Marco Ladu, «Conoscere le regole della democrazia. Una guida per capire la nuova legge elettorale», Libertà e Giustizia, 4 dicembre 2026. Le valutazioni sulla legge sono dell’autore e dell’associazione; la segnalazione è di Luigi Spanu, portavoce di Partecipazione Attiva.</small></p>'''

BODY_ACQUA_NAPOLI = '<img src="images/acqua-napoli-fontana.webp" alt="Due mani a coppa sotto l’acqua di una fontanella, sullo sfondo il golfo di Napoli e il Vesuvio" width="1600" height="900" style="width:100%;height:auto;border-radius:14px;margin-bottom:24px">\n<p>Ci sono decisioni che si prendono in un pomeriggio e durano una generazione. Quella sull\'acqua di Napoli è una di queste.</p>\n<p>Lunedì il Consiglio comunale discute la delibera di Giunta n. 328: ABC, Acqua Bene Comune, smetterebbe di essere un\'azienda speciale e diventerebbe una S.p.A. Società Benefit. Il Comune assicura che resterà interamente pubblica. Comitati e cittadini temono che sia il primo passo verso i privati.</p>\n<p>Noi non chiediamo ai napoletani di fidarsi, né di avere paura. Chiediamo che leggano le regole, e che le regole siano scritte.</p>\n<h2>Una storia che Napoli si è conquistata</h2>\n<p>Nel giugno 2011 gli italiani andarono a votare sull\'acqua. Secondo il Ministero dell\'Interno, al primo quesito i Sì furono 25.935.362, il 95,35% dei voti validi.</p>\n<p>Il 26 ottobre dello stesso anno il Consiglio comunale di Napoli trasformò ARIN, che era una società per azioni, in ABC, azienda speciale. Il referendum non imponeva quella scelta: fu Napoli a volerla. Per questo oggi il percorso inverso non può passare come una pratica amministrativa.</p>\n<h2>Cosa dice davvero la legge</h2>\n<p>La verità va detta tutta, anche quando è scomoda.</p>\n<p>Il decreto legislativo 201 del 2022 esclude che un nuovo affidamento di un servizio a rete, come l\'acqua, possa andare a un\'azienda speciale. L\'eccezione prevista per l\'acqua riguarda casi particolari, che non sono quello di Napoli.</p>\n<p>È vero anche un\'altra cosa. L\'affidamento ad ABC, deciso nel 2022 dall\'Ente Idrico Campano, scade il 31 dicembre 2027, ma lo stesso atto prevede la possibilità di estenderlo fino a un massimo di trent\'anni. Il commissario di ABC sostiene che la proroga sarebbe in sostanza un nuovo affidamento, e quindi non praticabile. Il professor Alberto Lucarelli sostiene il contrario. Non ci risulta che un giudice abbia sciolto il nodo.</p>\n<p>A decidere sull\'estensione è l\'Ente Idrico. Allora risponda, per iscritto e con le sue ragioni, prima che Napoli cambi il modello che si è data. La scadenza è fra più di un anno.</p>\n<h2>La parola «Benefit» non basta</h2>\n<p>Una società benefit, per legge, persegue un beneficio comune «oltre allo scopo di dividerne gli utili». La qualifica non stabilisce chi può possedere le azioni. E non vieta di distribuire dividendi.</p>\n<p>Un\'azienda speciale non ha azioni. Una S.p.A. sì. Finché il servizio è affidato direttamente, il capitale deve restare pubblico; ma lo statuto di una società con un solo socio lo può cambiare quel socio, e le leggi le può cambiare il Parlamento. Il 22 settembre, secondo il resoconto del Comune, l\'assessore al Bilancio ha detto che sulle formule di garanzia «si continuerà a ragionare».</p>\n<p>Si ragioni, ma prima del voto.</p>\n<h2>Le nostre richieste al Consiglio comunale</h2>\n<p><strong>Primo: rinviare il voto</strong> fino a quando l\'Ente Idrico Campano non avrà risposto per iscritto sull\'estensione dell\'affidamento.</p>\n<p><strong>Se si decide di votare comunque</strong>, nessun sì senza queste garanzie:</p>\n<ol><li>azioni trasferibili soltanto a enti pubblici;</li><li>utili reinvestiti nel servizio, nelle reti e nelle tutele per chi non ce la fa, senza dividendi;</li><li>per cambiare la proprietà, maggioranza dei due terzi del Consiglio e consultazione dei cittadini, scritte nello Statuto del Comune;</li><li>un organo di partecipazione di cittadini e lavoratori con accesso agli atti e potere di parere obbligatorio;</li><li>statuto della società, piano industriale e piano economico pubblicati e leggibili da tutti.</li></ol>\n<p>Se queste garanzie ci sono già, la Giunta le indichi, articolo per articolo. Se non ci sono, si scrivano.</p>\n<h2>Perché ce ne occupiamo</h2>\n<p>Lo Statuto di Partecipazione Attiva ci impegna a garantire e tutelare i beni comuni. Il nostro Manifesto mette l\'acqua al primo posto fra gli asset strategici da custodire in ambito pubblico.</p>\n<p>L\'acqua non ha colore politico. Chi oggi governa passerà; le reti, le sorgenti e le bollette resteranno. Chiediamo a ogni consigliere, di maggioranza e di opposizione, una cosa sola: <strong>se l\'acqua di Napoli resta pubblica, scrivetelo.</strong></p>\n<p>E ai cittadini chiediamo di non restare a guardare: informatevi, scrivete al vostro consigliere, seguite la seduta di lunedì.</p>\n<hr>\n<p><em>Fonti ufficiali: Comune di Napoli (ordine del giorno del 14 dicembre e resoconto della Commissione del 22 settembre 2026); Ente Idrico Campano, delibera n. 53/2022; ABC Napoli, bilancio 2022; decreto legislativo 201/2022, artt. 14 e 33; legge 208/2015, commi 376-384; Ministero dell\'Interno, risultati del referendum 2011.</em></p>'

BODY_NOMINE_PUBBLICHE = '''<video controls playsinline preload="metadata" poster="images/nomine-pubbliche-copertina.jpg" style="width:100%;max-width:420px;display:block;margin:0 auto 24px;border-radius:14px"><source src="video/nomine-pubbliche-senza-concorso.mp4" type="video/mp4"></video>
<p>Perché un cittadino comune deve superare un concorso pubblico per lavorare nella Pubblica Amministrazione, mentre chi guida un ente pubblico può essere nominato direttamente senza concorso?</p>
<p>L&rsquo;Articolo 97 della Costituzione italiana stabilisce che agli impieghi nelle pubbliche amministrazioni si accede mediante concorso, <em>&laquo;salvo i casi stabiliti dalla legge&raquo;</em>. Proprio questa clausola ha consentito nel tempo al Parlamento di introdurre numerose deroghe &mdash; per incarichi dirigenziali, consulenze, società partecipate, enti pubblici, fondazioni regionali, consorzi, enti parco, organismi di controllo e uffici di diretta collaborazione politica &mdash; realizzando un vero labirinto.</p>
<h2>Migliaia di organismi, nessuna banca dati nazionale</h2>
<p>In Italia esistono migliaia di organismi pubblici o a controllo pubblico, ma non esiste nessuna banca dati pubblica nazionale unificata, né un elenco unico delle nomine politiche. Governo, Regioni, Province e Comuni nominano direttamente i vertici, che a loro volta nominano a cascata in base alle proprie leggi costitutive. Un sistema che alimenta il clientelismo e costruisce reti di fedeltà pagate con denaro pubblico.</p>
<h2>Una riflessione nell&rsquo;interesse generale</h2>
<p>Non si tratta di vietare ogni incarico fiduciario &mdash; alcuni sono inevitabili in una democrazia parlamentare &mdash; né di fare una battaglia contro una parte politica. È una riflessione collettiva sul rapporto tra politica e amministrazione, chiunque governi oggi o domani: ridurre le nomine discrezionali al minimo indispensabile e rendere pubblica, tracciabile e basata sul merito ogni posizione pagata dai cittadini.</p>
<h2>La proposta di Partecipazione Attiva</h2>
<p><strong>Partecipazione Attiva</strong> avvia un percorso pubblico e verificabile che comprende:</p>
<ul>
<li>un <strong>Registro Nazionale delle Nomine</strong> e schede monografiche settimanali basati su dati verificabili (compensi, curricula, modalità di nomina);</li>
<li>un <strong>Libro Bianco delle Nomine Pubbliche in Italia</strong>, aggiornato ogni anno;</li>
<li>una <strong>proposta di riforma costituzionale dell&rsquo;Articolo 97</strong> accompagnata da una legge quadro di attuazione.</li>
</ul>
<p><strong>Una democrazia informata è una democrazia più forte.</strong></p>
<p>👉 <a href="https://chat.whatsapp.com/J4M5PkeKaAE9eqetEu2XWL" target="_blank" rel="noopener"><strong>Entra nella chat WhatsApp di Partecipazione Attiva</strong></a> (numeri visibili) per partecipare e dire la tua.</p>
<hr>
<p><em>Fonte primaria: Costituzione della Repubblica Italiana, Articolo 97 (<a href="https://www.senato.it/istituzione/la-costituzione/parte-ii/titolo-iii/sezione-ii/articolo-97" target="_blank" rel="noopener">senato.it</a>). Nota trasparenza: il video che accompagna questo articolo è realizzato con personaggi a fumetti e voci generate con intelligenza artificiale.</em></p>'''

BODY_RAI_EMFA = '''<p>Il <strong>18 dicembre 2026</strong> Partecipazione Attiva, insieme all&rsquo;associazione <strong>Autonomie e Ambiente</strong>, ha presentato alla <strong>Commissione europea</strong> una denuncia per violazione del diritto dell&rsquo;Unione contro la Repubblica Italiana. La denuncia risulta presentata dal presidente <strong>Angelo Nicotra</strong>, con Mauro Vaiani, segretario nazionale di Autonomie e Ambiente, indicato come contatto alternativo, e ha il riferimento <strong>99892</strong> nel modulo online della Commissione. Riguarda la mancata applicazione, nei confronti della RAI, dell&rsquo;<strong>articolo 5 del Regolamento (UE) 2024/1083</strong>, l&rsquo;<em>European Media Freedom Act</em> (EMFA).</p>

<div class="pa-box" style="background:#fff8ee;border-left:5px solid #e8900a;border-radius:10px;padding:16px 20px;margin:22px 0">
<p style="margin:0"><strong>Come leggere questa pagina.</strong> Le contestazioni che seguono sono quelle della denuncia: sono la posizione di chi l&rsquo;ha presentata, non un accertamento della Commissione europea. Il testo del Regolamento si legge su <a href="https://eur-lex.europa.eu/eli/reg/2024/1083/oj" target="_blank" rel="noopener">EUR-Lex</a>.</p>
</div>

<h2>Che cosa dice l&rsquo;articolo 5 dell&rsquo;EMFA</h2>
<p>L&rsquo;EMFA è un <strong>regolamento</strong>: vale direttamente in tutti gli Stati membri, senza bisogno di una legge di recepimento, ed è applicabile dall&rsquo;8 agosto 2025. L&rsquo;articolo 5 riguarda i fornitori di media di servizio pubblico, in Italia la RAI, e chiede agli Stati di garantire quattro cose:</p>
<ul>
<li><strong>par. 1</strong> &mdash; indipendenza editoriale e funzionale, con informazione imparziale e pluralista;</li>
<li><strong>par. 2</strong> &mdash; nomina e revoca di direttore e consiglio di amministrazione con procedure trasparenti, aperte, efficaci e non discriminatorie, su criteri oggettivi stabiliti in anticipo, con mandato di durata sufficiente e revoca solo eccezionale, motivata e impugnabile in giudizio;</li>
<li><strong>par. 3</strong> &mdash; finanziamento con criteri trasparenti e oggettivi stabiliti in anticipo, con risorse adeguate, sostenibili e prevedibili, che salvaguardino l&rsquo;indipendenza editoriale;</li>
<li><strong>par. 4</strong> &mdash; uno o più organismi indipendenti, o meccanismi liberi da influenze politiche dei governi, che monitorino l&rsquo;applicazione dei paragrafi 1, 2 e 3 e rendano pubblici i risultati.</li>
</ul>

<h2>Le tre violazioni contestate</h2>
<h3>1. Indipendenza editoriale e funzionale (art. 5, par. 1)</h3>
<p>Secondo la denuncia la RAI resta esposta al controllo della maggioranza politica temporaneamente al potere, a livello centrale, regionale e locale.</p>
<h3>2. Nomine senza trasparenza (art. 5, par. 2)</h3>
<p>Secondo la denuncia i vertici sono nominati in base a equilibri parlamentari, senza selezioni aperte, senza criteri oggettivi definiti in anticipo, senza valorizzare le competenze interne, centrali e regionali, e senza la partecipazione dei lavoratori. La riforma della governance in discussione in Parlamento, sempre secondo la denuncia, peggiorerebbe il quadro: elezione del consiglio di amministrazione a maggioranza assoluta dal terzo scrutinio e decadenza automatica dei vertici se il bilancio non viene approvato, senza una supplenza indipendente.</p>
<h3>3. Finanziamento instabile (art. 5, par. 3)</h3>
<p>La denuncia osserva che il canone, oggi di 90 euro, è deciso ogni anno in legge di bilancio, senza un quadro pluriennale: ogni variazione del canone e ogni assegnazione straordinaria diventano così, scrivono i promotori, uno strumento di pressione politica. A questo si aggiunge una forte raccolta di pubblicità commerciale, che rende difficile per i cittadini distinguere il servizio pubblico &mdash; centrale, regionale e per le minoranze linguistiche &mdash; dall&rsquo;attività di mercato.</p>

<h2>Il monitoraggio indipendente e la Vigilanza</h2>
<p>La denuncia segnala poi che in Italia non c&rsquo;è l&rsquo;organismo indipendente di monitoraggio previsto dall&rsquo;articolo 5, paragrafo 4, e che la <strong>Commissione parlamentare di vigilanza sulla RAI</strong> è bloccata da circa due anni, con la maggior parte dei componenti dimissionari, e non può esercitare indirizzo e controllo. Ricorda infine che davanti al <strong>TAR Lazio</strong> è già pendente un ricorso dell&rsquo;associazione Generazioni Future sulla compatibilità tra la governance RAI e l&rsquo;EMFA.</p>

<h2>Che cosa si chiede alla Commissione europea</h2>
<ol>
<li>aprire un <strong>EU Pilot</strong>, cioè un dialogo strutturato e informale con l&rsquo;Italia, sulla mancata applicazione dell&rsquo;articolo 5;</li>
<li>in mancanza di adeguamento, avviare la <strong>procedura d&rsquo;infrazione</strong> (articolo 258 del Trattato sul funzionamento dell&rsquo;Unione europea), con lettera di messa in mora;</li>
<li>valutare <strong>misure urgenti</strong>, visti il blocco della Vigilanza e l&rsquo;iter parlamentare della riforma, che se approvata, secondo i promotori, aggraverebbe la violazione.</li>
</ol>

<h2>Che cosa succede ora</h2>
<p>La denuncia è l&rsquo;atto con cui un cittadino o un&rsquo;associazione segnala alla Commissione una possibile violazione del diritto europeo. Spetta alla Commissione valutarla e decidere se e come procedere: l&rsquo;apertura di un EU Pilot o di una procedura formale <strong>non è automatica</strong>.</p>

<h2>La posizione dei promotori</h2>
<blockquote style="border-left:4px solid #e8900a;margin:22px 0;padding:6px 18px;font-style:italic">&laquo;Non chiediamo un favore per la RAI, chiediamo l&rsquo;applicazione di un Regolamento europeo già in vigore. Senza nomine trasparenti, senza finanziamento stabile e un controllore indipendente, il servizio pubblico non è libero. E senza informazione libera non c&rsquo;è voto libero e uguale.&raquo;<br><span style="font-style:normal;font-size:.9em">&mdash; dal comunicato stampa del 19 dicembre 2026 di Partecipazione Attiva e Autonomie e Ambiente</span></blockquote>

<p>Sullo stesso tema leggi anche <a href="rai-voto-libero-incontro-12-novembre.html">RAI e voto libero: l&rsquo;incontro del 12 novembre</a>.</p>
<hr>
<p><em>Fonti: Regolamento (UE) 2024/1083, articolo 5 (<a href="https://eur-lex.europa.eu/eli/reg/2024/1083/oj" target="_blank" rel="noopener">EUR-Lex</a>); denuncia alla Commissione europea, ricevuta il 18 dicembre 2026, riferimento 99892; comunicato stampa del 19 dicembre 2026. I fatti relativi alla riforma, alla Vigilanza e al ricorso al TAR Lazio sono riportati come descritti nella denuncia.</em></p>
'''

ART = {'slug': 'rai-denuncia-commissione-europea-emfa.html', 'autore': 'pa', 'data_iso': '2026-12-20', 'data_human': '20 dicembre 2026', 'data_badge': '20 DICEMBRE 2026', 'lettura_min': 4, 'categoria_hero': '📺 Informazione e Democrazia', 'og_image': 'images/anteprime/rai-emfa-denuncia-anteprima.jpg', 'h1': 'RAI e EMFA: denuncia alla Commissione UE', 'sottotitolo': 'Partecipazione Attiva e Autonomie e Ambiente chiedono alla Commissione europea di verificare l’applicazione dell’articolo 5 del Media Freedom Act alla RAI.', 'meta_desc': 'Partecipazione Attiva e Autonomie e Ambiente denunciano alla Commissione UE la mancata applicazione dell’art. 5 dell’EMFA alla RAI. Le tre contestazioni.', 'card_cat': 'INFORMAZIONE E DEMOCRAZIA', 'card_title': 'RAI e Media Freedom Act: denuncia alla Commissione europea', 'card_desc': 'Nomine, finanziamento e controllo: le tre violazioni dell’art. 5 EMFA contestate alla governance RAI.', 'ticker_emoji': '📺', 'ticker_tema': 'RAI E EMFA', 'ticker_testo': 'Denuncia alla Commissione europea: la governance RAI e l’articolo 5 dell’European Media Freedom Act', 'body': BODY_RAI_EMFA}

ART_NOMINE_PUBBLICHE_OLD = {'slug': 'nomine-pubbliche-senza-concorso.html', 'autore': 'pa', 'data_iso': '2026-12-13', 'data_human': '13 dicembre 2026', 'data_badge': '13 DICEMBRE 2026', 'lettura_min': 3, 'categoria_hero': '⚖️ Istituzioni e Trasparenza', 'og_image': 'images/anteprime/nomine-pubbliche-anteprima.jpg', 'h1': 'Nomine pubbliche senza concorso?', 'sottotitolo': 'Articolo 97 della Costituzione: perché serve un Registro Nazionale delle Nomine Pubbliche, un Libro Bianco annuale e una riforma chiara.', 'meta_desc': 'Articolo 97 e nomine dirette: Partecipazione Attiva propone un Registro Nazionale delle Nomine, un Libro Bianco annuale e una riforma chiara.', 'card_cat': 'ISTITUZIONI E TRASPARENZA', 'card_title': 'Nomine pubbliche senza concorso?', 'card_desc': 'Migliaia di enti pubblici e nessuna banca dati nazionale: la proposta di Partecipazione Attiva sull’Articolo 97.', 'ticker_emoji': '⚖️', 'ticker_tema': 'NOMINE PUBBLICHE', 'ticker_testo': 'Nomine pubbliche senza concorso? La proposta di Partecipazione Attiva per un Registro Nazionale e la riforma dell’Art. 97', 'body': BODY_NOMINE_PUBBLICHE}

ART_ACQUA_NAPOLI_OLD = {'slug': 'acqua-napoli-resta-pubblica.html', 'autore': 'pa', 'data_iso': '2026-12-12', 'data_human': '12 dicembre 2026', 'data_badge': '12 DICEMBRE 2026', 'lettura_min': 3, 'categoria_hero': '💧 Insieme per Napoli', 'og_image': 'images/anteprime/acqua-napoli-anteprima.jpg', 'h1': 'L’acqua di Napoli resta pubblica?', 'sottotitolo': 'Scrivetelo. Lunedì 14 dicembre il Consiglio comunale vota la trasformazione di ABC in società per azioni: prima, le garanzie nero su bianco.', 'meta_desc': 'Il 14 dicembre Napoli vota su ABC: da azienda speciale a S.p.A. Benefit. Partecipazione Attiva chiede le garanzie scritte prima del voto.', 'card_cat': 'INSIEME PER NAPOLI', 'card_title': 'L’acqua di Napoli resta pubblica? Scrivetelo', 'card_desc': 'Lunedì 14 dicembre il Consiglio comunale vota su ABC. Le nostre richieste: garanzie scritte prima del voto.', 'ticker_emoji': '💧', 'ticker_tema': 'ACQUA DI NAPOLI', 'ticker_testo': 'L’acqua di Napoli resta pubblica? Prima del voto del 14 dicembre, le garanzie vanno scritte', 'body': BODY_ACQUA_NAPOLI}


ART_GUIDA_LADU_OLD = {
  'slug'         : 'guida-legge-elettorale-ladu-liberta-e-giustizia.html',
  'autore'       : 'spanu',
  'data_iso'     : '2026-12-08',
  'data_human'   : '8 dicembre 2026',
  'data_badge'   : '8 DICEMBRE 2026',
  'lettura_min'  : 2,
  'categoria_hero': '\U0001F5F3\uFE0F Legge elettorale',
  'og_image'     : 'images/anteprime/guida-legge-elettorale-ladu-anteprima.jpg',
  'h1'           : 'Legge elettorale: una guida per capire le regole',
  'sottotitolo'  : 'La guida del prof. Marco Ladu per Libert\u00e0 e Giustizia sulla legge 180/2026, in parole semplici.',
  'meta_desc'    : 'La guida del prof. Marco Ladu per Libert\u00e0 e Giustizia spiega in parole semplici la nuova legge elettorale, legge 9 ottobre 2026, n. 180.',
  'card_cat'     : 'LEGGE ELETTORALE',
  'card_title'   : 'Legge elettorale: una guida per capire le regole',
  'card_desc'    : 'La guida del prof. Marco Ladu per Libert\u00e0 e Giustizia sulla nuova legge elettorale, segnalata da Luigi Spanu.',
  'ticker_emoji' : '\U0001F5F3\uFE0F',
  'ticker_tema'  : 'LEGGE ELETTORALE',
  'ticker_testo' : 'Una guida in parole semplici per capire la nuova legge elettorale, dal prof. Marco Ladu',
  'body'         : BODY_GUIDA_LADU,
}


ART_VOTO_FUORI_SEDE_OLD = {
  'slug'         : 'voto-fuori-sede-legge-180-2026.html',
  'autore'       : 'pa',
  'data_iso'     : '2026-12-04',
  'data_human'   : '4 dicembre 2026',
  'data_badge'   : '4 DICEMBRE 2026',
  'lettura_min'  : 6,
  'categoria_hero': '\U0001F5F3\uFE0F Diritto di voto',
  'og_image'     : 'images/anteprime/voto-fuori-sede-anteprima.jpg',
  'h1'           : 'Voto fuori sede: i fatti e le proposte',
  'sottotitolo'  : 'Che cosa dice l\u2019articolo 8 della legge 180/2026 e perch\u00e9, secondo Partecipazione Attiva, durata del soggiorno e confini regionali non dovrebbero decidere dove si vota.',
  'meta_desc'    : 'Voto fuori sede, legge 180/2026, art. 8: requisiti, scadenze e scheda. La posizione di Partecipazione Attiva su durata del soggiorno e confini regionali.',
  'card_cat'     : 'DIRITTO DI VOTO',
  'card_title'   : 'Voto fuori sede: i fatti e le proposte',
  'card_desc'    : 'Cosa dice la legge 180/2026, art. 8, e perch\u00e9 durata del soggiorno e confini regionali non dovrebbero decidere dove si vota.',
  'ticker_emoji' : '\U0001F5F3\uFE0F',
  'ticker_tema'  : 'DIRITTO DI VOTO',
  'ticker_testo' : 'Voto fuori sede: cosa dice la legge 180/2026 e la nostra proposta per andare oltre durata e confini regionali',
  'body'         : BODY_VOTO_FUORI_SEDE,
}


ART_WEBTV_INVITO_OLD = {
  'slug'         : 'pa-web-tv-invito-a-tutti.html',
  'autore'       : 'pa',
  'data_iso'     : '2026-12-02',
  'data_human'   : '2 dicembre 2026',
  'data_badge'   : '2 DICEMBRE 2026',
  'lettura_min'  : 2,
  'categoria_hero': '\U0001F4FA WebTV',
  'og_image'     : 'images/anteprime/pa-web-tv-invito-a-tutti-anteprima.jpg',
  'h1'           : 'PA Web TV: uno spazio per chi lavora per il bene comune',
  'sottotitolo'  : 'Un invito ad associazioni, gruppi civici e singole persone: raccontate il vostro lavoro, un progetto o una battaglia in corso.',
  'meta_desc'    : 'PA Web TV apre uno spazio ad associazioni, gruppi civici e singole persone che lavorano per il bene comune. Apartitico, aperto a tutti: scriveteci.',
  'card_cat'     : 'WEBTV',
  'card_title'   : 'PA Web TV: uno spazio per chi lavora per il bene comune',
  'card_desc'    : 'Associazioni, gruppi civici e singole persone: raccontate il vostro lavoro, un progetto o una battaglia in corso. Spazio apartitico, aperto a tutti.',
  'ticker_emoji' : '\U0001F4FA',
  'ticker_tema'  : 'WEBTV',
  'ticker_testo' : 'PA Web TV apre uno spazio ad associazioni, gruppi civici e singole persone: raccontate il vostro lavoro',
  'body'         : BODY_WEBTV_INVITO,
}


ART_ASSEMBLEA_AEA_OLD = {
  'slug'         : 'assemblea-autonomie-ambiente-13-novembre-2026.html',
  'autore'       : 'spanu',
  'data_iso'     : '2026-11-26',
  'data_human'   : '26 novembre 2026',
  'data_badge'   : '26 NOVEMBRE 2026',
  'lettura_min'  : 3,
  'categoria_hero': '\U0001F91D Incontri',
  'og_image'     : 'images/anteprime/assemblea-autonomie-ambiente-13-novembre-anteprima.jpg',
  'h1'           : 'V Assemblea di Autonomie e Ambiente: il resoconto e il video',
  'sottotitolo'  : 'Roma, Fondazione Matteotti, 13 novembre 2026: \u00abAutonomie europee: la cura degli estremismi\u00bb. Le delegazioni presenti e il video completo.',
  'meta_desc'    : 'V Assemblea confederale di Autonomie e Ambiente, Roma, 13 novembre 2026: le delegazioni presenti, il tema e il video con l\u2019intervento di Luigi Spanu.',
  'card_cat'     : 'INCONTRI',
  'card_title'   : 'V Assemblea di Autonomie e Ambiente: il resoconto e il video',
  'card_desc'    : 'Roma, 13 novembre: autonomie europee contro gli estremismi. Le delegazioni, la foto di gruppo e il video con l\u2019intervento di Spanu.',
  'ticker_emoji' : '\U0001F91D',
  'ticker_tema'  : 'INCONTRI',
  'ticker_testo' : 'V Assemblea di Autonomie e Ambiente a Roma: il resoconto e il video con l\u2019intervento di Spanu',
  'body'         : BODY_ASSEMBLEA_AEA,
}


ART_RAI_VOTO_LIBERO_OLD = {
  'slug'         : 'rai-voto-libero-incontro-12-novembre.html',
  'autore'       : 'spanu',
  'data_iso'     : '2026-11-14',
  'data_human'   : '14 novembre 2026',
  'data_badge'   : '14 NOVEMBRE 2026',
  'lettura_min'  : 3,
  'categoria_hero': '\U0001F4E1 Servizio pubblico',
  'og_image'     : 'images/anteprime/rai-voto-libero-incontro-12-novembre-anteprima.jpg',
  'h1'           : 'RAI e voto libero: l\u2019incontro del 12 novembre',
  'sottotitolo'  : 'La nota introduttiva di Luigi Spanu su RAI e autonomia differenziata e la nota post-incontro della dott.ssa Rosanna Oliva de Conciliis.',
  'meta_desc'    : 'Incontro online del 12 novembre: la nota di Luigi Spanu su RAI ed European Media Freedom Act e quella di Rosanna Oliva de Conciliis (Aspettare stanca).',
  'card_cat'     : 'SERVIZIO PUBBLICO',
  'card_title'   : 'RAI e voto libero: l\u2019incontro del 12 novembre',
  'card_desc'    : 'Le note di Luigi Spanu e di Rosanna Oliva de Conciliis: RAI, European Media Freedom Act e un voto davvero libero e uguale.',
  'ticker_emoji' : '\U0001F4E1',
  'ticker_tema'  : 'SERVIZIO PUBBLICO',
  'ticker_testo' : 'RAI e voto libero: le note di Spanu e di Oliva de Conciliis dopo l\u2019incontro del 12 novembre',
  'body'         : BODY_RAI_VOTO_LIBERO,
}


ART_POPOLO_SOVRANO_OLD = {
  'slug'         : 'popolo-sovrano-antonio-cristiano.html',
  'autore'       : 'cristiano',
  'data_iso'     : '2026-10-25',
  'data_human'   : '25 ottobre 2026',
  'data_badge'   : '25 OTTOBRE 2026',
  'lettura_min'  : 5,
  'categoria_hero': '\U0001F3AC Partecipazione Attiva WebTV',
  'og_image'     : 'images/anteprime/popolo-sovrano-antonio-anteprima.jpg',
  'h1'           : '«Popolo sovrano»: Antonio da Piazza Cavour',
  'sottotitolo'  : 'Parco giochi mancato, paletti, RC Auto, sanità e banche: il parere di Antonio Cristiano e il suo appello a una politica per tutti.',
  'meta_desc'    : 'Antonio Cristiano da Piazza Cavour, Napoli: parco giochi mancato, paletti, RC Auto, sanità e banche. Un appello per una politica per tutti. Video.',
  'card_cat'     : 'WEBTV',
  'card_title'   : '«Popolo sovrano»: Antonio da Piazza Cavour',
  'card_desc'    : 'Una politica per tutti, non solo per i privilegiati: il video di Antonio Cristiano da Napoli. Iscriviti e mettiti sulla Mappa.',
  'ticker_emoji' : '\U0001F3AC',
  'ticker_tema'  : 'WEBTV',
  'ticker_testo' : '«Popolo sovrano»: Antonio Cristiano da Piazza Cavour, a Napoli',
  'body'         : BODY_POPOLO_SOVRANO,
}


ART_CHI_CONTROLLA_OLD = {
  'slug'         : 'legge-elettorale-chi-controlla-il-potere.html',
  'autore'       : 'pa',
  'data_iso'     : '2026-10-10',
  'data_human'   : '10 ottobre 2026',
  'data_badge'   : '10 OTTOBRE 2026',
  'lettura_min'  : 11,
  'categoria_hero': '\U0001F41D Progetto APE',
  'og_image'     : 'images/anteprime/legge-elettorale-chi-controlla-il-potere-anteprima.jpg',
  'h1'           : 'Anche con la migliore legge elettorale, chi controlla davvero il potere?',
  'sottotitolo'  : 'Il voto sceglie i rappresentanti. Poi servono fatti, fonti e regole uguali per tutti: i casi, i dati e la proposta APE di un Osservatorio civico degli impegni pubblici.',
  'meta_desc'    : 'Una buona legge elettorale non basta: dopo il voto chi controlla gli impegni presi? Casi, dati e la proposta APE di un Osservatorio civico.',
  'card_cat'     : 'PROGETTO APE',
  'card_title'   : 'Anche con la migliore legge elettorale, chi controlla davvero il potere?',
  'card_desc'    : 'Il voto è l’inizio. Dissenso, cambi di gruppo, voto segreto: i fatti, e la proposta APE di un Osservatorio civico degli impegni pubblici.',
  'ticker_emoji' : '\U0001F41D',
  'ticker_tema'  : 'CONTROLLO CIVICO',
  'ticker_testo' : 'Anche con la migliore legge elettorale, chi controlla davvero il potere? La proposta APE',
  'body'         : BODY_CHI_CONTROLLA,
}

ART_LEGGE_FIRMATA_OLD = {
  'slug'         : 'legge-elettorale-firmata-voce-cittadini.html',
  'autore'       : 'pa',
  'data_iso'     : '2026-10-10',
  'data_human'   : '10 ottobre 2026',
  'data_badge'   : '10 OTTOBRE 2026',
  'lettura_min'  : 6,
  'categoria_hero': '\U0001F41D Progetto APE',
  'og_image'     : 'images/anteprime/legge-elettorale-firmata-anteprima.jpg',
  'h1'           : 'La legge elettorale è stata firmata. Ma tra un’elezione e l’altra, quale voce hanno i cittadini?',
  'sottotitolo'  : 'Il voto sceglie chi decide. Dopo il voto, come possono i cittadini continuare a farsi ascoltare? La proposta APE e i fatti sulla nuova legge elettorale.',
  'meta_desc'    : 'La nuova legge elettorale è stata promulgata. Tra un’elezione e l’altra, quale voce hanno i cittadini? I fatti sulla legge e la proposta APE.',
  'card_cat'     : 'PROGETTO APE',
  'card_title'   : 'Legge elettorale firmata: e dopo il voto, quale voce hanno i cittadini?',
  'card_desc'    : 'Promulgata la nuova legge elettorale, restano aperte le domande sulla partecipazione tra un voto e l’altro. I fatti e la proposta APE.',
  'ticker_emoji' : '\U0001F41D',
  'ticker_tema'  : 'PROGETTO APE',
  'ticker_testo' : 'Legge elettorale firmata: dopo il voto, quale voce hanno i cittadini? La proposta APE',
  'body'         : BODY_LEGGE_FIRMATA,
}

ART_SITO_APE_OLD = {
  'slug'         : 'nasce-sito-ape.html',
  'autore'       : 'pa',
  'data_iso'     : '2026-10-01',
  'data_human'   : '1 ottobre 2026',
  'data_badge'   : '1 OTTOBRE 2026',
  'lettura_min'  : 3,
  'categoria_hero': '\U0001F41D Progetto APE',
  'og_image'     : 'images/anteprime/sito-ape-anteprima.jpg',
  'h1'           : 'Nasce il sito dell’APE, una casa di tutti',
  'sottotitolo'  : 'Il Progetto APE ha un indirizzo suo, neutro e senza simboli: un’unione d’intenti in cui ogni cittadino, gruppo o movimento partecipa alla pari.',
  'meta_desc'    : 'Il Progetto APE ha un sito suo, assembleapopolareecumenica.it: neutro e senza simboli, perché chi aderisce partecipa alla pari. Ecco perché.',
  'card_cat'     : 'PROGETTO APE',
  'card_title'   : 'Nasce il sito dell’APE, una casa di tutti',
  'card_desc'    : 'Un indirizzo suo, neutro e senza simboli: un’unione d’intenti, non di bandiere, dove cittadini, gruppi e movimenti partecipano alla pari.',
  'ticker_emoji' : '\U0001F41D',
  'ticker_tema'  : 'PROGETTO APE',
  'ticker_testo' : 'Nasce assembleapopolareecumenica.it, il sito dell’APE: una casa di tutti, senza simboli',
  'body'         : BODY_SITO_APE,
}

ART_STABILICUM_MILANO_OLD = {
  'slug'         : 'stabilicum-convegno-milano.html',
  'autore'       : 'pa',
  'data_iso'     : '2026-09-30',
  'data_human'   : '30 settembre 2026',
  'data_badge'   : '30 SETTEMBRE 2026',
  'lettura_min'  : 5,
  'categoria_hero': '\U0001F5F3\uFE0F Stabilicum',
  'og_image'     : 'images/anteprime/stabilicum-convegno-milano-anteprima.jpg',
  'h1'           : 'Stabilicum, allarme dei giuristi a Milano',
  'sottotitolo'  : 'Lunedì 28 settembre, alla Camera del Lavoro di Milano, più di trenta tra costituzionalisti, ex magistrati e giornalisti contro la nuova legge elettorale. Cosa hanno detto, e cosa scrive davvero il testo.',
  'meta_desc'    : 'Il convegno di Milano contro la nuova legge elettorale: le voci di Cuperlo, Gomez, Biondi, Giannini, Colombo e cosa dice davvero il testo.',
  'card_cat'     : 'STABILICUM',
  'card_title'   : 'Dalla parte della Costituzione: il convegno di Milano',
  'card_desc'    : 'Costituzionalisti ed ex magistrati contro la nuova legge elettorale. Le loro voci e, accanto, cosa dice davvero il testo: premio del 42%, preferenze, firme.',
  'ticker_emoji' : '\U0001F5F3\uFE0F',
  'ticker_tema'  : 'STABILICUM',
  'ticker_testo' : 'Dalla parte della Costituzione: il convegno di Milano contro la nuova legge elettorale',
  'body'         : BODY_STABILICUM_CONVEGNO_MILANO,
}

ART_APE_DOPO_IL_VOTO_OLD = {
  'slug'         : 'ape-dopo-il-voto-video.html',
  'autore'       : 'pa',
  'data_iso'     : '2026-09-26',
  'data_human'   : '26 settembre 2026',
  'data_badge'   : '26 SETTEMBRE 2026',
  'lettura_min'  : 7,
  'categoria_hero': '\U0001F41D Progetto APE',
  'og_image'     : 'images/anteprime/ape-dopo-il-voto-anteprima.jpg',
  'h1'           : 'E dopo il voto? La proposta APE spiegata',
  'sottotitolo'  : 'Si discute di come scegliere chi ci rappresenta, poco di cosa possono fare i cittadini dopo. In sei minuti, con i documenti: che cos’è l’Assemblea Popolare Ecumenica, com’è fatta e come funziona.',
  'meta_desc'    : 'E dopo il voto? Il video che spiega l’APE: cittadini sorteggiati su tre livelli, direttive a cui le istituzioni devono rispondere, referendum senza quorum.',
  'card_cat'     : 'PROGETTO APE — VIDEO',
  'card_title'   : 'E dopo il voto? La proposta APE spiegata',
  'card_desc'    : 'In sei minuti, con i documenti alla mano: cittadini sorteggiati, istituzioni obbligate a rispondere, referendum senza quorum. E i punti deboli che riconosciamo.',
  'ticker_emoji' : '\U0001F41D',
  'ticker_tema'  : 'PROGETTO APE',
  'ticker_testo' : 'E dopo il voto? Il video che spiega la proposta APE: che cos’è e come funziona',
  'body'         : BODY_APE_DOPO_IL_VOTO,
}

ART_SPANU_ANALFABETISMO_OLD = {
  'slug'         : 'spanu-analfabetismo-elettorale-crisi-partiti.html',
  'autore'       : 'spanu',
  'data_iso'     : '2026-09-19',
  'data_human'   : '19 settembre 2026',
  'data_badge'   : '19 SETTEMBRE 2026',
  'lettura_min'  : 5,
  'categoria_hero': '\U0001F4CB Resoconto — 18 settembre 2026',
  'og_image'     : 'images/organigramma/luigi-spanu.webp',
  'h1'           : 'Analfabetismo elettorale e crisi dei partiti',
  'sottotitolo'  : 'Luigi Spanu, portavoce nazionale di Partecipazione Attiva, al Comitato Iniziative Popolari: le due proposte del movimento &mdash; una legge per la democrazia interna ai partiti, e una piattaforma educativa contro l&rsquo;analfabetismo elettorale.',
  'meta_desc'    : 'Luigi Spanu, portavoce nazionale PA, al Comitato Iniziative Popolari: le due proposte del movimento contro la crisi dei partiti e l&rsquo;analfabetismo elettorale.',
  'card_cat'     : 'RIFORMA ELETTORALE',
  'card_title'   : 'Analfabetismo elettorale e crisi dei partiti',
  'card_desc'    : 'Luigi Spanu al Comitato Iniziative Popolari presenta le due proposte di PA: una legge per la democrazia interna ai partiti, e una piattaforma educativa contro l&rsquo;analfabetismo elettorale.',
  'ticker_emoji' : '\U0001F4CB',
  'ticker_tema'  : 'INIZIATIVE POPOLARI',
  'ticker_testo' : 'Spanu al Comitato Iniziative Popolari &mdash; le due proposte di PA contro la crisi dei partiti e l&rsquo;analfabetismo elettorale',
  'body'         : BODY_SPANU_ANALFABETISMO,
}

ART_REFERENDUM_EDUCAZIONE_AFFETTIVA_OLD = {
  'slug'         : 'referendum-educazione-affettiva-scuole.html',
  'autore'       : 'pa',
  'data_iso'     : '2026-09-10',
  'data_human'   : '10 settembre 2026',
  'data_badge'   : '10 SETTEMBRE 2026',
  'lettura_min'  : 4,
  'categoria_hero': '\U0001F4DA Scuola',
  'og_image'     : 'images/anteprime/referendum-educazione-affettiva-scuole-anteprima.jpg',
  'h1'           : 'Educazione affettiva a scuola: il referendum da firmare',
  'sottotitolo'  : 'Il Comitato \u00abS\u00ec Educazione Affettiva nelle scuole\u00bb chiede di abrogare la legge 104/2026 sul consenso informato. Non \u00e8 un\u2019iniziativa di Partecipazione Attiva: la sosteniamo e invitiamo a firmare. Si firma solo online, con SPID o CIE, entro fine settembre.',
  'meta_desc'    : 'Referendum per abrogare la legge 104/2026 sul consenso informato a scuola: come si firma, entro quando, e perch\u00e9 lo sosteniamo.',
  'card_cat'     : 'REFERENDUM \u2014 SCUOLA',
  'card_title'   : 'Educazione affettiva a scuola: firmiamo il referendum',
  'card_desc'    : 'Il Comitato \u00abS\u00ec Educazione Affettiva nelle scuole\u00bb chiede di cancellare la legge 104/2026. Non \u00e8 nostro: lo sosteniamo e invitiamo a firmare. Solo online con SPID o CIE, entro fine settembre.',
  'ticker_emoji' : '\u270D\uFE0F',
  'ticker_tema'  : 'SCUOLA',
  'ticker_testo' : 'Educazione affettiva a scuola &mdash; sosteniamo il referendum: si firma online con SPID entro fine settembre',
  'body'         : BODY_REFERENDUM_EDUCAZIONE_AFFETTIVA,
}

# ===========================================================================

GOLD = BASE + 'template.html'
IDX  = BASE + 'index.html'
SMP  = BASE + 'sitemap.xml'
TEMI = BASE + 'temi.json'
MAX_TICKER = 8   # tetto voci ticker (auto-pulizia delle piu' vecchie)

VIETATE = ['SIRE', 'Camera dei Deputati', 'luigi-spanu.jpg', 'Evento alla Camera', 'spanu-sire']

def build_articolo(a):
    nome, ruolo, foto = AUTORI[a['autore']]
    html = open(GOLD, encoding='utf-8').read()
    assert html.count('type=application/ld+json') == 0, 'GOLD ha schema fantasma'
    U = 'https://partecipazione-attiva.it/'
    html = re.sub(r'<title>[^<]*</title>', f"<title>{a['h1']} | {nome}</title>", html, 1)
    html = re.sub(r'<meta name="description" content="[^"]*">', f"<meta name=\"description\" content=\"{a['meta_desc']}\">", html, 1)
    html = re.sub(r'<meta property="og:title" content="[^"]*">', f"<meta property=\"og:title\" content=\"{a['h1']}\">", html, 1)
    html = re.sub(r'<meta property="og:description" content="[^"]*">', f"<meta property=\"og:description\" content=\"{a['meta_desc']}\">", html, 1)
    html = re.sub(r'<meta property="og:url" content="[^"]*">', f"<meta property=\"og:url\" content=\"{U}{a['slug']}\">", html, 1)
    html = re.sub(r'<link rel="alternate" hreflang="it" href="[^"]*">', f"<link rel=\"alternate\" hreflang=\"it\" href=\"{U}{a['slug']}\">", html, 1)
    html = re.sub(r'<link rel="canonical" href="[^"]*">', f"<link rel=\"canonical\" href=\"{U}{a['slug']}\">", html, 1)
    html = re.sub(r'<meta property="og:image" content="[^"]*">', f"<meta property=\"og:image\" content=\"{U}{a['og_image']}\">", html, 1)
    html = html.replace('</title>', '</title>' + f'<meta property="og:article:published_time" content="{a["data_iso"]}T00:00:00+02:00">', 1) if 'og:article:published_time' not in html else html
    # 🟥 Nel JSON-LD ci vanno i caratteri veri: Google legge &eacute; alla lettera
    #    (trappola pagata il 26/08/2026 su sette pagine, ripresa il 07/09/2026).
    schema = {"@context":"https://schema.org","@type":"NewsArticle","headline":html_mod.unescape(a['h1']),
              "description":html_mod.unescape(a['meta_desc']),"image":U+a['og_image'],"datePublished":a['data_iso'],
              "dateModified":a['data_iso'],
              "author":{"@type":"Person","@id":U+"organigramma.html#"+a['autore'],"name":nome,"jobTitle":ruolo,"url":U+"organigramma.html"},
              "publisher":{"@type":"Organization","name":"Partecipazione Attiva",
                           "logo":{"@type":"ImageObject","url":U+"LOGO-PA.webp"}},
              "mainEntityOfPage":U+a['slug']}
    html = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  '<script type="application/ld+json">'+json.dumps(schema, ensure_ascii=False)+'</script>',
                  html, flags=re.DOTALL, count=1)
    # BreadcrumbList: Home > {card_cat|Battaglie} > {h1}
    brc_mid = a.get('card_cat') or 'Battaglie'
    breadcrumb = {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":"Home","item":U},
        {"@type":"ListItem","position":2,"name":html_mod.unescape(brc_mid),"item":U+"battaglie.html"},
        {"@type":"ListItem","position":3,"name":html_mod.unescape(a['h1']),"item":U+a['slug']}]}
    html = html.replace('</head>',
        '<script type="application/ld+json">'+json.dumps(breadcrumb, ensure_ascii=False)+'</script></head>', 1)
    brc_mid = a.get('card_cat') or 'Battaglie'
    brc_vis = (f'<nav class="breadcrumb" aria-label="Percorso" style="max-width:820px;margin:0 auto;padding:14px 24px 0;'
               f'font-family:montserrat,sans-serif;font-size:.82em;color:#9c5b00">'
               f'<a href="index.html" style="color:#9c5b00;text-decoration:none">Home</a>'
               f' <span aria-hidden="true">&rsaquo;</span> '
               f'<a href="battaglie.html" style="color:#9c5b00;text-decoration:none">{brc_mid}</a>'
               f' <span aria-hidden="true">&rsaquo;</span> '
               f'<span style="color:#8a4e00">{a["card_title"]}</span></nav>')
    hero = (brc_vis + f'<div class="article-hero">\n  <div class="categoria">{a["categoria_hero"]}</div>\n'
            f'  <h1>{a["h1"]}</h1>\n  <p class="sottotitolo">{a["sottotitolo"]}</p>\n'
            f'  <div class="author-hero">\n    <img loading=lazy src="{foto}" alt="{nome} {ruolo} Partecipazione Attiva">\n'
            f'    <div class="author-hero-info">\n      <div class="nome">{nome}</div>\n'
            f'      <div class="ruolo">{ruolo} &mdash; Partecipazione Attiva</div>\n    </div>\n  </div>\n'
            f'  <div class="article-meta">\n    <span class="badge-pa">Partecipazione Attiva</span>\n'
            f'    <span>&#x1F4C5; {a["data_human"]}</span>\n    <span>&#x23F1; {a["lettura_min"]} minuti di lettura</span>\n  </div>\n</div>')
    body = a['body']
    if not body.lstrip().startswith('<article'):
        body = '<article class="article-wrap">\n' + body + '\n</article>'
    # link di condivisione corretti dentro il corpo (se l'autore non li mette)
    start = html.index('<div class="article-hero">')
    end   = html.index('</article>') + len('</article>')
    # il GOLD apre gia' il suo <main id="contenuto"> prima dell'hero: se lo
    # riaprissimo qui ne uscirebbero due annidati (id duplicato, HTML rotto).
    apre = '' if '<main id="contenuto">' in html[:start] else '<main id="contenuto">'
    chiude = '</main>' if apre else ''
    html  = html[:start] + apre + hero + '\n\n' + body + chiude + html[end:]
    # bonifica residui share GOLD
    for bad in ['u=https://partecipazione-attiva.it/spanu-sire.html', '%20https://partecipazione-attiva.it/spanu-sire.html']:
        html = html.replace(bad, bad.replace('spanu-sire.html', a['slug']))
    # rimuovi schema FAQ del GOLD (blocco JSON-LD FAQPage residuo, contiene stringhe vietate)
    import re as _re
    html = _re.sub(r'<script type="application/ld\+json">\s*\{[^<]*?FAQPage.*?</script>', '', html, flags=_re.DOTALL)
    html = html.replace('https://partecipazioneattiva.github.io/', U).replace('partecipazioneattiva.github.io', 'partecipazione-attiva.it')
    for _t,_v in [('{{TITLE}}',a['h1']),('{{H1}}',a['h1']),('{{META_DESC}}',a['meta_desc']),('{{SOTTOTITOLO}}',a['sottotitolo']),('{{CATEGORIA}}',a['categoria_hero']),('{{OG_IMAGE}}',U+a['og_image'])]:
        html = html.replace(_t,_v)
    return html

def check_articolo(path, vietate_ok=()):
    # vietate_ok: termini di VIETATE che in QUESTO articolo sono legittimi.
    # Serve quando l'articolo parla davvero del SIRE o della Camera: senza la
    # deroga il controllo anti-residui-GOLD boccia il testo giusto (19/08/2026).
    h = open(path, encoding='utf-8').read()
    errs = []
    if not h.rstrip().endswith('</html>'): errs.append('file troncato')
    if 'github.io' in h: errs.append('github.io presente')
    if 'type=application/ld+json' in h: errs.append('schema fantasma')
    for v in VIETATE:
        if v in vietate_ok: continue
        if v in h: errs.append(f'residuo GOLD: {v}')
    if h.count('<script type="application/ld+json">') != 2: errs.append('schema: attesi 2 blocchi (NewsArticle + BreadcrumbList)')
    return errs

BADGE = ('<span style="display:inline-block;background:#c0392b;color:#fff;font-size:0.69em;'
         'font-weight:900;letter-spacing:1px;text-transform:uppercase;padding:3px 10px;'
         'border-radius:50px;margin-bottom:6px;animation:pulse-live 1.2s infinite">Ultimo aggiornamento</span><br>')

def card_html(a):
    return (f'<a href="{a["slug"]}" data-pa-section="homepage-card" style="display:flex;align-items:stretch;'
            'border-radius:16px;overflow:hidden;background:rgba(255,255,255,.12);border:2px solid #ffd580;'
            'text-decoration:none;margin-bottom:14px;min-height:180px">'
            f'<img src="{a["og_image"]}" alt="{a["card_cat"]}" style="width:140px;min-height:180px;'
            'object-fit:cover;flex-shrink:0;display:block">'
            '<div style="padding:16px 18px;display:flex;flex-direction:column;justify-content:space-between"><div>'
            + BADGE +
            f'<span style="font-family:montserrat,sans-serif;font-size:.72em;font-weight:700;color:#ffd580;'
            f'letter-spacing:1px;text-transform:uppercase">{a["card_cat"]}</span>'
            f'<h3 style="font-family:montserrat,sans-serif;font-size:1em;font-weight:700;color:#fff;'
            f'margin:6px 0 8px;line-height:1.35">{a["card_title"]}</h3>'
            f'<p style="font-family:merriweather,serif;font-size:.82em;color:rgba(255,255,255,.82);'
            f'line-height:1.55;margin:0">{a["card_desc"]}</p></div>'
            f'<span style="font-family:montserrat,sans-serif;font-size:.75em;color:#ffd580;font-weight:700;'
            f'margin-top:10px">&#x1F195; {a["data_badge"]}</span></div></a>')

def pulisci_badge_vecchi(html, data_badge_oggi):
    # rimuove il badge rosso dalle card la cui data badge != oggi (regola: badge = solo giorno di pubblicazione)
    def repl(m):
        seg = m.group(0)
        if 'pulse-live' in seg and f'&#x1F195; {data_badge_oggi}' not in seg:
            seg = seg.replace(BADGE, '')
        return seg
    return re.sub(r'(?<![\'"])<a (?![^>]*data-pa-pin)[^>]*data-pa-section="homepage-card".*?</a>', repl, html, flags=re.DOTALL)

def aggiorna_index(a):
    html = open(IDX, encoding='utf-8').read()
    assert a['slug'] not in html, 'STOP: card gia presente (gia pubblicato?)'
    # 1) inserisci la nuova card PRIMA della prima card NON pinnata.
    #    Le card con data-pa-pin="1" (es. la Mappa) restano sempre in cima.
    m = re.search(r'(?<![\'"])<a (?![^>]*data-pa-pin)[^>]*data-pa-section="homepage-card"', html)  # lookbehind: salta la card dentro la stringa JS del feed APE (bug 10/10/2026)
    assert m, 'STOP: nessuna card homepage trovata'
    pos = m.start()
    html = html[:pos] + card_html(a) + html[pos:]
    # 2) regola badge: togli il badge dalle card di giorni diversi da oggi
    html = pulisci_badge_vecchi(html, a['data_badge'])
    # 3) guardia (11/10/2026): la card deve comparire UNA volta e FUORI da ogni <script> (il 10/10 era finita nel modello del feed APE
    #    ed e' stata stampata una volta per ogni novita'). Se il modello cambia tipo di apice il filtro sopra non basta: qui si ferma tutto.
    occ = [m.start() for m in re.finditer(r'href=["\']' + re.escape(a['slug']) + r'["\']', html)]
    assert len(occ) == 1, f"STOP: la card {a['slug']} compare {len(occ)} volte in index.html (deve essere 1)"
    assert html.rfind('<script', 0, occ[0]) <= html.rfind('</script>', 0, occ[0]), 'STOP: la card e\' finita DENTRO uno <script> (modello del feed)'
    open(IDX, 'w', encoding='utf-8').write(html)

def aggiorna_temi(a):
    # inserisce la voce del nuovo articolo in cima a temi.json, dedup per tema, tetto MAX_TICKER
    try:
        d = json.load(open(TEMI, encoding='utf-8'))
    except FileNotFoundError:
        d = {'voci': []}
    voci = [v for v in d.get('voci', []) if v.get('tema') != a['ticker_tema']]  # dedup per tema
    voci.insert(0, {'emoji': a['ticker_emoji'], 'tema': a['ticker_tema'], 'testo': a['ticker_testo']})
    d['voci'] = voci[:MAX_TICKER]   # in cima + auto-pulizia
    json.dump(d, open(TEMI, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    return f"temi.json: voce '{a['ticker_tema']}' in cima ({len(d['voci'])}/{MAX_TICKER} voci)"

def aggiorna_sitemap(a):
    sm = open(SMP, encoding='utf-8').read()
    if a['slug'] in sm:
        return 'sitemap: gia presente'
    row = f'<url><loc>https://partecipazione-attiva.it/{a["slug"]}</loc><lastmod>{a["data_iso"]}</lastmod></url>'
    assert sm.count('</urlset>') == 1, 'STOP: </urlset> non singolo'
    open(SMP, 'w', encoding='utf-8').write(sm.replace('</urlset>', row + '\n</urlset>', 1))
    return 'sitemap: url aggiunto'

def aggiorna_trascrizioni(a):
    """Mette in pagina la trascrizione dei video, cosi' e' cercabile anche
    quello che viene detto a voce. Va PRIMA di aggiorna_ricerca: se l'indice
    si costruisse prima, la trascrizione appena inserita resterebbe fuori.
    Serve un video/NOME.txt accanto a video/NOME.mp4 (si genera con
    vtrascrivi, vedi MANUALE_VIDEO)."""
    import subprocess
    r = subprocess.run([sys.executable, BASE + '_tools/trascrizioni_ricerca.py',
                        '--applica'], capture_output=True, text=True)
    if r.returncode != 0:
        return f'trascrizioni: NON aggiornate - rilancia _tools/trascrizioni_ricerca.py --applica'
    n = re.search(r'trascrizioni in pagina:\s*(\d+)', r.stdout)
    senza = re.search(r'video senza trascrizione \((\d+)\)', r.stdout)
    msg = f'trascrizioni: {n.group(1) if n else "?"} in pagina'
    if senza:
        msg += f' ({senza.group(1)} video ancora senza .txt: lancia vtrascrivi)'
    return msg


def aggiorna_ricerca(a):
    """Rigenera l'indice Pagefind: senza, l'articolo appena pubblicato non e'
    cercabile. Prima del 26/07/2026 si rigenerava a mano e l'indice era fermo
    da 23 giorni. Dura ~0,1s, non c'e' motivo di rimandarlo al push."""
    import subprocess
    r = subprocess.run([sys.executable, BASE + '_tools/costruisci_ricerca.py'],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return f'ricerca: NON aggiornata ({r.stderr.strip()[:120] or "errore"}) - rilancia _tools/costruisci_ricerca.py'
    n = re.search(r'pagine indicizzate:\s*(\d+)', r.stdout)
    return f'ricerca: indice rigenerato ({n.group(1) if n else "?"} pagine)'


def main():
    a = ART
    out = BASE + a['slug']
    assert not os.path.exists(out), f'STOP: {a["slug"]} esiste gia'
    html = build_articolo(a)
    open(out, 'w', encoding='utf-8').write(html)
    errs = check_articolo(out, a.get('vietate_ok', ()))
    assert not errs, 'CHECK FALLITI: ' + '; '.join(errs)
    print(f'OK articolo: {a["slug"]} ({len(html)} char) - 8 check superati')
    aggiorna_index(a)
    print('OK index.html: card in cima + badge per-data')
    # controllo del RISULTATO come lo vede il visitatore (11/10/2026: card doppie nella home): se fallisce, ci si ferma qui
    r = subprocess.run(['/opt/homebrew/bin/python3.14', BASE + 'controllo_home.py'], capture_output=True, text=True)
    assert r.returncode == 0, 'STOP: controllo_home.py ha trovato un difetto nella home:\n' + r.stdout[-600:] + r.stderr[-300:]
    print('OK controllo_home.py: home senza doppioni')
    print('OK ' + aggiorna_temi(a))
    print('OK ' + aggiorna_sitemap(a))
    print('OK ' + aggiorna_trascrizioni(a))
    print('OK ' + aggiorna_ricerca(a))
    print('--- FATTO in locale. NON e\' ancora online. ---')
    print('--- ORA: git status, poi MOSTRA a Fernando cosa andrebbe online e aspetta il suo "ok, pubblica". ---')
    print('--- Il push si lancia SOLO dopo il suo ok (CLAUDE.md regola A). ---')
    print('--- Quando lo lanci, aggiungi anche: pagefind/ (indice di ricerca appena rigenerato) ---')

if __name__ == '__main__':
    main()
