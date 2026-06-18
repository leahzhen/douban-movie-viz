/**
 * Service Worker - 实现离线缓存与智能更新
 * v3: HTML 页面使用网络优先策略，确保始终获取最新版本
 */
const CACHE_NAME = 'douban-top250-v3';
const HTML_CACHE = 'douban-html-v3';

// 安装：跳过等待，立即激活
self.addEventListener('install', (event) => {
    self.skipWaiting();
});

// 激活：清理旧缓存，立即接管所有页面
self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((cacheNames) => {
            return Promise.all(
                cacheNames
                    .filter((name) => name !== CACHE_NAME && name !== HTML_CACHE)
                    .map((name) => caches.delete(name))
            );
        }).then(() => {
            return self.clients.claim();
        })
    );
});

// 判断是否为 HTML 页面请求
function isHtmlRequest(url, request) {
    // 导航请求（页面跳转）一定是 HTML
    if (request.mode === 'navigate') return true;
    // 根路径
    if (url.pathname === '/' || url.pathname === '') return true;
    // 明确请求 HTML 文件
    if (url.pathname.endsWith('.html')) return true;
    // 非 GET 请求不处理
    if (request.method !== 'GET') return false;
    return false;
}

// 拦截请求
self.addEventListener('fetch', (event) => {
    const { request } = event;
    const url = new URL(request.url);

    // 策略1: API 请求 - 网络优先，失败回退缓存
    if (url.pathname.startsWith('/api/')) {
        event.respondWith(networkFirst(request));
        return;
    }

    // 策略2: HTML 页面 - 网络优先（确保获取最新版本）
    if (isHtmlRequest(url, request)) {
        event.respondWith(htmlNetworkFirst(request));
        return;
    }

    // 策略3: 本地海报图片 - 缓存优先
    if (url.pathname.startsWith('/static/posters/')) {
        event.respondWith(cacheFirst(request));
        return;
    }

    // 策略4: 其他静态资源 - 缓存优先（JS/CSS 等长期不变）
    if (request.method === 'GET') {
        event.respondWith(cacheFirst(request));
        return;
    }

    // 其他请求直接走网络
    event.respondWith(fetch(request));
});

// 缓存优先策略
async function cacheFirst(request) {
    const cache = await caches.open(CACHE_NAME);
    const cached = await cache.match(request);
    if (cached) {
        return cached;
    }
    try {
        const response = await fetch(request);
        if (response.ok) {
            cache.put(request, response.clone());
        }
        return response;
    } catch (e) {
        return new Response('离线中，无法加载资源', { status: 503 });
    }
}

// 网络优先策略
async function networkFirst(request) {
    const cache = await caches.open(CACHE_NAME);
    try {
        const networkResponse = await fetch(request);
        if (networkResponse.ok) {
            cache.put(request, networkResponse.clone());
        }
        return networkResponse;
    } catch (e) {
        const cached = await cache.match(request);
        if (cached) {
            return cached;
        }
        return new Response(JSON.stringify({ error: '离线中，无法获取数据' }), {
            status: 503,
            headers: { 'Content-Type': 'application/json' }
        });
    }
}

// HTML 页面网络优先策略（独立缓存，超时 3 秒后回退缓存）
async function htmlNetworkFirst(request) {
    const cache = await caches.open(HTML_CACHE);
    try {
        // 设置 3 秒超时，避免网络慢时一直等待
        const timeoutPromise = new Promise((_, reject) =>
            setTimeout(() => reject(new Error('timeout')), 3000)
        );
        const networkResponse = await Promise.race([
            fetch(request),
            timeoutPromise
        ]);
        if (networkResponse && networkResponse.ok) {
            cache.put(request, networkResponse.clone());
            return networkResponse;
        }
        throw new Error('网络响应异常');
    } catch (e) {
        // 网络失败或超时，回退到缓存
        const cached = await cache.match(request);
        if (cached) {
            console.log('[SW] 使用缓存的 HTML:', request.url);
            return cached;
        }
        // 完全没有缓存，尝试直接 fetch（可能离线）
        try {
            return await fetch(request);
        } catch (err) {
            return new Response('离线中，无法加载页面', {
                status: 503,
                headers: { 'Content-Type': 'text/html; charset=utf-8' }
            });
        }
    }
}
