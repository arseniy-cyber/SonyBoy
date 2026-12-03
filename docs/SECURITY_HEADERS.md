# V18 — политика CSP и заголовки безопасности

## Локальный просмотр и рабочая сборка

Исходный архив сохраняет прежний предпросмотр через index.html. При предпросмотре нет реального входа, персональных данных или отправки заказов. CSP для рабочей версии генерируется автоматически отдельной командой: это позволяет разрешить точный HTTPS origin API, не открывая все HTTPS-адреса и не ломая file://. Исходный архив целиком публиковать нельзя.

1. Подтвердите домен магазина, URL API и публичный ключ Turnstile. ALLOWED_ORIGIN в Worker должен точно совпадать с origin магазина (схема + хост + порт, без завершающего слеша).
2. Создайте `approved-images.json`: JSON-массив относительных путей подтверждённых локальных изображений товаров и баннеров, например `["assets/images/products/playstation-5-pro/retail-box.webp"]`. Прежде чем включать баннер GTA VI, подтвердите наличие и права. Логотип и необходимые файлы интерфейса копируются автоматически. Для опубликованных товаров убедитесь, что все используемые локальные фото включены в этот список, либо хранятся в Cloudinary.
3. Выполните в папке SonyBoy (Node.js 22+):

```sh
node tools/build_secure.mjs https://YOUR-STORE.example https://YOUR-API.example PUBLIC_TURNSTILE_SITE_KEY approved-images.json dist
```

Для общего origin вместо полного API URL используйте `/api`, если этот маршрут уже направлен на Worker. `dist` должен быть новой папкой. Команда не подключает и не публикует сервисы.

В `dist` присутствуют только публичные HTML, CSS, JS, логотипы и одобренные изображения. Черновой каталог, серверный код, журналы, тестовые данные и документация не копируются. Все HTML получают CSP meta перед загрузкой скриптов, а файл `_headers` содержит полный набор HTTP-заголовков для Cloudflare Pages.

## HTTP-заголовки

На GitHub Pages `_headers` сам по себе не применяется. Используйте вывод команды для настройки Cloudflare Response Header Transform Rules на статическом домене, включая CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy и Permissions-Policy. Для admin.html также включите Cache-Control: no-store. Не заменяйте правила API правилами статического сайта. В CSP meta невозможно задать frame-ancestors: это ограничение реализуется именно HTTP-заголовком CSP и X-Frame-Options. HTTPS и HSTS включите после подтверждения работоспособности HTTPS. Используйте выделенный домен магазина, не общий origin для произвольных сторонних проектов.

Политика запрещает inline JS, eval, inline-обработчики, iframe с произвольных доменов, плагины, смену base URL, неизвестные подключения и формы на сторонние адреса. Разрешены собственные скрипты, Turnstile, HTTPS API конкретного магазина, официальная карта Яндекс и Cloudinary для изображений; data: только для изображений, в том числе SVG-иконки CSS. Настройки Rocket Loader и любые сторонние инъекции скриптов отключите или проверяйте отдельно. Не ослабляйте CSP разрешением всех HTTPS-источников или unsafe-inline ради устранения ошибки.

API уже возвращает CSP default-src none, X-Frame-Options DENY, nosniff, no-store, запрет доступа к камере/микрофону/геолокации. CORS разрешает только точный ALLOWED_ORIGIN, не допускает credentials. На рабочем домене проверить фактические заголовки через DevTools и curl, вход, обе загрузки фото, работу Turnstile/карты/Cloudinary. Провести тест CSP в браузере с реальными внешними сервисами до запуска.

Официальные справочные материалы: https://developers.cloudflare.com/turnstile/reference/content-security-policy/ ; https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html ; https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html ; https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html .
