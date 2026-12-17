// Original vector illustration. All labels use textContent, no external requests.
const style = `
:host{display:block;container-type:inline-size;font:14px system-ui,sans-serif;color:var(--primary-text-color,#123750)}
*{box-sizing:border-box}
ha-card{display:block;overflow:hidden;border:1px solid #83abc739;border-radius:23px;background:var(--card-background-color,#fff);box-shadow:0 6px 24px #2449600a;color:inherit}
main{display:grid;grid-template-columns:1.38fr 1fr;align-items:center}
.art{position:relative;overflow:hidden;align-self:stretch;min-height:300px;aspect-ratio:600/380;width:100%;height:100%;background:var(--sky)}
svg{display:block;width:100%;height:100%;position:absolute;inset:0}
.info{padding:22px 25px;min-width:0}
.top,footer,.line{display:flex;align-items:center;justify-content:space-between;gap:9px;flex-wrap:wrap}
.brand{font-weight:800;font-size:11px;letter-spacing:2px;color:var(--secondary-text-color,#507288)}
#state{padding:6px 11px;border-radius:22px;background:#e0f4fa;color:#115978;font-size:12px;font-weight:720}
#message{font-size:clamp(19px,2.55cqw,29px);line-height:1.15;letter-spacing:-.65px;margin:18px 0 7px;font-weight:735;text-wrap:balance}
#date,small,footer{font-size:12px;color:var(--secondary-text-color,#527185)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:17px 0 10px}
.metric{border-radius:14px;padding:10px 13px;background:#6aa1c410}
.metric:nth-child(1){background:#209bb51a}
.metric:nth-child(2){background:var(--tint)}
.metric b{display:block;font-weight:650;font-variant-numeric:tabular-nums;font-size:clamp(20px,2.6cqw,27px);letter-spacing:-.6px;margin-top:2px}
.metric small{font-size:12px;font-weight:540;color:inherit;opacity:.82}
.line{font-size:12px;font-weight:550}
footer{border-top:1px solid #88acca42;padding:13px 20px;justify-content:flex-start;gap:10px 20px}
#usage{flex:1;min-width:110px;height:5px;border-radius:5px;background:#7398b227;overflow:hidden}
#bar{height:100%;background:#12a6a5;border-radius:5px}
#notice{background:#fff0d6;color:#894506;font-weight:650;padding:11px 20px}
#notice:empty{display:none}
#rotor{transform-origin:157px 210px}
.run #rotor{animation:spin 1.55s linear infinite}
#led{fill:#8195a5}.run #led{fill:#49f2bc}.fault #led{fill:#ff6255}
#ripple{animation:wave 5s ease-in-out infinite alternate}
#drop{animation:bob 3.4s ease-in-out infinite alternate}
#cloud{animation:drift 6s ease-in-out infinite alternate}
#snow,#heat,#cool,#sleep,#steam{display:none}
.winter #sleep,.defrost #snow,.heating #heat,.cooling #cool,.warmer #steam{display:block}
#steam{animation:rise 2.5s ease-in-out infinite}
@keyframes spin{to{transform:rotate(360deg)}}@keyframes bob{to{transform:translateY(5px)}}@keyframes wave{to{transform:translateX(11px)}}@keyframes drift{to{transform:translateX(-9px)}}@keyframes rise{0%{opacity:0;transform:translateY(6px)}50%{opacity:.8}100%{opacity:0;transform:translateY(-8px)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
@container(max-width:840px){main{grid-template-columns:1fr}.art{min-height:0;aspect-ratio:600/380}.info{padding:16px 18px}#message{margin-top:12px;font-size:22px}.grid{margin:12px 0}footer{gap:8px 12px;padding:12px 18px}#usage{min-width:50px}}
`;

function face(x,y,hot) {
  return `<g transform="translate(${x} ${y})" stroke="#113d57" stroke-width="4.5" stroke-linecap="round" fill="none">
    <path d="${hot?'M-23 -2q5 -9 10 0m26 0q5 -9 10 0':'M-17 -6v6m34 -6v6'}"/>
    <path d="${hot?'M-8 6q8 14 16 0Z':'M-7 8q7 6 14 0'}" fill="${hot?'#ff8067':'none'}"/>
    <path stroke="#ff9785" stroke-width="6" opacity=".85" d="M-28 6h5m46 0h5"/>
  </g>`;
}

