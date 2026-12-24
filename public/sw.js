var CACHE='limonapp-v73';
var FILES=['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png','vendor/auth-js.supabase.js','vendor/cie10.txt','vendor/cups.txt','vendor/rx/index.json','vendor/rx/tax.json','vendor/scales/scales.json','vendor/censo/herramientas.json','vendor/censo/ekg.json','vendor/censo/abx.json'];
self.addEventListener('install',function(e){self.skipWaiting();e.waitUntil(caches.open(CACHE).then(function(c){return c.addAll(FILES);}).catch(function(){}));});
self.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){return k!==CACHE;}).map(function(k){return caches.delete(k);}));}).then(function(){return self.clients.claim();}));});
self.addEventListener('fetch',function(e){
  var r=e.request;if(r.method!=='GET')return;
  var u=new URL(r.url);
  if(u.origin!==location.origin)return;
  if(u.pathname.indexOf('/api/')===0||u.pathname.indexOf('/.netlify/')===0)return;
  if(/[?&](code|error_description)=/.test(u.search))return;   /* regreso de Google: que no quede en la caché */
  e.respondWith(fetch(r).then(function(res){var cp=res.clone();caches.open(CACHE).then(function(c){c.put(r,cp);});return res;}).catch(function(){return caches.match(r).then(function(m){return m||caches.match('index.html');});}));
});
