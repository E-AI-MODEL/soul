from pathlib import Path
from html import escape
dist=Path(__file__).resolve().parents[1]/'dist'
def out(path,body,title,active=None):
 nav=[('/wereld/','Wereld'),('/dieren/','Vrienden'),('/verhalen/','Prentenboek')]
 links=''.join(f'<a href="{href}"'+(' aria-current="page"' if href==active else '')+f'>{label}</a>' for href,label in nav)
 body=body.replace('<main','<main id="reader-main" tabindex="-1"',1)
 opening='''<div class="soul-opening" id="soul-opening" hidden inert><picture class="soul-opening-art" aria-hidden="true"><img data-src="/assets/reader/four-friends-landscape-320.webp" data-mobile="/assets/reader/four-friends-portrait-270.webp" alt=""></picture><span class="soul-opening-glow" aria-hidden="true"></span><span class="soul-opening-name" aria-hidden="true">SOUL</span><button type="button" class="soul-opening-skip">Meteen beginnen</button></div><script defer src="/assets/reader-opening.js"></script>''' if path=='index.html' else ''
 extras='<link rel="stylesheet" href="/assets/book.css"><script defer src="/assets/book.js"></script>' if active=='/verhalen/' else ''
 html=f'''<!doctype html><html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="theme-color" content="#132624"><title>{escape(title)} · SOUL</title><link rel="stylesheet" href="/assets/site.css"><link rel="stylesheet" href="/assets/reader-shell.css"><script defer src="/assets/site.js"></script>{extras}<meta name="description" content="Ontdek de avontuurlijke wereld van Stoffel, Otis, Uliya en Lio."></head><body>{opening}<a class="soul-skip" href="#reader-main">Naar de inhoud</a><div class="shell"><header class="soul-header"><a href="/" class="soul-brand" aria-label="SOUL, startpagina"><svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="M16 1.5c1.9 8.5 4.7 12.2 14.5 14.5-9.8 2.3-12.6 6-14.5 14.5C14.1 22 11.3 18.3 1.5 16 11.3 13.7 14.1 10 16 1.5Z" fill="currentColor"/><circle cx="16" cy="16" r="3" fill="#102a2a"/></svg>SOUL</a><nav class="soul-nav" aria-label="Hoofdnavigatie">{links}</nav></header>{body}<footer class="soul-footer"><a href="/">SOUL · Naar het begin</a><span>Stoffel · Otis · Uliya · Lio</span></footer></div></body></html>'''
 p=dist/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(html)