function landscape(diff) {
  const blades=Array.from({length:7},(_,i)=>`<path transform="rotate(${i*360/7} 157 210)" d="M153 208Q124 184 142 165Q158 158 176 166Q159 176 163 208Z" fill="url(#blade)"/>`).join('');
  const trees=[[-4,212,1.3],[30,214,.9],[71,207,1],[297,218,.91],[327,214,.62],[554,222,1.15],[584,227,1.5]].map(([x,y,s])=>`<g transform="translate(${x} ${y}) scale(${s})"><path fill="#146769" d="M-3 0v-22h-26l14-24h-8l14-24h-6L0-104 16-70h-7l14 24h-9l15 24H3V0"/><path fill="#299488" d="M0-104V-22h-29l14-24h-8l14-24h-6Z"/></g>`).join('');
  return `<svg viewBox="0 0 600 380" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
  <defs>
    <linearGradient id="sky" x2="0" y2="1"><stop stop-color="var(--sky)"/><stop offset="1" stop-color="var(--horizon)"/></linearGradient>
    <linearGradient id="water" x2="0" y2="1"><stop stop-color="#3cd4da"/><stop offset="1" stop-color="#1479b5"/></linearGradient>
    <linearGradient id="blade" x2="1" y2="1"><stop stop-color="#89aebb"/><stop offset="1" stop-color="#234459"/></linearGradient>
    <linearGradient id="body" x2=".2" y2="1"><stop stop-color="#fff"/><stop offset="1" stop-color="#c4d6e1"/></linearGradient>
  </defs>
  <rect width="600" height="260" fill="url(#sky)"/>
  <circle cx="112" cy="89" r="58" fill="#fff" opacity=".21"/><circle cx="112" cy="89" r="41" fill="var(--sun)"/>
  <path d="M0 164L82 112 141 149 228 64 327 161 368 124 460 196 555 117 600 160V268H0" fill="#779fbd"/>
  <path d="M168 123L228 64 290 125 246 103 234 119 216 96 200 118 195 108Z" fill="#f7ffff"/>
  <path d="M0 129Q96 99 194 180T417 175Q537 120 600 146V243H0" fill="#4c9298"/>
  <path d="M0 182Q108 155 252 199T600 173V240H0" fill="#3eaa98"/>
  ${trees}
  <path fill="#fff5de" d="M0 218H600V380H0Z"/>
  <path fill="#d9bc9a" d="M0 228H600V380H0Z"/>
  <path stroke="#b99679" stroke-width="2" d="M0 250H600M0 277H600M0 311H600M0 356H600M30 228L0 283M125 228L74 380M250 228L225 380"/>
  <path d="M610 224H382Q338 224 315 258L198 390H610Z" fill="#fffdf6"/>
  <path d="M610 235H388Q352 235 331 264L228 390H610Z" fill="#17688a"/>
  <path d="M610 248H390Q354 248 334 272L244 390H610Z" fill="url(#water)"/>
  <g id="ripple" stroke="#d1ffff" stroke-linecap="round" stroke-width="4" opacity=".65" fill="none">
  <path d="M345 281h38m-65 24h26m-33 36h82m-32 13h26m111-77h32m-9 16h48m-82 45h60m-7 16h43"/>
  <ellipse cx="444" cy="303" rx="72" ry="13"/></g>
  <ellipse cx="178" cy="293" rx="125" ry="15" fill="#805d50" opacity=".26"/>
  <path stroke="#475366" stroke-width="12" d="M103 272v20m148-20v20"/>
  <rect x="98" y="132" width="197" height="149" rx="14" fill="#829eaf"/>
  <path fill="#f1ffff" d="M76 146l29-14h176l-22 14z"/>
  <rect x="67" y="140" width="205" height="145" rx="12" fill="url(#body)"/>
  <path d="M279 157v104m7-106v104" stroke="#557890" stroke-width="3"/>
  <circle cx="157" cy="210" r="60" fill="#42617a"/><circle cx="157" cy="210" r="55" fill="#112e40"/>
  <g id="rotor">${blades}</g>
  <g fill="none" stroke="#aac5cd" stroke-width="1.2" opacity=".63">${[18,27,36,45,52].map(r=>`<circle cx="157" cy="210" r="${r}"/>`).join('')}<path d="M157 155v110m-55-55h110m-94-39 78 78m0-78-78 78"/></g>
  <circle cx="157" cy="210" r="11" fill="#aec7cf"/><circle cx="157" cy="210" r="7" fill="#476378"/>
  <rect x="225" y="162" width="34" height="19" rx="5" fill="#173b53"/><circle id="led" cx="235" cy="171" r="4"/>
  <path id="heat" stroke="#fa753e" stroke-width="4" fill="none" stroke-linecap="round" d="M227 235q-5-6 0-12t0-12m12 24q-5-6 0-12t0-12m12 24q-5-6 0-12t0-12"/>
  <path id="cool" d="M239 202q-22 32 0 32t0-32" fill="#1785cc"/>
  <path id="snow" stroke="#168dc1" stroke-width="4" d="M240 204v36m-16-27 32 18m0-18-32 18"/>
  <g id="sleep" fill="#214f72" font-family="system-ui" font-weight="800"><text x="244" y="122" font-size="18">z</text><text x="259" y="106" font-size="23">z</text><text x="277" y="88" font-size="29">Z</text></g>
  <g id="cloud"><path d="M395 134C342 134 345 78 382 78C391 34 456 26 477 72C526 55 550 130 498 134Z" fill="#dcf5ff"/>
  <path d="M394 126C352 126 345 82 386 79C398 26 465 36 475 80C521 57 545 126 496 126Z" fill="#fff"/>
  ${face(440,98,diff<0)}</g>
  <g id="steam" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"><path d="M390 246q-10-10 0-19t0-18m114 37q10-10 0-19t0-18"/></g>
  <g id="drop"><path d="M444 189C431 214 394 243 394 265C394 326 494 326 494 265C494 241 456 212 444 189Z" fill="#168ed3" stroke="#e3ffff" stroke-width="5"/>
  <path d="M444 195C426 222 399 243 399 261C399 304 488 304 488 261C488 241 454 210 444 195Z" fill="#72e6f6"/>
  <path d="M414 249q3-9 13-18" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round"/>
  ${face(444,265,diff>0)}</g>
  <g fill="#fff" stroke="#fff" stroke-width="3" stroke-linecap="round"><path d="M433 160h22m-22 9h22" opacity="${diff===0?1:0}"/></g>
  </svg>`;
}

