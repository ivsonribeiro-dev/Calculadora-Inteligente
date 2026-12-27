const CACHE_NAME = 'calc-inteligente-v3.2.10;'
const ARQUIVOS_ESTATICOS = [
    '/',
    '/static/style.css',
    '/static/script.js',
    '/static/manifest.json',
    '/static/icon-192.png',
    '/static/icon-512.png',
    '/static/logo.png'
];

self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME).then((cache) => {
            const requisicoes = ARQUIVOS_ESTATICOS.map(
                (url) => new Request(url, { cache: 'reload' })
            );
            return cache.addAll(requisicoes);
        })
    );
    self.skipWaiting();
});

self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((chaves) => 
            Promise.all(
                chaves.filter((chave) => chave !== CACHE_NAME).map((chave) => caches.delete(chave))
            )
        )
    );
    self.clients.claim();
});

self.addEventListener('fetch', (event) => {
    const url = new URL(event.request.url);
    const ehArquivoVisual = url.pathname === '/' || url.pathname.startsWith('/static/');
    
    if (event.request.method !== 'GET' || !ehArquivoVisual) {
        return;
    }

    event.respondWith(
        caches.open(CACHE_NAME).then(async (cache) => {
            const respostaCache = await cache.match(event.request);
            const promessaRede = fetch(event.request)
                .then((respostaRede) => {
                    if (respostaRede && respostaRede.status === 200) {
                        cache.put(event.request, respostaRede.clone());
                    }
                    return respostaRede;
                })
                .catch(() => null);
        
            if (respostaCache) {
                return respostaCache;
            }
        
            const respostaRede = await promessaRede;
            if (respostaRede) {
                return respostaRede;
            }

            return fetch(event.request);
        })
    );
});
