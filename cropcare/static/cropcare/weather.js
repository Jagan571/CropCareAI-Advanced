(() => {
  const el = id => document.getElementById(id);
  const root = el('live-weather'); if (!root) return;
  const langs = ['English','Telugu','Hindi','Tamil','Kannada'];
  let lang = window.CropCareI18n?.getLang() || document.documentElement.dataset.serverLang || 'English';
  const words = {
    title:['Weather Update','వాతావరణ సమాచారం','मौसम की जानकारी','வானிலை தகவல்','ಹವಾಮಾನ ಮಾಹಿತಿ'],
    gps:['Use my location','నా స్థానాన్ని ఉపయోగించండి','मेरा स्थान उपयोग करें','என் இருப்பிடத்தைப் பயன்படுத்து','ನನ್ನ ಸ್ಥಳ ಬಳಸಿ'],
    search:['Search','వెతకండి','खोजें','தேடு','ಹುಡುಕಿ'],
    place:['Village or city','గ్రామం లేదా నగరం','गाँव या शहर','கிராமம் அல்லது நகரம்','ಗ್ರಾಮ ಅಥವಾ ನಗರ'],
    loading:['Loading weather…','వాతావరణం లోడ్ అవుతోంది…','मौसम लोड हो रहा है…','வானிலை ஏற்றப்படுகிறது…','ಹವಾಮಾನ ಲೋಡ್ ಆಗುತ್ತಿದೆ…'],
    error:['Weather unavailable. Check internet or search again.','వాతావరణం అందుబాటులో లేదు. ఇంటర్నెట్ తనిఖీ చేయండి.','मौसम उपलब्ध नहीं। इंटरनेट जाँचें।','வானிலை கிடைக்கவில்லை. இணையத்தைச் சரிபார்க்கவும்.','ಹವಾಮಾನ ಲಭ್ಯವಿಲ್ಲ. ಇಂಟರ್ನೆಟ್ ಪರಿಶೀಲಿಸಿ.'],
    denied:['Location unavailable. Search for your village instead.','స్థానం అందుబాటులో లేదు. మీ గ్రామాన్ని వెతకండి.','स्थान उपलब्ध नहीं। अपना गाँव खोजें।','இருப்பிடம் கிடைக்கவில்லை. கிராமத்தைத் தேடவும்.','ಸ್ಥಳ ಲಭ್ಯವಿಲ್ಲ. ಗ್ರಾಮವನ್ನು ಹುಡುಕಿ.'],
    empty:['No places found.','ప్రదేశాలు దొరకలేదు.','कोई स्थान नहीं मिला।','இடங்கள் கிடைக்கவில்லை.','ಸ್ಥಳಗಳು ಸಿಗಲಿಲ್ಲ.'],
    temp:['Temperature','ఉష్ణోగ్రత','तापमान','வெப்பநிலை','ತಾಪಮಾನ'],
    humidity:['Humidity','తేమ','आर्द्रता','ஈரப்பதம்','ತೇವಾಂಶ'],
    wind:['Wind','గాలి','हवा','காற்று','ಗಾಳಿ'],
    rain:['Rain chance','వర్షం అవకాశం','बारिश की संभावना','மழை வாய்ப்பு','ಮಳೆ ಸಾಧ್ಯತೆ'],
    forecast:['7-day forecast','7 రోజుల సూచన','7 दिन का पूर्वानुमान','7 நாள் முன்னறிவிப்பு','7 ದಿನಗಳ ಮುನ್ಸೂಚನೆ'],
    updated:['Updated','నవీకరణ','अपडेट','புதுப்பிக்கப்பட்டது','ನವೀಕರಿಸಲಾಗಿದೆ'],
    wet:['Rain likely: check drainage before irrigation.','వర్షం అవకాశం: నీరు పెట్టే ముందు నీటి పారుదల చూడండి.','बारिश संभव: सिंचाई से पहले जल निकासी जाँचें।','மழை வாய்ப்பு: பாசனத்திற்கு முன் வடிகாலைச் சரிபார்க்கவும்.','ಮಳೆ ಸಾಧ್ಯತೆ: ನೀರಾವರಿ ಮೊದಲು ನೀರು ಹರಿಯುವುದನ್ನು ಪರಿಶೀಲಿಸಿ.'],
    windtip:['Windy: avoid spraying until conditions are suitable.','గాలి ఎక్కువగా ఉంది: పరిస్థితులు అనుకూలించే వరకు పిచికారీ చేయవద్దు.','तेज हवा: अनुकूल स्थिति तक छिड़काव न करें।','காற்று அதிகம்: ஏற்ற சூழல் வரை தெளிப்பதைத் தவிர்க்கவும்.','ಗಾಳಿ ಹೆಚ್ಚು: ಸೂಕ್ತ ಪರಿಸ್ಥಿತಿವರೆಗೆ ಸಿಂಪಡಿಸಬೇಡಿ.'],
    general:['Check soil moisture before watering.','నీరు పెట్టే ముందు నేల తేమను చూడండి.','पानी देने से पहले मिट्टी की नमी जाँचें।','நீர் பாய்ச்சும் முன் மண் ஈரத்தைச் சரிபார்க்கவும்.','ನೀರು ಹಾಕುವ ಮೊದಲು ಮಣ್ಣಿನ ತೇವಾಂಶ ಪರಿಶೀಲಿಸಿ.']
  };
  const t = key => (words[key] || [key])[Math.max(0,langs.indexOf(lang))];
  root.querySelectorAll('[data-w]').forEach(n => n.textContent=t(n.dataset.w));
  el('weather-query').placeholder=t('place');
  el('weather-query').setAttribute('aria-label',t('place'));
  let coords=null, seq=0;
  const data=el('weather-data'), results=el('weather-results'), place=el('weather-place');
  const key='cc_weather_location';
  const text=(parent,value,cls='')=>{const n=document.createElement('p');n.className=cls;n.textContent=value;parent.append(n);return n};
  async function api(params){
    const r=await fetch(root.dataset.url+'?'+new URLSearchParams(params),{credentials:'same-origin'});
    if(!r.ok || !r.headers.get('content-type')?.includes('application/json')) throw Error('weather');
    return r.json();
  }
  async function show(c){
    const id=++seq; coords=c; results.replaceChildren(); place.textContent=c.name;
    data.textContent=t('loading');
    try {
      const {weather:w}=await api({lat:c.latitude,lon:c.longitude});
      if(id!==seq)return;
      const a=w.current,d=w.daily; data.replaceChildren();
      text(data,t('temp')+': '+a.temperature_2m+' °C','font-semibold');
      text(data,t('humidity')+': '+a.relative_humidity_2m+'%');
      text(data,t('wind')+': '+a.wind_speed_10m+' km/h');
      text(data,t('rain')+': '+d.precipitation_probability_max[0]+'%');
      text(data,t('updated')+': '+a.time.replace('T',' '));
      text(data,t('forecast'),'font-semibold mt-2');
      d.time.forEach((day,i)=>text(data,day+' · '+d.temperature_2m_min[i]+'–'+d.temperature_2m_max[i]+' °C · '+t('rain')+' '+d.precipitation_probability_max[i]+'%'));
      text(data,t(d.precipitation_probability_max[0]>=60?'wet':a.wind_speed_10m>=20?'windtip':'general'),'mt-2');
      try{localStorage.setItem(key,JSON.stringify(c))}catch{}
    } catch {if(id===seq)data.textContent=t('error')}
  }
  el('weather-search').addEventListener('submit',async e=>{
    e.preventDefault();const q=el('weather-query').value.trim();if(q.length<2)return;
    const id=++seq;results.replaceChildren();data.textContent=t('loading');
    try{
      const {places}=await api({q});if(id!==seq)return;
      data.textContent=places.length?'':t('empty');
      places.forEach(c=>{const b=document.createElement('button');b.type='button';b.className='text-left border rounded px-2 py-1';b.textContent=c.name;b.onclick=()=>show(c);results.append(b)});
    }catch{if(id===seq)data.textContent=t('error')}
  });
  el('weather-gps').onclick=()=>{
    if(!navigator.geolocation){data.textContent=t('denied');return}
    const id=++seq;data.textContent=t('loading');
    navigator.geolocation.getCurrentPosition(p=>{if(id===seq)show({latitude:p.coords.latitude,longitude:p.coords.longitude,name:p.coords.latitude.toFixed(3)+', '+p.coords.longitude.toFixed(3)})},()=>{if(id===seq)data.textContent=t('denied')},{timeout:10000,maximumAge:300000});
  };
  try{const c=JSON.parse(localStorage.getItem(key));if(c&&Number.isFinite(c.latitude)&&Number.isFinite(c.longitude))show(c)}catch{}
  setInterval(()=>{if(coords&&!document.hidden)show(coords)},900000);
})();