function describe(s,en=false,now=Date.now()){
  const yes=k=>s[k]==='on', winter=yes('winter'), online=yes('online');
  const time=Date.parse(s.lastReading), age=now-time;
  const live=s.winter!=='unavailable'&&!winter && online && yes('recent') && age>=-120000 && age<=1200000;
  const val=k=>{const raw=s[live?k:'last'+k];return raw!=null&&String(raw).trim()!==''&&Number.isFinite(+raw)?+raw:null};
  const [water,air,out,target]=['waterInTemperature','ambientTemperature','waterOutTemperature','targetTemperature'].map(val);
  const diff=water==null||air==null?null:Math.round((water-air)*10)/10;
  const degree=v=>v==null?'—':v.toFixed(1).replace('.',en?'.':',')+' °C';
  const tr=(fr,eng)=>en?eng:fr;
  const message=diff==null?tr('Comparaison indisponible','No comparison available'):
    diff===0?tr('Eau et air à égalité','Water and air are equal'):
    (diff>0?tr('Eau plus chaude de ','Water warmer by '):tr('Air plus chaud de ','Air warmer by '))+degree(Math.abs(diff));
  const run=live&&yes('isOn')&&!yes('isDefrosting')&&!yes('fault');
  const mode=run&&['heating','cooling'].includes(s.mode)?s.mode:'';
  const status=winter?tr('Hivernage','Winter mode'):!online?(s.online==='off'?tr('Hors ligne','Offline'):tr('Indisponible','Unavailable')):
    !live?tr('En attente','Waiting'):yes('fault')?tr('Alarme','Alarm'):yes('isDefrosting')?tr('Dégivrage','Defrosting'):
    run?({heating:tr('Chauffage','Heating'),cooling:tr('Refroidissement','Cooling')}[mode]||tr('En marche','On')):
    s.isOn==='off'?tr('À l’arrêt','Off'):tr('État inconnu','Unknown');
  const palette=air===null?['#acc0cd','#e3e9e9','#e9eeee']:air<5?['#8ba9e3','#eefaff','#fffbe3']:air<15?['#74c4f2','#ddf6ff','#fff6cf']:air<23?['#67d6da','#fff5c7','#fff2a0']:air<30?['#ffbc80','#fff0c9','#fff18d']:['#ff8979','#ffe5a3','#ffed83'];
  return {live,winter,run,mode,status,palette,message,diff,time,values:[water,air,out,target].map(degree)};
}