out('index.html','''<main class="soul-home">
<section class="soul-start" aria-labelledby="soul-title">
 <div class="soul-start-copy">
 <p class="soul-byline">Een wereld om te ontdekken</p>
 <h1 id="soul-title">Vier vrienden.<br>Eén wereld.</h1>
 <p>Ga met Stoffel, Otis, Uliya en Lio op ontdekking.</p>
 <div class="soul-actions"><a class="soul-cta" href="/wereld/">Ga op avontuur <span aria-hidden="true">→</span></a>
 <a class="soul-text-link" href="/dieren/">Ontmoet de vrienden <span aria-hidden="true">›</span></a></div>
 </div>
 <picture class="soul-art">
 <source media="(max-width:700px)" srcset="/assets/reader/four-friends-portrait-480.webp 480w, /assets/reader/four-friends-portrait-864.webp 864w" sizes="(max-width:460px) 92vw, 420px">
 <img src="/assets/reader/four-friends-landscape-1536.webp" srcset="/assets/reader/four-friends-landscape-640.webp 640w, /assets/reader/four-friends-landscape-1536.webp 1536w" sizes="(max-width:700px) 92vw, 62vw" width="1536" height="864" alt="Stoffel de schildpad, Otis de otter, Uliya de uil en Lio de leeuw kijken samen naar een gouden vlinder aan het water." fetchpriority="high">
 </picture>
</section>
<section class="soul-land-entry" aria-labelledby="soul-land-title">
 <picture class="soul-art"><img src="/assets/reader/world-panorama-1536.webp" srcset="/assets/reader/world-panorama-768.webp 768w, /assets/reader/world-panorama-1536.webp 1536w" sizes="(max-width:700px) 90vw, 60vw" width="1536" height="1024" alt="Het landschap van SOUL: blauwe zee, groene bossen, bergen, een kronkelende rivier en de vulkaan." loading="lazy"></picture>
 <div><h2 id="soul-land-title">Waar wil jij heen?</h2><p>Volg de rivier, dwaal door het bos of reis naar de bergen.</p><a class="soul-text-link" href="/wereld/">Bekijk de wereld <span aria-hidden="true">→</span></a></div>
</section>
<section class="soul-story-entry" aria-labelledby="soul-story-title">
 <div><h2 id="soul-story-title">Schuif aan bij het vuur.</h2><p>Kijk, vertel en blader door de avonturen van de vier vrienden.</p><a class="soul-cta" href="/verhalen/">Open het prentenboek <span aria-hidden="true">→</span></a></div>
 <picture class="soul-art"><img src="/assets/campfire.webp" alt="De vrienden zitten bij het kampvuur onder de sterren." loading="lazy"></picture>
</section>
</main>''','Een wereld om te ontdekken')
places=[('tualu','Tualu','Ver in de zee ligt Tualu. De wereldkaart laat zien dat je per walvis in enkele dagen naar het vasteland kunt reizen.','map'),
('kamp-otterstroom','Kamp Otterstroom','Langs het water, tussen de bomen, liggen speelplekken en watervallen. Kijk naar de otter die in het water springt.','camp'),
('spar-van-uliya','Spar van Uliya','Tussen de bomen van het uitgestrekte bos ligt de Spar van Uliya. Hier kun je rustig kijken en luisteren.','owlscene'),
('borealis','Vlaktes van Borealis','Een groot open landschap met bergen in de verte, de rivier en de Koningsboom.','map'),
('eloria','Nevelwouden van Eloria','Tussen de dichtbeboste heuvels hangt mist.','map'),
('sculptor','Gletsjer van Sculptor','Sneeuwwitte bergtoppen liggen tussen Eloria en de Rotsbogen van Grus.','map'),
('grus','Rotsbogen van Grus','Tussen de bergen staat een grote stenen boog. Wat zou er aan de andere kant liggen?','map'),
('moeras','Vergeten Moeras','In het midden van de kaart zie je een drassige plek met kale bomen.','map'),
('runevaar','Runevaar','Rode ravijnen liggen onder een hemel vol sterren.','map'),
('berg-en-dal','Berg en Dal','Tussen de bergen liggen meren en watervallen. Kun je de rivier volgen tot aan zee?','map'),
('koningsboom','Koningsboom','Een grote boom staat midden in de vlakte, vlak bij de rivier.','map'),
('telios','Telios','Een rokende vulkaan staat ten zuiden van Berg en Dal.','map')]
def place_cards(q):return ''.join(f'<a class="route-card" href="/wereld/{slug}/"><strong>{name}</strong><span>→</span></a>' for slug,name,desc,image in q)
out('wereld/index.html',f'''<main class="page"><div class="page-head"><div><div class="eyebrow">Ga op ontdekking</div><h1>De wereld van SOUL</h1></div><p>Van Tualu tot de ravijnen van Runevaar. Kies waar je heen wilt.</p></div><div class="map-window" id="mapWindow"><img src="/assets/map.webp" alt="Wereldkaart van SOUL met alle landschappen" fetchpriority="high"><span class="map-hint" id="mapHint">Vergroot de kaart met +</span><div class="map-tools"><button id="zoomOut" aria-label="Uitzoomen">−</button><button id="zoomIn" aria-label="Inzoomen">+</button><button id="resetMap" aria-label="Hele kaart">↺</button></div></div><div class="route-list">{place_cards(places[:4])}</div><details class="other-places"><summary>Meer plekken op de kaart</summary><div class="route-list">{place_cards(places[4:])}</div></details></main>''','De wereld','/wereld/')
for slug,name,desc,image in places:
 out(f'wereld/{slug}/index.html',f'<main class="artpage"><img src="/assets/{image}.webp" alt="{name}: de wereld van SOUL"'+(' style="object-fit:contain"' if image=='map' else '')+f' fetchpriority="high"><div><div class="eyebrow">De wereld van SOUL</div><h1>{name}</h1><p>{desc}</p><div class="actions"><a class="primary" href="/wereld/">Verder ontdekken →</a><a class="secondary" href="/verhalen/">Bekijk de kijkplaten</a></div></div></main>',name,'/wereld/')
