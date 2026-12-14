'use strict';
const $ = id => document.getElementById(id);
const modal = document.querySelector('dialog');
const keys = new Map();
const profile = {enabled:true, vertical:false, bind:'F8'};
let keyboard=false, mode = '', capture = false, dirty = false, busy = false, error = '', message = '';
const api = () => window.pywebview.api;
const pair = code => ['KeyA','KeyD'].includes(code) || (profile.vertical && ['KeyW','KeyS'].includes(code));

function row(x,y,items) {
  for(const item of items) {
    let [code,label,width=1] = Array.isArray(item) ? item : [item,item];
    if (/^[A-Z]$/.test(code)) code='Key'+code;
    if (/^[0-9]$/.test(code)) code='Digit'+code;
    const el = document.createElement('button');
    el.className='key'+(label.length>2?' long':'');
    el.textContent=label;
    el.title=code;
    el.style.cssText=`left:calc(var(--unit) * ${x+.315});top:calc(var(--unit) * ${y+.315});width:calc(var(--unit) * ${width-.11})`;
    el.onclick=()=>choose(code);
    $('board').append(el);
    keys.set(code,el);
    x+=width;
  }
}
row(0,0,[['Escape','Esc']]);
for(let i=0;i<3;i++) row(2+4.5*i,0,Array.from({length:4},(_,j)=>'F'+(4*i+j+1)));
row(15.25,0,[['PrintScreen','Prt'],['ScrollLock','Scr'],['Pause','Pau']]);
row(0,1.32,[['Backquote','`'],...'1234567890',['Minus','-'],['Equal','='],['Backspace','Backspace',2]]);
row(0,2.32,[['Tab','Tab',1.5],...'QWERTYUIOP',['BracketLeft','['],['BracketRight',']'],['Backslash','\\',1.5]]);
row(0,3.32,[['CapsLock','Caps Lock',1.75],...'ASDFGHJKL',['Semicolon',';'],['Quote',"'"],['Enter','Enter',2.25]]);
row(0,4.32,[['ShiftLeft','Shift',2.25],...'ZXCVBNM',['Comma',','],['Period','.'],['Slash','/'],['ShiftRight','Shift',2.75]]);
row(0,5.32,[['ControlLeft','Ctrl',1.25],['MetaLeft','Win',1.25],['AltLeft','Alt',1.25],['Space','',6.25],['AltRight','Alt',1.25],['MetaRight','Win',1.25],['ContextMenu','Menu',1.25],['ControlRight','Ctrl',1.25]]);
row(15.25,1.32,[['Insert','Ins'],'Home',['PageUp','PgUp']]);
row(15.25,2.32,[['Delete','Del'],'End',['PageDown','PgDn']]);
row(16.25,4.32,[['ArrowUp','↑']]);
row(15.25,5.32,[['ArrowLeft','←'],['ArrowDown','↓'],['ArrowRight','→']]);

function render() {
  const {enabled,vertical,bind} = profile;
  document.body.classList.toggle('active',enabled);
  for(const [code,el] of keys) {
    el.classList.toggle('socd',enabled && pair(code));
    el.classList.toggle('bind',code===bind);
  }
  $('legendPairs').classList.toggle('dim',!enabled);
  $('legendBind').classList.toggle('dim',!bind);
  $('ws').classList.toggle('dim',!vertical);
  for(const name of ['enabled','vertical']) $(name).setAttribute('aria-checked',profile[name]);
  $('bindText').textContent=capture?'Нажмите клавишу или Esc':bind?bind.replace(/^(Digit|Key)/,''):'Назначить клавишу';
  $('bind').classList.toggle('listening',capture);
  $('clear').disabled=!bind;
  $('summary').textContent='При подключении: Snap Tap '+(enabled?'включён':'выключен');
  $('status').className=mode==='hid' && !keyboard?'boot':mode;
  $('connection').textContent=({hid:keyboard?'HID Remapper · Клавиатура подключена':'HID Remapper · Нет клавиатуры',offline:'Плата не подключена',boot:'RPI-RP2 · BOOTSEL',error:'Ошибка USB'})[mode]||'Поиск платы';
  $('action').textContent=busy?'Запись…':mode==='boot'?'Установить прошивку':'Сохранить в память устройства';
  $('hint').className=error?'warn':message?'good':'';
  $('hint').textContent=error || message || ({offline:'Подключите RP2040 по USB. Для первой прошивки зажмите BOOTSEL.',boot:'Загрузчик найден. Установите HID Remapper.',hid:!keyboard?'Плата не видит A и D. Проверьте подключение клавиатуры к GP0 и GP1.':dirty?'Изменения ещё не записаны.':'После записи приложение можно закрыть.'})[mode] || '';
  document.querySelector('main').inert=busy;
  $('commit').disabled=busy;
}
function change(props) {
  if(busy) return;
  Object.assign(profile,props);
  dirty=true; capture=false; message=''; render();
}
function choose(code) {
  if(pair(code)) return show('Клавиша занята','Выберите горячую клавишу вне пары SOCD.');
  if(keys.has(code)) change({bind:code});
}
$('bind').onclick=()=>{capture=!capture;render()};
$('clear').onclick=()=>change({bind:''});
$('enabled').onclick=()=>change({enabled:!profile.enabled});
$('vertical').onclick=()=>{
  if(!profile.vertical && ['KeyW','KeyS'].includes(profile.bind)) return show('Клавиша занята','Сначала переназначьте горячую клавишу.');
  change({vertical:!profile.vertical});
};
window.addEventListener('keydown',e=>{
  if(modal.open || busy) return;
  keys.get(e.code)?.classList.add('pressed');
  if(!capture) return;
  e.preventDefault();
  if(e.repeat) return;
  if(e.code==='Escape'){capture=false;render()} else choose(e.code);
});
window.addEventListener('keyup',e=>keys.get(e.code)?.classList.remove('pressed'));
window.addEventListener('blur',()=>{ for(const k of keys.values()) k.classList.remove('pressed') });