class PacScene extends HTMLElement{
  constructor(){super();this.attachShadow({mode:'open'})}
  setConfig(config){this.config=config;this.key=null;this.render()}
  getCardSize(){return 7}
  getGridOptions(){return {columns:'full',rows:'auto'}}
  connectedCallback(){this.render();this.timer=setInterval(()=>this.render(),30000)}
  disconnectedCallback(){clearInterval(this.timer)}
  set hass(h){this.h=h;this.render()}
  render(){
    if(!this.h||!this.config)return;
    const en=this.config.language==='en',tr=(f,e)=>en?e:f;
    const s=Object.fromEntries(Object.entries(this.config.entities).map(([k,id])=>[k,this.h.states[id]?.state]));
    const d=describe(s,en),key=JSON.stringify([s,d.live,en]);
    if(key===this.key)return;
    this.key=key;
    const root=this.shadowRoot;
    const labels=[tr('Entrée eau','Water inlet'),tr('Air extérieur','Outdoor air'),tr('Sortie eau','Water outlet'),tr('Consigne','Setpoint')];
    root.innerHTML=`<style>${style}</style><ha-card>
      <main><div class="art">${landscape(d.diff)}</div>
      <div class="info"><div class="top"><span class="brand">POLYCONNECT</span><span id="state"></span></div>
      <div id="message" role="status"></div><div id="date"></div>
      <div class="grid">${labels.map((label,i)=>`<div class="metric"><small>${label}</small><b id="v${i}"></b></div>`).join('')}</div>
      <div class="line"><span id="connection"></span><span id="flow"></span></div></div></main>
      <div id="notice"></div><footer><span id="calls"></span><div id="usage"><div id="bar"></div></div><span id="expires"></span></footer>
    </ha-card>`;
    const el=id=>root.getElementById(id),put=(id,text)=>{el(id).textContent=text};
    const box=root.querySelector('ha-card');
    box.className=[d.run?'run':'',d.mode,d.winter?'winter':'',d.live&&s.isDefrosting==='on'?'defrost':'',d.live&&s.fault==='on'?'fault':'',d.diff>0?'warmer':''].join(' ');
    ['sky','horizon','sun'].forEach((name,i)=>box.style.setProperty('--'+name,d.palette[i]));
    if(d.live&&s.fault==='on')el('state').style.cssText='color:#9d293d;background:#ffe5e4';
    box.style.setProperty('--tint',d.palette[0]+'2b');
    const fmt=(v,clock)=>Number.isFinite(v)?new Intl.DateTimeFormat(en?'en-GB':'fr-FR',{dateStyle:'medium',...(clock?{timeStyle:'short'}:{}),timeZone:this.h.config?.time_zone||'UTC'}).format(v):'—';
    put('state',d.status);put('message',d.message);
    put('date',(d.live?tr('En direct','Live'):tr('Dernier relevé mémorisé','Last saved reading'))+' · '+fmt(d.time,true));
    d.values.forEach((v,i)=>put('v'+i,v));
    put('connection',s.online==='on'?tr('Connecté','Connected'):s.online==='off'?tr('Déconnecté','Disconnected'):tr('Connexion inconnue','Link unknown'));
    put('flow',d.winter?tr('Lecture horaire','Hourly polling'):!d.live?tr('Commandes bloquées','Controls locked'):s.isFlowing==='on'?tr('Débit détecté','Water flow'):s.isFlowing==='off'?tr('Sans débit','No flow'):'');
    put('notice',[d.live&&s.fault==='on'?tr('Alarme active · Voir Polyconnect','Active alarm · Check Polyconnect'):'',s.expiryWarning==='on'?tr('Clé à renouveler sous 30 jours','Renew key within 30 days'):''].filter(Boolean).join('  /  '));
    const used=+s.apiUsed,limit=+s.apiLimit,ok=Number.isFinite(used)&&limit>0;
    put('calls',ok?`API  ${used} / ${limit} · ${Math.max(0,limit-used)} ${tr('restants','left')}`:'API —');
    el('bar').style.width=(ok?Math.max(0,Math.min(100,100*used/limit)):0)+'%';
    put('expires',tr('Expiration','Key expiry')+' · '+fmt(Date.parse(s.keyExpiresAt),false));
  }
}
if(!customElements.get('polytropic-scene'))customElements.define('polytropic-scene',PacScene);