chars=[('stoffel','Stoffel','De schildpad','allfour','58% 70%','Stoffel draagt een bijzonder schild. Kijk goed: herken jij de zon en acht planeten op zijn schild?'),('otis','Otis','De otter','camp','60% 54%','Otis is nieuwsgierig, vrolijk en zorgzaam. Bij het water ontdekt hij steeds iets nieuws. Zijn lievelingssteen draagt hij dicht bij zich.'),('uliya','Uliya','De uil','owlscene','65% 48%','Uliya is een nieuwsgierige uil met een roze bloem achter haar oor. Tussen de takken in het bos is er tijd om aandachtig te kijken.'),('lio','Lio','De leeuw','lionstars','49% 62%','Lio is een jonge leeuw, vrolijk en nieuwsgierig. Onder de sterren is de wereld groter dan hij zich kan voorstellen.')]
cards=''.join(f'<a class="friend" href="/dieren/{id}/"><img src="/assets/{image}.webp" alt="{name} in SOUL" style="object-position:{pos}" loading="lazy"><div class="caption"><div><small>{type}</small><h2>{name}</h2></div><span>→</span></div></a>' for id,name,type,image,pos,desc in chars)
out('dieren/index.html',f'<main class="page"><div class="page-head"><div><div class="eyebrow">Ontmoet elkaar</div><h1>De vier vrienden</h1></div><p>Iedereen heeft zijn eigen verhaal. Met wie ga jij op avontuur?</p></div><div class="friends">{cards}</div></main>','De vier vrienden','/dieren/')
for id,name,type,image,pos,desc in chars:
 out(f'dieren/{id}/index.html',f'<main class="artpage"><img src="/assets/{image}.webp" alt="{name} in zijn verhaalwereld" style="object-position:{pos}" fetchpriority="high"><div><div class="eyebrow">{type}</div><h1>{name}</h1><p>{desc}</p><div class="actions"><a class="primary" href="/wereld/">Naar de wereld →</a><a class="secondary" href="/dieren/">De andere vrienden</a></div></div></main>',name,'/dieren/')
out('verhalen/index.html',"""<main class="page reader-page">
  <header class="reader-intro">
    <div><p class="eyebrow">Kijk en vertel</p><h1>Het prentenboek</h1></div>
    <p>Blader door zes kijkplaten en ontdek de wereld van SOUL.</p>
  </header>
  <section class="picture-book" id="readingBook" aria-label="Prentenboek"><div class="book-spread" id="readingSpread">
    <div class="book-cover">
      <div class="reading-stage" id="readingArt" role="group" aria-label="Kijkplaat. Veeg om een bladzijde om te slaan.">
        <img id="readingImage" src="/assets/campfire.webp" alt="Dieren rond een kampvuur onder de sterren" fetchpriority="high" draggable="false">

      </div>
      <span class="book-ribbon" aria-hidden="true"></span>
    </div>
    <div class="reading-copy">
      <p class="reading-kicker">Een kijkverhaal</p>
      <h2 id="readingTitle">Rond het vuur</h2>
      <p class="reading-description" id="readingText">Verschillende dieren zitten dicht bij elkaar, onder de sterren.</p>
    </div>
    <div class="reading-shadow" id="readingShadow" aria-hidden="true"></div>
    <canvas class="full-leaf paper-leaf" id="readingLeaf" aria-hidden="true"></canvas>
    </div>
    <div class="reading-navigation">
      <div class="reading-progress" aria-hidden="true"><span id="readingProgress"></span></div>
      <div class="reading-controls">
        <button id="readingPrev" type="button" aria-label="Vorige bladzijde" disabled><span aria-hidden="true">‹</span> Vorige</button>
        <span id="readingCount" class="reading-count" aria-hidden="true">1 / 6</span>
        <button id="readingNext" type="button" aria-label="Volgende bladzijde">Volgende <span aria-hidden="true">›</span></button>
      </div>
      <p class="reading-hint">Tik op Volgende of veeg over de kijkplaat.</p>
      <p class="reader-visually-hidden" id="readingStatus" role="status" aria-live="polite" aria-atomic="true"></p>
    </div>
  </section>
  <noscript><p class="reading-nojs">De eerste kijkplaat blijft zichtbaar. Schakel JavaScript in om verder te bladeren.</p></noscript>
</main>""",'Het prentenboek','/verhalen/')
out('404.html','<main class="page"><div class="page-head"><div><h1>Een andere weg</h1><p>Deze plek staat niet op onze kaart.</p></div></div><a class="primary" href="/">Terug naar SOUL →</a></main>','Een andere weg')
# No raw reference sheets or unneeded prototypes in published directory.