function show(title,details,action='',callback=null) {
  capture=false; render();
  $('title').textContent=title;
  $('details').textContent=details;
  $('confirm').hidden=!action;
  $('confirm').textContent=action;
  $('confirm').onclick=()=>{modal.close(); callback?.()};
  modal.showModal();
}
$('cancel').onclick=()=>modal.close();
$('min').onclick=()=>api().minimize();
$('close').onclick=()=>{if(!busy) api().close()};
function help(){
  if(busy) return;
  if(mode==='boot') return show('Установить HID Remapper?', 'Файл remapper.uf2 (r2026-11-26) заменит текущую прошивку RP2040. Не отключайте USB до перезагрузки платы. Затем сохраните профиль.', 'Прошить плату',()=>write(true));
  show('Подключение RP2040', (error?error+'\n\n':'')+'1. Подключите клавиатуру: D+ к GP0, D− к GP1, питание к VBUS и GND.\n\n2. Для первой прошивки зажмите BOOTSEL, подключите плату по USB и отпустите кнопку. Если RPI-RP2 не появился, смените кабель на кабель с передачей данных.\n\n3. Нажмите «Установить прошивку». Когда появится HID Remapper, выберите настройки и сохраните их.\n\nКлик по клавише назначает её для смены слоя. Переключатель задаёт стартовый режим, а не текущий слой.');
}
$('status').onclick=$('helpButton').onclick=help;
$('commit').onclick=()=>{
  if(mode!=='hid') return help();
  const note=profile.bind?`Клавиша ${profile.bind.replace(/^(Digit|Key)/,'')} переключает режим и не передаётся в Windows.`:'Переключение с клавиатуры не назначено.';
  show('Записать профиль во Flash?',`Настройки платы, включая макросы, будут заменены. Резервная копия сохранится в папке backups.\n\n${note}`, 'Сохранить',()=>write(false));
};
async function write(firmware) {
  busy=true; message=''; render();
  try {
    const result=await (firmware?api().install():api().save(profile));
    if(!result.ok) throw new Error(result.error);
    if(firmware) message='UF2 скопирован. Ожидание HID Remapper…';
    else {dirty=false;message='Запись подтверждена. Приложение можно закрыть.'}
  } catch(e) {show('Запись не подтверждена',e.message+'\nПроверьте USB и подключите плату заново.')}
  finally {busy=false;render()}
}
async function poll(){
  try {
    if(busy) return;
    const s=await api().status();
    if(busy) return;
    if(s.state!==mode || (s.error||'')!==error || !!s.keyboard!==keyboard){
      keyboard=!!s.keyboard;
      if(s.state==='hid' && !dirty && s.profile) Object.assign(profile,s.profile);
      mode=s.state; error=s.error||''; message='';render();
    }
  } catch(e) {mode='error'; error=e.message; render()}
  finally {setTimeout(poll,1800)}
}
window.addEventListener('pywebviewready',poll,{once:true});
render();