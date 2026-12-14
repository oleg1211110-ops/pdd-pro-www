#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Гейт «ничего не потерялось» (Олег 03.12.2026: «нужно сделать так, чтобы были проверки, чтобы тексты не терялись»).

Сравнивает ДВЕ версии сайта постранично и по видимому тексту. Только стандартная библиотека Python 3.8+, ничего ставить не надо.
Страница считается потерявшей текст, если она потеряла И >= 25 слов, И >= 3 % слов (оба условия), либо страница исчезла.
Видимый текст = всё, кроме <head>, <header>, <nav>, <footer>, <script>, <style>, <svg>, <noscript>, <template>.

Что сравниваем — два источника (--old / --new), каждый из них:
  * папка (рабочее дерево или результат сборки):          build/avtoelektrik-pro  или  C:/repo
  * коммит в git-репозитории — «путь_к_репо@ссылка»:      C:/repo@HEAD~1   C:/repo@f21c9c37   C:/repo@origin/main
  * только подпапка источника — «…::подпапка»:            C:/repo@origin/main::site   (пути считаются от неё; --subdir тогда не нужен)
Из кода публикаторов — text_loss_gate.guard(клон, папка_сборки, 'site'): при потере sys.exit (см. sites_publish/pdd_publish/publish_web).
Короткая запись для двух коммитов одного репо:             --repo C:/repo [--base HEAD~1] [--head HEAD]
Какие папки считать сайтом — --subdir (можно несколько, можно шаблон): site | www | "*/site" (sites-www: <домен>/site).

Примеры
  # после коммита (так работает GitHub Action в репо сайтов): HEAD~1 против HEAD
  python tools/text_loss_gate.py --repo C:/клоны/avtoelektrik-pro-www --subdir site
  # ДО публикации: папка со свежей сборкой против ТЕКУЩЕГО боевого коммита (перед этим git -C <клон> fetch)
  python tools/text_loss_gate.py --old C:/клоны/avtoelektrik-pro-www@origin/main::site --new build/avtoelektrik-pro
  # то же, если сборку уже положили в клон сайта, но ещё не закоммитили: рабочее дерево против HEAD
  python tools/text_loss_gate.py --old C:/клоны/avtoelektrik-pro-www@HEAD --new C:/клоны/avtoelektrik-pro-www --subdir site
  # sites-www (9 сайтов): --subdir "*/site"; avtoelektrik-app: --subdir www; pdd-pro-www: --subdir site

Код выхода: 0 — потерь нет; 1 — есть потеря (список печатается, публиковать/коммитить нельзя); 2 — сбой запуска
(проверка НЕ выполнена — это не «зелёный»: чинить запуск, а не пропускать).
Не блокирует, но печатает «⚠ Внимание»: на странице под порогом исчез целый абзац из 40+ слов (--warn-line-words, 0 — выключить).

Исключения — файл docs/text-loss-ok.txt (ищется в корне репо сайта --new/--repo и рядом с этим инструментом). Строка:
    страница | дата | слово Олега: <что именно Олег разрешил, своими словами>      (необязательно: «до 120 слов»)
    /remont-startera/ | 2026-12-04 | слово Олега: «да, этот дубль убираем» до 120 слов
Страница — адрес (/x/ или mir-auto.kz/x/) или путь файла (site/x/index.html). Строка без даты или без «слово Олега:» НЕ действует.
Файл пишется ТОЛЬКО по «да» Олега: ни одна сессия и ни один скрипт сам туда ничего не добавляет.

Индексация (1.4, Олег 06.12.2026: «перед публикацией всех моментов обязательно проверять чтобы было индексирование
разрешено»): тем же запуском — страница была открыта для поиска и стала noindex; со страницы пропал счётчик Google или Яндекса
(с 1.6 — каждый по отдельности); robots.txt стал закрывать сайт (Disallow: /); пропал sitemap.xml → код 1. Сравнивается только «было → стало»: новые
страницы с noindex и давно закрытые по задумке (корень pdd-pro.kz — выбор языка) не мешают.

Картинки, ссылки, переходы (1.5, Олег 07.12.2026: «нужно организовать так чтобы ничего не терялось картинки тексты
количество текста переходы ссылки»): тем же запуском — на странице стало меньше картинок; у картинок пропали размеры
(width/height); пропали WebP-версии; пропали ссылки; страница ссылается на удалённый файл; из файла переадресаций
(redirects*.conf) пропал переход 301 → код 1. Тоже только «было → стало»; исключения — тот же файл, по слову Олега.

help (1.20, 14.12.2026): открыто только то, что в tools/help_index_allow.txt (Олег 11.12 — чистка до 760). Стала noindex
страница вне списка — разрешено; закрылась страница из списка или открылась страница вне списка → код 1.

Новые страницы в индексе (1.12, 10.12.2026, Олег: «учитывая как мы немножко облажались help нужно этот момент дальше не
допускать то есть не выпускать страницы 10.000 экземплярами делать постепенно чтобы не навредить»; 02.11 на help разом вышли
~7 700 шаблонных страниц кодов, 7–9.11 Google выкинул поддомен: 1 925 → 373 страниц в индексе): за ОДНУ выкладку на сайт — не больше
20 НОВЫХ страниц в индексе (--max-new-indexed). Новая страница в индексе = HTML-страница, которая в «стало» открыта для поиска
(нет meta robots/googlebot/yandex noindex), а в «было» либо отсутствовала, либо была noindex. Каждая языковая версия — отдельный
файл, считается отдельно. Страница, которая была noindex и стала открытой (как открытие порции после проверки), тоже «новая».
Переход страниц в noindex (kodyIndex=deep 08.12) новыми не считается. Заглушки редиректа (meta refresh) и 404.html не считаются.
Сайт — корень выкладки (site/, www/ или домен/site у sites-www). Больше лимита → код 1: список новых адресов и подсказка
«разбейте на порции или нужно «да» Олега». 1–20 → зелёный, в отчёте строка «новых страниц в индексе: N».
Исключение — ТОЛЬКО по «да» Олега, строка в docs/text-loss-ok.txt (сессии и скрипты сами туда не пишут):
    лимит-новых:<сайт> | дата | слово Олега: <что именно разрешил> до N страниц
    лимит-новых:avtoelektrik-pro.kz | 2026-12-10 | слово Олега: «да, открываем 57 гео-хабов разом» до 60 страниц
<сайт> — домен (sites-www: avtoelektrik-pro.kz и т. п.) либо папка выкладки (site, www — как в строке «сайт …» отчёта); «*» — любой сайт. «до N страниц» — обязательный предел
разрешённого числа новых страниц за выкладку (строка без него не действует). Строка разовая: после выкладки её снимают
следующим коммитом, иначе она разрешила бы и следующие выкладки (как разовые исключения 1.10).
Лимиты по сайтам, «лесенка» (1.13, 11.12.2026, правило Олега «Новые страницы — только порциями, лесенкой» в CLAUDE.md проекта): вместо одного лимита 20 —
лимит на каждый сайт. Старт (за выкладку / за 7 дней): avtoelektrik-pro.kz — 20 / 50; help.avtoelektrik-pro.kz — 10 / 10; pdd-pro.kz — 0 / 0
(пауза с 11.12: Google взял 4 из 146; снять строкой в docs/new-pages-limits.txt, старт после паузы 15); OneService (sites-www) — 20 / 30 (1.22.4, Олег 14.12 «Да сразу»: готовое — сразу, без «по 3»; качество держит порог готовности 1.16);
mir-auto.kz — 10 за выкладку, 10 за сутки, 70 за 7 дней (1.22.5, Олег 14.12); прочие сайты sites-www — 10 / 10; неизвестный сайт — 10 / 10. Сайт определяется: sites-www — по папке-домену, остальные — по репо (origin клона,
GITHUB_REPOSITORY или --site). В отчёте: «лимит для <сайт>: N (источник: встроенный / файл / слово Олега / флаг)».
Шаг лесенки по данным, без слова Олега — строка в docs/new-pages-limits.txt целевого репо:
    <сайт> | за выкладку N | дата | основание: GSC …
    avtoelektrik-pro.kz | за выкладку 30 | 2026-12-28 | основание: GSC 15/20 взято за 14 дн
Действует последняя строка сайта. Больше ×2 к прошлому действующему лимиту → красный «шаг больше ×2 — нужно «да» Олега» (строка не применяется).
Строка без основания (даты, «за выкладку N») не действует. Для help строки файла не действуют — только «лимит-новых:» со словом Олега.
Нет файла / пустой — встроенные лимиты. «лимит-новых:» со словом Олега (docs/text-loss-ok.txt) работает как в 1.12 и главнее всего.
--max-new-indexed N переопределяет всё (ручные прогоны; недельный счёт тогда не делается).
За 7 дней: новых страниц в индексе относительно состояния сайта неделю назад (по git-истории репо, нужен коммит старше 7 дней: в Action — шаг
«База за 7 дней» с fetch --shallow-since). Выше недельной нормы (эталон 50, новые сайты 30, мастера 10, help 10; при шаге лесенки — пропорционально)
— предупреждение, выше 1,5 нормы — красный. Нет базы в истории — «недельный счёт не выполнен» (не красный). Слово Олега недельный красный снимает.

Значок во вкладке (1.7, 09.12.2026, Олег: «на все сайты нужно поставить фавикон… на будущее записать — фавиконки обязательно»;
«Ну да делай по смыслу значки»): у каждого сайта, где в этой выкладке менялись страницы, — красный, если в корне сборки нет
favicon.ico (или это не ICO); если SVG-значок (favicon.svg, assets/favicon.svg, svg из <link rel=icon> главной) содержит <image>
со ссылкой не на data: (браузер внешнюю картинку в значке не рисует — вкладка пустая, так было у 6 сайтов из 9); если у
изменённой или новой страницы нет <link rel="icon">. Это не «было → стало», а обязательный минимум каждой выкладки сайта.
Файлы подтверждения прав (google…html, yandex_…html) не страницы — не проверяются. Исключения — тот же файл, по слову Олега.
Меню на телефоне (1.11, 09.12.2026, Олег: «Вкладка в меню… идёт очень длинная после текста ещё идёт продолжение пустое…
Так не должно быть исправляй и также посмотри на остальных сайтах»): у сайтов, где в выкладке менялись страницы, главная и до
2 изменённых страниц с бургером открываются в headless Chrome на 390/375/360 px, бургер (#nav-t) включается — под последним
пунктом меню больше 24 px пустоты → код 1. Нет Chrome — ⚠ «не проверено» (в Action Chrome есть; путь — переменная CHROME).
1.15 (11.12.2026): лимит OneService 3 за выкладку / 6 за 7 дней — Олег «ставь по три за раз».
1.22.4 (14.12.2026): лимит OneService 20 за выкладку / 30 за 7 дней — Олег «Да сразу» (открываем всё доведённое одной пачкой,
число не держит; держат порог готовности 1.16, гейт потерь и квота GSC ~10 запросов в день на аккаунт).
Кнопки поверх друг друга (1.14, 11.12.2026, Сергей нашёл «наплыв кнопок»: на компьютере «наверх» торчала из-под «Оставить
заявку»): у сайтов, где в выкладке менялись страницы, главная и до 2 изменённых страниц открываются в headless Chrome на
821/1024/1280/1440 px (компьютер) и 390/375/360 px (телефон), «наверх» включается (show); прямоугольники видимых
fixed/sticky-элементов — .to-top, .pbot-fab, .mbar, .mu-mini, шапка — не должны пересекаться больше чем на 2 px → код 1.
Шаблонный текст и склеенные карточки (1.10, 09.12.2026, Олег: «Подменный и шаблонный текст — ловить; замену текста —
только по согласованию с Олегом»): на новой или изменённой странице (без noindex) — заготовки конструктора («чтобы клиенты
могли увидеть», «Мы с радостью предлагаем», «Подробнее Заказать», «акции для новых клиентов», Lorem ipsum…) или блок, где
карточки «Заголовок Описание» склеились в одну строку (≥ 3 стыков «. Заголовок Описание» и > 250 знаков). Красный — только
то, чего на прежней версии страницы не было (новая находка); давнее перечисляется (⚠) и выкладку не держит. TPL_KNOWN —
известные находки, которые ждут решения Олега (показываются отдельной строкой).
Сироты (1.9, 09.12.2026, Олег: «Главное чтобы были главные страницы и услуги в индексации А то мы упустили важную
страницу по индексации… это нужно тоже ввести в правила следить за эти моментом»): страница услуги или марки ("@type":"Service",
не статья, не главная, не /app, без noindex) должна иметь хотя бы одну ссылку <a href> с другой страницы того же сайта — иначе
Google её не находит («Обнаружена, не проиндексирована»). Красный — НОВАЯ сирота: новая страница без входящих ссылок или
страница, которая в этой выкладке потеряла последнюю входящую ссылку. Давние сироты (были сиротами и до выкладки) —
перечисляются, выкладку не держат. Считается по всем страницам сайта, где в выкладке что-то менялось. Исключения — тот же файл.
Title услуги по формуле (1.8, 09.12.2026, Олег: «title состоит только из направления имени и телефона больше ничего…
это будет на всех услугах эталон если делится по брендам там не нужен не телефон не город»; «Да отлично Так и делаем поставь
это эталоном»): у НОВОЙ страницы услуги и у страницы услуги, где в этой выкладке поменялся <title>, — красный, если title не
по формуле. Страница услуги = в разметке есть "@type":"Service" и это не статья (og:type article) и не главная. Формула:
«направление + город + телефон + имя» — телефон есть и после него идёт только имя; без «24/7», «с оператором», цен «от … тг»,
значков ✔️💥 и разделителей | ¦, без «в» перед городом («в Алматы» → «Алматы»). Марка или производитель ЭБУ («Автоэлектрик Toyota — Camry, RAV4, Land Cruiser, Prado»,
«Ремонт ЭБУ Bosch — EDC17, EDC16, ME7, MED17») — без телефона: после « — » список моделей/маркировок через запятую
(не слова об услуге: «диагностика, выезд» — красный).
Старые страницы, у которых title не менялся, не проверяются (их title приведены 09.12 по таблице). Исключения — тот же файл.
Марки и ЭБУ по производителям (title вида « — модели») — ещё и без города (Алматы/Астана) в title, H1 и description, если
страница новая или они поменялись (Олег 09.12: «Услуги основные оставляем Алматы А когда идут бренды там Алматы убираем»).
Формула студии (1.17, 12.12.2026, Олег: «для OneService формула студии хорошо»; «Ставим так: формула студии, главная без города… ставь»):
у сайта студии (STUDIO_SITES: OneService — папка sites-www «oneservice» или canonical на oneservice.kz) title страницы услуги
(то же условие, что в 1.8: "@type":"Service", не статья, не главная; новая или с изменённым <title>) — «что ищут + город — OneService»:
заканчивается на « — OneService», без разделителей | ¦, не длиннее 60 знаков, без цен «от … тг» и ₸, значков, «24/7», «с оператором».
Телефон и имя НЕ требуются (у студии телефон — в description). Остальные сайты — формула 1.8 без изменений. Исключения — тот же файл.
Подтверждение в поисковиках (1.18, Олег 13.12.2026: «записать в правила чтобы сайты у нас всегда были видны и знакомы
поисковикам… это тут прямо шаг назад»; у эталона слетело подтверждение GSC после переезда): из корня сайта пропал или испорчен
файл подтверждения прав google<код>.html / yandex_<код>.html / BingSiteAuth.xml, либо с главной пропал мета-тег
google-site-verification / yandex-verification → код 1. Только «было → стало»; замена кода (файл того же поисковика
остался, другой убран — как на pdd-pro.kz 04.12) — не красный, а ⚠. Пропажу счётчиков GA4 и Метрики ловит проверка индексации
(1.6). Исключения — тот же файл.
Услуги из меню и хаба (1.18, Олег 13.12: «каждый сайт — по структуре эталона»; на mir-auto 16 услуг из 22 не были видны в меню):
страница услуги из sitemap (та же, что у сирот: "@type":"Service", не статья, не главная, не /app, без noindex) должна открываться
в один клик из меню (<header> главной) или из хаба «Услуги» (пункт меню «Услуги»: страница /servis, /uslugi…, либо раздел главной
по якорю /#uslugi; ссылки шапки и подвала хаба не считаются). Красный — НОВАЯ недостижимая: новая страница, страница, открытая
для поиска в этой выкладке, или потерявшая место в меню и хабе. Давние — ⚠ списком, выкладку не держат. Сайт > 3000 страниц
(help) — только новые. Меню не найдено — ⚠ «не проверено». Исключения — тот же файл, по слову Олега.
Переход 301 → 404 (1.19, 14.12.2026; правило Олега 13.12 «закрываем страницу насовсем — всегда 301 на нужную», план пн 14.12 п. 6;
повод: /tpost/f3lamu0hj1-kompyuternaya-diagnostika-sitrak → 301 → 404, найдено 12.12): каждое точное правило
`location = /откуда { return 301 /куда; }` из файла переадресаций (с цепочкой точных правил до 5 шагов) должно вести на страницу или
файл этого же сайта. Красный — НОВОЕ: правило появилось или его цель пропала в этой выкладке (склеили, удалили, переименовали
страницу, а 301 на неё остались). Давние — ⚠ списком, выкладку не держат. Регулярки ($1) и внешние адреса не проверяются.
Исключение — запись со старым адресом в docs/text-loss-ok.txt, только по слову Олега.
Дубли title и description (1.16, 12.12.2026, Олег, регламент SEO; Яндекс.Вебмастер показал дубли): среди страниц, открытых для поиска
(нет noindex, не заглушка-редирект, не canonical на другую страницу), группы с одинаковым <title> и одинаковым <meta description> (после
нормализации пробелов; пустые не считаются). Красный — НОВЫЙ дубль: новая группа или страница, добавленная в группу в этой выкладке (в т. ч.
открытая из noindex или с изменённым title/description). Давние группы — ⚠ жёлтый список, выкладку не держат. Языковые версии: одинаковый
title у ru и kk/en — дубль, разный — нет. Сайт > 3000 страниц (help): только среди изменённых и новых. Исключение — запись со страницей в
docs/text-loss-ok.txt (как у прочих проверок, только по слову Олега). Полный список групп: --dups-report файл --new <источник>.
Порог готовности открываемых страниц (1.16, Олег: «страницу открываем только доведённой, не шаблон»): для страниц, открытых в этой выкладке
(в «было» noindex или не было), печатается всегда: слов в основном блоке (<main>, иначе тело без шапки/меню/подвала), сходство, входящие ссылки.
(а) сходство — доля 5-словных шинглов страницы, общих с самым похожим соседом по разделу (первый сегмент пути; плоские страницы /x/ — раздел
«(корень)»; язык ru/kk/en отдельно; соседи — все страницы раздела в «стало», в разделе > 300 — выборка 300 + открываемые): > 60 % → красный
«похожа на шаблон». (б) ≥ 3 ссылок на страницу из текста других открытых страниц сайта (nav/header/footer не считаются; если в сборке их
нет — считаются все ссылки): меньше → красный. Исключение — строка `готовность: <адрес> | <дата> | слово Олега: …` в docs/text-loss-ok.txt.
Стандарт текста страниц (1.21, 14.12.2026, Олег: «каждая страница должна быть максимально индивидуальной… перед выкладкой это
проверяется ключевые слова чтобы входили в нужном количестве среднее количество текста нужно просчитать»; стандарт услуги — «Да так»):
слова — видимый текст <main> без script/style/svg (через пробел, как в отчёте потерь); FAQ — блоки <details class="q">. Услуга = "@type":"Service",
не статья, не главная, не /app, не хаб/контакты/«об Олеге», не марка (title « — модели»), ru. Красный: НОВАЯ (или открытая из noindex)
услуга < 1 500 слов или FAQ < 10; изменённая услуга была ≥ 1 500 слов и стала меньше; FAQ был ≥ 10 и стал меньше. Явный переспам у услуги
(новый, не было на прежней версии): главный запрос (из title, до телефона) в ≥ 80 % H2 при H2 ≥ 4, «запросный» список через запятую, скрытый
текст ≥ 30 слов (display:none / font-size:0 / вынос за экран вне меню, вкладок, ответов). ⚠ (не держит): давние услуги ниже стандарта — список
(Олег не развивает AdBlue, снятие ограничения и — только на эталоне — вскрытие; помечены, 1.21.1: на mir-auto вскрытие — свой мастер); топ-спрос (ЭБУ, диагностика, автоэлектрик) < 2 500; марка ниже черновика
800 слов / FAQ 6; переспам по признакам (запрос в ≥ 50 % H2, > 6 раз или чаще 1 на 250 слов, дважды рядом, в alt, title/H1, блоки городов,
один анкор > 3 раз или подряд, «подробнее/здесь»); у марок, статей, кодов, студии, языковых версий — всё только ⚠. Потолка слов нет
(Олег 14.12). Межсайтовая похожесть: изменённая/новая страница > 50 % 5-словных шинглов (как 1.16) со страницей ДРУГОГО нашего сайта — ⚠;
сравнивается с другими сайтами этой выкладки (sites-www) и со слепком cross_sites.sig рядом с инструментом (выборка шинглов; обновить —
text_loss_gate_sync.py --cross-refresh). Исключение красного — строка `стандарт: <адрес> | <дата> | слово Олега: …` в docs/text-loss-ok.txt.
Чужой номер на странице (1.22, 14.12.2026, С9-6, урок ГБО 13.12): чей номер у страницы — по title (формула Олега: направление + город +
телефон + имя), иначе по реестру (адрес → свой мастер из sites/<сайт>/project.json niche.page_contacts), иначе главный номер сайта.
Реестр — masters_phones.json рядом с инструментом (src/marshruty.json + sites/*/project.json: phone, phone2, whatsapp, page_contacts;
обновить — text_loss_gate_sync.py --phones-refresh или --phones-build). Красный: на новой/изменённой странице кнопка tel:/WhatsApp, schema
telephone или видимый текст <main> несут номер ДРУГОГО нашего мастера, либо кнопка tel:/WhatsApp ведёт на номер вне реестра. На главной,
«Контактах», хабе «Услуги», «О нас» номера мастеров своего сайта разрешены. ⚠ (не держит): незнакомый номер в тексте, неполный номер
(«+7 …» из 10 цифр), давнее (было и на прежней версии). Исключение — строка `номер: <адрес> | <дата> | слово Олега: …` в docs/text-loss-ok.txt.
Исключения — только на своём сайте (1.22.1, 14.12.2026, «Главная»: «/» от 05.12 — главная эталона — молча прощал пропажу картинок
и ссылок на главной mir-auto). Строка с доменом (mir-auto.kz/адрес/) — на этом домене; строка без домена — на сайте репо, в чьём
docs/text-loss-ok.txt она записана (avtoelektrik-pro-www → эталон, avtoelektrik-app → help, pdd-pro-www → pdd); в sites-www вместо
домена можно папку (oneservice/…); в общем файле avtoelektrik-src строка без домена не действует (⚠ со счётом). Файл исключений репо
источника читается и из git-коммита (клон без рабочего дерева). Ключ страницы — «<сайт>::<адрес>».
Версия 1.22.5 (14.12.2026, «Главная»): (а) mir-auto.kz — 10 новых за выкладку, 10 за сутки (окно 24 ч до выкладки, считая её саму;
сверх — красный), 70 за 7 дней (было 10 / 10). Олег 14.12 ~21:50: «будем выпускать по 10 страниц в день допустим чтобы их сразу
индексировать если индекса не хватает значит выпускаем меньше чтобы у нас не было выходящих страницы без индексации гугла». Остальные
сайты sites-www — как были. Шаг лесенки строкой docs/new-pages-limits.txt двигает и суточный лимит. (б) Папка --subdir, где в «стало»
нет ни одной страницы .html (опечатка: oneservice.kz/site вместо oneservice/site), — красный «папка не найдена или пустая»
с подсказкой похожей папки; раньше гейт видел 0 страниц и писал зелёный.
Версия 1.22.3 (14.12.2026, «Главная»): ротация новостей — новая новость встаёт первой, самая старая уходит из блоков «свежие
новости / Ещё по теме»; это не «пропали ссылки», если сама старая новость осталась в сборке и на странице появилась новая (Олег 14.12:
«новая пришла одну старую убираем у этой сути так и работала новостная схема»). Удалённая новость по-прежнему красная («ссылается на удалённый файл»).
Версия 1.22.2 (14.12.2026, «Главная»): (а) относительные ссылки со страниц-файлов (/kody/p0a80/en.html) считаются от самого файла —
раньше база была «…/en.html/», и у en/kk «0 ссылок с открытых страниц» (порог готовности 1.16, сироты, достижимость); нашла сессия
gibridy-research. (б) Ссылка на несуществующий якорь: href="#id" или "/страница#id", а на целевой странице нет id (или <a name>) —
красный, если такого битого якоря не было на прежней версии страницы-источника (давний — ⚠). Источники — все страницы сайта (в корне
> 3000 страниц, help, — только новые и изменённые). Не проверяются «#», «#top», маршруты «#!…»/«#/…», «#:~:text=», якоря со «=»,
ссылки внутри <script>, цели-оболочки приложения (нет <main>, свой скрипт: главная help). Исключение — только строка
`якорь: <адрес страницы-источника> | <дата> | слово Олега: …` (обычная строка страницы битый якорь не прощает).
Версия 1.6 (08.12.2026, Олег: «всё что можешь сам делать сравнивать сверять так же сам делай»; правило 06.12 «Счётчики с первого
дня»: GA4 + Яндекс.Метрика): только ужесточение — счётчики Google (googletagmanager.com) и Яндекс.Метрика (mc.yandex.ru)
проверяются по отдельности: красный, если со страницы пропал ЛЮБОЙ из тех, что на ней были (раньше хватало одного из двух —
пропажа Метрики при живом GA4 проходила молча). Пропажу счётчика прощает только запись в docs/text-loss-ok.txt, где слово
Олега — про счётчик (счётчик / Метрика / Analytics / GA4 / GTM): записи про noindex, текст и т. п. её больше не прикрывают.
Остальные проверки и пороги — как в 1.5.2.
Версия 1.5.2 (08.12.2026, Олег: «да»): только скорость — пороги и проверки те же, что в 1.5. Пакетная докачка страниц в частичном
клоне (Action) молча не работала (git fetch без fetch.negotiationAlgorithm=noop падал), и git тянул страницы по одной: на help
(~9 700 страниц) проверка ссылок на удалённые файлы читает все страницы и не укладывалась в 15 минут. Теперь докачка одним запросом
(как это делает сам git), уже докачанное не запрашивается повторно, сбой докачки виден в логе.
Версия 1.5 (07.12.2026); 1.4 (06.12.2026): 1.1 — CRLF не изменение; 1.2 — guard() для публикаторов и --host; 1.3 — полный список страниц в начале, отчёт для issue укладывается в лимит. Копия лежит в .github/text_loss_gate.py каждого репо сайта (секретов нет); обновлять копии — cp tools/text_loss_gate.py.
"""
import argparse
import fnmatch
import hashlib
import html
import os
import re
import subprocess
import sys
import time
from html.parser import HTMLParser

VERSION = "1.22.5"
DEFAULT_MIN_WORDS = 25
DEFAULT_MIN_PCT = 3.0
OK_FILE_REL = "docs/text-loss-ok.txt"

# что не считается видимым текстом страницы
SKIP_TAGS = {"head", "header", "nav", "footer", "script", "style", "svg", "noscript", "template"}
# блочные теги — граница «строки» (чтобы показать ушедшие строки, а не кашу из слов)
BLOCK_TAGS = {
    "address", "article", "aside", "blockquote", "body", "br", "caption", "dd", "details", "dialog", "div", "dl", "dt",
    "fieldset", "figcaption", "figure", "form", "h1", "h2", "h3", "h4", "h5", "h6", "hr", "legend", "li", "main", "menu",
    "ol", "option", "p", "pre", "section", "summary", "table", "tbody", "td", "tfoot", "th", "thead", "tr", "ul", "button",
    "label", "select", "textarea",
}


# ---------------------------------------------------------------- разбор страницы
class _Visible(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.lines = []
        self._cur = []

    def _flush(self):
        if self._cur:
            s = " ".join("".join(self._cur).split())
            if s:
                self.lines.append(s)
            self._cur = []

    def handle_starttag(self, tag, attrs):
        if tag == "body":          # незакрытый <head> не должен «съесть» страницу
            self.skip = 0
        if tag in SKIP_TAGS:
            self._flush()
            self.skip += 1
        elif tag in BLOCK_TAGS:
            self._flush()

    def handle_startendtag(self, tag, attrs):
        # <svg/>, <br/>: счётчик пропуска не трогаем, br — граница строки
        if tag in BLOCK_TAGS and tag not in SKIP_TAGS:
            self._flush()

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS:
            self._flush()
            if self.skip:
                self.skip -= 1
        elif tag in BLOCK_TAGS:
            self._flush()

    def handle_data(self, data):
        if not self.skip:
            self._cur.append(data)

    def close(self):
        super().close()
        self._flush()


def visible_lines(raw):
    """Байты страницы -> список строк видимого текста."""
    text = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else raw
    p = _Visible()
    try:
        p.feed(text)
        p.close()
    except Exception:  # битая вёрстка: берём, что успели
        p._flush()
    return p.lines


def count_words(lines):
    return sum(len(s.split()) for s in lines)


_WORD = re.compile(r"\w+", re.U)


def _tokens(s):
    return _WORD.findall(s.casefold())


def gone_lines(old_lines, new_lines, shingle=4, same=0.8):
    """Строки старой версии, которых в новой нет. Строка, перенесённая или склеенная с соседней
    (80 % её четвёрок слов есть в новой странице), потерей не считается."""
    new_toks = []
    for s in new_lines:
        new_toks += _tokens(s)
    new_sh = {tuple(new_toks[i:i + shingle]) for i in range(len(new_toks) - shingle + 1)}
    new_keys = {" ".join(_tokens(s)) for s in new_lines}
    out = []
    for s in old_lines:
        t = _tokens(s)
        if not t or " ".join(t) in new_keys:
            continue
        if len(t) >= shingle:
            sh = [tuple(t[i:i + shingle]) for i in range(len(t) - shingle + 1)]
            if sum(1 for x in sh if x in new_sh) / len(sh) >= same:
                continue
        out.append(s)
    return out


# ---------------------------------------------------------------- источники
def die(msg):
    """Ошибка запуска (не потеря текста): код выхода 2."""
    print(msg, file=sys.stderr)
    sys.exit(2)


def _git(repo, *args, inp=None):
    return subprocess.run(["git", "-C", repo, *args], input=inp, capture_output=True)


_KNOWN_BLOBS = set()   # id блобов из деревьев git, что читал GitSource.files() — для DirSource.token


def _blob_sha(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


class Source:
    """label, files() -> {путь_от_корня_источника: токен}, read(путь) -> bytes. Пути с «/»."""
    label = "?"

    def files(self):
        raise NotImplementedError

    def read(self, path):
        raise NotImplementedError

    def prefetch(self, paths):
        pass

    def read_any(self, path):
        """Любой файл (robots.txt, sitemap.xml) — bytes или None, если его нет."""
        return None

    def all_files(self):
        """Все файлы источника (не только страницы) — set путей с «/»."""
        return set()


class DirSource(Source):
    def __init__(self, root):
        self.root = os.path.abspath(root)
        self.label = "папка " + root
        self._cache = {}

    def files(self):
        out = {}
        for d, dirs, fs in os.walk(self.root):
            dirs[:] = [x for x in dirs if x not in (".git", "node_modules")]
            for f in fs:
                if f.lower().endswith((".html", ".htm")):
                    full = os.path.join(d, f)
                    rel = os.path.relpath(full, self.root).replace(os.sep, "/")
                    out[rel] = None
        return out

    def read(self, path):
        with open(os.path.join(self.root, path), "rb") as fh:
            return fh.read()

    def read_any(self, path):
        full = os.path.join(self.root, path)
        if not os.path.isfile(full):
            return None
        with open(full, "rb") as fh:
            return fh.read()

    def all_files(self):
        out = set()
        for d, dirs, fs in os.walk(self.root):
            dirs[:] = [x for x in dirs if x not in (".git", "node_modules")]
            for f in fs:
                out.add(os.path.relpath(os.path.join(d, f), self.root).replace(os.sep, "/"))
        return out

    def token(self, path):
        # CRLF/LF не считаем изменением: в git страницы лежат с LF, а файлы сборки на Windows бывают с CRLF.
        # Но если байты файла в точности равны блобу из сравниваемого дерева git (там страница сама лежит с CRLF) — это
        # та же страница: берём хэш как есть. Иначе страница, байт в байт равная HEAD, считалась «изменённой» (10.12:
        # 15 страниц курса «Как пользоваться», в git с CRLF, давали ложный красный «нет значка» в выкладке, что их не трогала).
        data = self.read(path)
        if b"\r\n" in data:
            raw = _blob_sha(data)
            if raw in _KNOWN_BLOBS:
                return raw
            data = data.replace(b"\r\n", b"\n")
        return _blob_sha(data)


class GitSource(Source):
    def __init__(self, repo, ref):
        self.repo, self.ref = os.path.abspath(repo), ref
        self.label = f"{repo}@{ref}"
        r = _git(self.repo, "rev-parse", "--verify", "-q", ref + "^{commit}")
        if r.returncode:
            die(f"ОШИБКА: в {repo} нет коммита «{ref}» (для Action нужен fetch-depth ≥ 2 или fetch базы).")
        self.sha = r.stdout.decode().strip()
        self._proc = None
        self._tok = {}

    def files(self):
        r = _git(self.repo, "ls-tree", "-r", "-z", self.sha)
        if r.returncode:
            die("ОШИБКА git ls-tree: " + r.stderr.decode("utf-8", "replace"))
        out = {}
        for ent in r.stdout.split(b"\0"):
            if not ent:
                continue
            meta, _, path = ent.partition(b"\t")
            path = path.decode("utf-8", "replace")
            if path.lower().endswith((".html", ".htm")):
                out[path] = meta.split()[2].decode()
        self._tok = out
        _KNOWN_BLOBS.update(out.values())
        return out

    def token(self, path):
        return self._tok[path]

    def all_files(self):
        if getattr(self, "_all", None) is None:
            r = _git(self.repo, "ls-tree", "-r", "-z", "--name-only", self.sha)
            if r.returncode:
                die("ОШИБКА git ls-tree: " + r.stderr.decode("utf-8", "replace"))
            self._all = {x.decode("utf-8", "replace") for x in r.stdout.split(b"\0") if x}
        return self._all

    def read_any(self, path):
        r = _git(self.repo, "show", f"{self.sha}:{path}")
        return r.stdout if r.returncode == 0 else None

    def _promisor_remote(self):
        r = _git(self.repo, "config", "--get", "extensions.partialclone")
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.decode().strip()
        r = _git(self.repo, "config", "--get-regexp", r"^remote\..*\.promisor$")
        for line in r.stdout.decode().splitlines():
            k, _, v = line.partition(" ")
            if v.strip() == "true":
                return k.split(".")[1]
        return ""

    def prefetch(self, paths):
        """В частичном клоне (--filter=blob:none) одним запросом докачать нужные страницы, а не по одной.
        1.5.2: fetch.negotiationAlgorithm=noop — так докачивает сам git; без него запрос по хешам страниц падал
        («did not send all necessary objects»), и страницы потом тянулись по одной (help: 9 700 запросов, > 15 минут)."""
        if getattr(self, "_remote", None) is None:
            self._remote = self._promisor_remote()
            self._fetched = set()
        if not self._remote:
            return
        shas = sorted({self._tok[p] for p in paths if p in self._tok} - self._fetched)
        if not shas:
            return
        for i in range(0, len(shas), 5000):
            part = shas[i:i + 5000]
            r = _git(self.repo, "-c", "fetch.negotiationAlgorithm=noop", "fetch", self._remote, "--no-tags",
                     "--no-write-fetch-head", "--recurse-submodules=no", "--filter=blob:none", "--stdin",
                     inp=("\n".join(part) + "\n").encode())
            if r.returncode:     # не страшно для результата (дочитает по одной), но медленно — пусть будет видно в логе
                print(f"⚠ докачка {len(part)} страниц одним запросом не удалась ({self.label}): "
                      + r.stderr.decode("utf-8", "replace").strip()[-300:], file=sys.stderr)
            else:
                self._fetched.update(part)

    def read(self, path):
        if self._proc is None:
            self._proc = subprocess.Popen(["git", "-C", self.repo, "cat-file", "--batch"],
                                          stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self._proc.stdin.write((self._tok[path] + "\n").encode())
        self._proc.stdin.flush()
        head = self._proc.stdout.readline().split()
        if len(head) < 3 or head[1] != b"blob":
            die(f"ОШИБКА: не удалось прочитать {path} из {self.label}")
        size = int(head[2])
        data = self._proc.stdout.read(size)
        self._proc.stdout.read(1)
        return data


class SubSource(Source):
    """Часть источника: только файлы под подпапкой, пути — от неё (build/x против клон@HEAD::site)."""

    def __init__(self, inner, sub):
        self.inner, self.sub = inner, sub.strip("/")
        self.label = f"{inner.label}::{self.sub}"

    def files(self):
        pre = self.sub + "/"
        return {p[len(pre):]: t for p, t in self.inner.files().items() if p.startswith(pre)}

    def token(self, path):
        return self.inner.token(self.sub + "/" + path)

    def read(self, path):
        return self.inner.read(self.sub + "/" + path)

    def prefetch(self, paths):
        self.inner.prefetch([self.sub + "/" + p for p in paths])

    def read_any(self, path):
        return self.inner.read_any(self.sub + "/" + path)

    def all_files(self):
        pre = self.sub + "/"
        return {p[len(pre):] for p in self.inner.all_files() if p.startswith(pre)}


def split_spec(spec):
    """«что::подпапка» -> (что, подпапка|'')"""
    if "::" in spec:
        a, _, b = spec.rpartition("::")
        return a, b
    return spec, ""


def make_source(spec):
    base, sub = split_spec(spec)
    if os.path.isdir(base):
        src = DirSource(base)
    elif "@" in base and os.path.isdir(base.rsplit("@", 1)[0]):
        src = GitSource(*base.rsplit("@", 1))
    else:
        die(f"ОШИБКА: «{spec}» — не папка и не «путь_к_репо@коммит»")
    return SubSource(src, sub) if sub else src


# ---------------------------------------------------------------- страницы, адреса, исключения
def split_root(path, subdirs):
    """-> (host, url_path) или None, если файл вне --subdir. subdirs=[''] — всё дерево."""
    if re.match(r"(?:.*/)?(?:google[0-9a-f]+|yandex_[0-9a-f]+)\.html?$", path, re.I):   # файлы подтверждения прав поисковиков (Google/Yandex) — служебные, не страницы сайта
        return None
    parts = path.split("/")
    for sd in subdirs:
        sp = [x for x in sd.strip("/").split("/") if x]
        n = len(sp)
        if n == 0:
            return "", "/" + "/".join(parts)
        if len(parts) > n and fnmatch.fnmatchcase("/".join(parts[:n]), "/".join(sp)):
            return (parts[0] if n > 1 else ""), "/" + "/".join(parts[n:])
    return None


def url_of(rest):
    rest = re.sub(r"index\.html?$", "", rest)
    return rest if rest else "/"


def norm_key(s):
    s = s.strip()
    s = re.sub(r"^https?://", "", s)
    s = re.sub(r"index\.html?$", "", s)
    return s.strip("/")


# 1.22.1 (14.12, «Главная»): исключение действует только на СВОЁМ сайте. Строка с доменом — на этом домене; строка без домена —
# на сайте репо, в чьём docs/text-loss-ok.txt она записана (avtoelektrik-pro-www → эталон, avtoelektrik-app → help, pdd-pro-www →
# pdd); в sites-www вместо домена можно папку сайта (oneservice/…); в общем файле avtoelektrik-src строка без домена не действует.
# Раньше ключ главной в одно-сайтовом прогоне был пустым («/» = index.html), и «/» от 05.12 прощал главную ЛЮБОГО сайта (mir-auto).
_RUN_SITE = ""          # сайт прогона, если адрес страницы его не несёт (эталон, help, pdd, папка одного сайта sites-www)
_OK_PREFIXES = None     # префиксы строк исключений с адресом страницы (готовность:, стандарт:, номер:) — заполняется лениво
_OK_DOMAIN = re.compile(r"^[a-z0-9-]+(?:\.[a-z0-9-]+)*\.([a-z]{2,})$")
_OK_NOT_TLD = {"html", "htm", "xml", "txt", "json", "js", "css", "php", "svg", "png", "jpg", "webp", "ico"}


def _ok_site(s):
    """Метка сайта для привязки исключений: «www.mir-auto.kz» / «https://mir-auto.kz» -> «mir-auto.kz»; папка «oneservice» -> «oneservice.kz»."""
    s = re.sub(r"^https?://", "", (s or "").strip().lower()).strip("/")
    s = s.split("/", 1)[0]
    if s.startswith("www."):
        s = s[4:]
    return (s + ".kz") if s and "." not in s else s


def _ok_domain(seg):
    m = _OK_DOMAIN.match((seg or "").lower())
    return bool(m) and m.group(1) not in _OK_NOT_TLD


def page_keys(path, host, url):
    """Ключи страницы для сверки с исключениями: «<сайт>::<путь файла>» и «<сайт>::<адрес>» (1.22.1 — с сайтом)."""
    site = _ok_site(host) or _RUN_SITE
    pth, adr = norm_key(path), norm_key(url)
    for pre in {host.strip("/"), site} - {""}:
        if pth == pre or pth.startswith(pre + "/"):
            pth = pth[len(pre):].lstrip("/")
        if adr == pre or adr.startswith(pre + "/"):
            adr = adr[len(pre):].lstrip("/")
    return {f"{site}::{pth}", f"{site}::{adr}"}


def _ok_owner(root):
    """Репо, где лежит файл исключений: origin клона (иначе имя папки)."""
    r = _git(root, "remote", "get-url", "origin") if os.path.isdir(root) else None
    if r is not None and r.returncode == 0 and r.stdout.strip():
        return r.stdout.decode().strip().rstrip("/").rsplit("/", 1)[-1].replace(".git", "")
    return os.path.basename(os.path.abspath(root))


def _ok_bind(key, owner):
    """Ключ строки -> «[префикс]<сайт>::<адрес>» или None (строка без домена в общем файле: не к чему привязать)."""
    global _OK_PREFIXES
    if _OK_PREFIXES is None:
        _OK_PREFIXES = [norm_key(x) for x in (READY_PREFIX, STD_PREFIX, PHONE_PREFIX, ANCHOR_PREFIX)]
    if key.startswith(norm_key(NEW_OK_PREFIX)):        # лимит-новых: <сайт> — сайт и так назван в строке
        return key
    pref = next((x for x in _OK_PREFIXES if key.startswith(x)), "")
    rest = norm_key(key[len(pref):].strip())
    first = rest.split("/", 1)[0]
    if _ok_domain(first):
        site, rest = _ok_site(first), rest[len(first):].lstrip("/")
    elif owner in REPO_SITE:
        site = REPO_SITE[owner]
    elif owner == "sites-www" and first and "." not in first and not key[len(pref):].strip().startswith("/"):
        site, rest = _ok_site(first), rest[len(first):].lstrip("/")      # папка сайта: oneservice/en/
    else:
        return None
    return f"{pref}{site}::{rest}"


def load_ok(files, texts=()):
    """files — пути docs/text-loss-ok.txt на диске; texts — [(подпись, текст, репо)] (файл из git-коммита источника).
    -> (записи [(ключ «[префикс]сайт::адрес», дата, до_слов|None, текст, файл, номер)], предупреждения)."""
    entries, warns = [], []
    seen, seen_e, seen_w = set(), set(), set()
    srcs = []
    for f in files:
        f = os.path.abspath(f)
        if f in seen or not os.path.isfile(f):
            continue
        seen.add(f)
        with open(f, encoding="utf-8", errors="replace") as fh:
            srcs.append((f, fh.read(), _ok_owner(os.path.dirname(os.path.dirname(f)))))
    srcs += list(texts)
    for f, text, owner in srcs:
        label = f"{owner}/{OK_FILE_REL}" if f.replace("\\", "/").endswith(OK_FILE_REL) else os.path.basename(f)
        loose = 0
        for n, line in enumerate(text.splitlines(), 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = [p.strip() for p in line.split("|")]
            ok = len(parts) >= 3 and re.search(r"\d{4}-\d{2}-\d{2}|\d{2}\.\d{2}\.\d{4}", parts[1] or "") \
                and re.match(r"(?i)слово\s+олега\s*:\s*\S{3,}", "|".join(parts[2:]))
            if not ok:
                w = (f"{label}:{n}: строка не действует (нужно: страница | дата | слово Олега: …) — «{line[:80]}»")
                if w not in seen_w:
                    seen_w.add(w)
                    warns.append(w)
                continue
            key = _ok_bind(norm_key(parts[0]), owner)
            if key is None:
                loose += 1
                continue
            m = re.search(r"до\s+(\d+)\s+слов", "|".join(parts[2:]), re.I)
            e = (key, parts[1], int(m.group(1)) if m else None, "|".join(parts[2:]), f, n)
            if e[:4] not in seen_e:
                seen_e.add(e[:4])
                entries.append(e)
        if loose:
            w = (f"{label}: строк без домена — {loose}; не действуют (1.22.1: исключение — только для своего сайта; в общем файле "
                 f"{owner} пишите с доменом: mir-auto.kz/адрес/ — или в docs/ репо самого сайта)")
            if w not in seen_w:
                seen_w.add(w)
                warns.append(w)
    return entries, warns


def _run_site(args, old, new):
    """Сайт прогона для ключей страниц без домена: --host, папка одного сайта sites-www (…::mir-auto.kz/site), репо эталона/help/pdd."""
    if args.host:
        return _ok_site(args.host)
    for src in (new, old):
        if isinstance(src, SubSource):
            first = src.sub.split("/", 1)[0]
            if _ok_domain(first) or (first and first not in _FOLDER_KEYS and "/" in src.sub):
                return _ok_site(first)
    return REPO_SITE.get(_repo_name(args), "")


def git_ok_texts(old, new):
    """docs/text-loss-ok.txt из git-коммита источника (клон без рабочего дерева тоже): «стало», а если оно не git — «было»."""
    out = []
    for src in (new, old):
        g = src.inner if isinstance(src, SubSource) else src
        if isinstance(g, GitSource):
            r = _git(g.repo, "show", f"{g.sha}:{OK_FILE_REL}")
            if r.returncode == 0:
                out.append((f"{g.repo}@{g.sha[:8]}:{OK_FILE_REL}", r.stdout.decode("utf-8", "replace"), _ok_owner(g.repo)))
            break
    return out


def find_ok_files(args):
    """docs/text-loss-ok.txt: в репо/папке «как стало», в репо/папке «как было», рядом с инструментом (src/docs, <репо>/.github/)."""
    cands = list(args.ok_file or [])
    if not args.ok_file:
        roots = []
        for spec in (args.new, args.old):
            base = split_spec(spec)[0]
            roots.append(base.rsplit("@", 1)[0] if (not os.path.isdir(base) and "@" in base) else base)
        here = os.path.dirname(os.path.abspath(__file__))
        roots += [os.path.join(here, ".."), os.path.join(here, "..", "..")]
        cands += [os.path.join(r, OK_FILE_REL) for r in roots]
    return cands


# ---------------------------------------------------------------- сравнение
def compare(old, new, subdirs, min_words, min_pct, warn_line_words=0, host=""):
    ofiles, nfiles = old.files(), new.files()
    opaths = {p: split_root(p, subdirs) for p in ofiles}
    npaths = {p: split_root(p, subdirs) for p in nfiles}
    # host — метка сайта, когда --subdir/::подпапка её не даёт (sites-www: «домен» для адресов и исключений)
    opaths = {p: (v[0] or host, v[1]) for p, v in opaths.items() if v}
    npaths = {p: (v[0] or host, v[1]) for p, v in npaths.items() if v}

    # какие страницы реально изменились (одинаковый git-хеш — не читаем)
    def tok(src, files, p):
        return files[p] if files[p] is not None else src.token(p)

    changed = []
    for p in npaths:
        if p in opaths:
            if tok(old, ofiles, p) != tok(new, nfiles, p):
                changed.append(p)
    vanished = [p for p in opaths if p not in npaths]
    old.prefetch(changed + vanished)
    new.prefetch(changed)

    rows = []
    total_old = total_new = text_changed = 0
    # сумма слов — только по изменённым страницам (неизменённые не читаем)
    for p in changed:
        host, rest = npaths[p]
        ol = visible_lines(old.read(p))
        nl = visible_lines(new.read(p))
        a, b = count_words(ol), count_words(nl)
        total_old += a
        total_new += b
        if ol != nl:
            text_changed += 1
        loss = a - b
        flagged = a > 0 and loss >= min_words and loss * 100.0 / a >= min_pct
        gone = gone_lines(ol, nl) if (flagged or (warn_line_words and loss > 0)) else []
        warn = [] if flagged else [x for x in gone if len(x.split()) >= warn_line_words > 0]
        rows.append(dict(path=p, host=host, url=url_of(rest), old=a, new=b, flagged=flagged,
                         gone=gone if flagged else [], warn=warn, kind="drop"))
    for p in vanished:
        host, rest = opaths[p]
        ol = visible_lines(old.read(p))
        a = count_words(ol)
        total_old += a
        rows.append(dict(path=p, host=host, url=url_of(rest), old=a, new=0, flagged=True, gone=ol, warn=[], kind="gone"))
    added = [p for p in npaths if p not in opaths]
    stats = dict(pages_old=len(opaths), pages_new=len(npaths), changed=len(changed), text_changed=text_changed, added=len(added),
                 vanished=len(vanished), words_old=total_old, words_new=total_new)
    return rows, stats


# ---------------------------------------------------------------- индексация (Олег 06.12.2026)
def _closed(raw):
    """meta robots / googlebot / yandex с noindex."""
    s = raw[:300000].decode("utf-8", "replace")
    for m in re.finditer(r"<meta\b[^>]*>", s, re.I):
        tag = m.group(0).lower()
        if re.search(r"name\s*=\s*[\"']?(robots|googlebot|yandex)\b", tag) and "noindex" in tag:
            return True
    return False


COUNTERS = (("Google Analytics (GA4/GTM)", "googletagmanager.com"), ("Яндекс.Метрика", "mc.yandex.ru"))
COUNTER_WHY = "пропал счётчик"
COUNTER_OK = re.compile(r"(?i)сч[её]тчик|метрик|analytics|\bga4\b|\bgtm\b")   # исключение на пропажу счётчика — только с этими словами


def _counters(raw):
    """Какие счётчики есть на странице (1.6: каждый по отдельности — раньше хватало любого одного из двух)."""
    s = raw.decode("utf-8", "replace")
    return {name for name, mark in COUNTERS if mark in s}


def _robots_closed(raw):
    """Для каких роботов robots.txt закрывает сайт целиком (Disallow: /)."""
    agent, out = None, set()
    for line in (raw or b"").decode("utf-8", "replace").splitlines():
        line = line.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        k, v = [x.strip() for x in line.split(":", 1)]
        k = k.lower()
        if k == "user-agent":
            agent = v.lower()
        elif k == "disallow" and v == "/" and agent in ("*", "googlebot", "yandex"):
            out.add(agent)
    return out


def index_check(old, new, subdirs, host=""):
    """-> [(путь, сайт, адрес, что случилось)] — только ухудшения «было → стало». Неизменённые страницы не читаем."""
    ofiles, nfiles = old.files(), new.files()
    npaths = {p: split_root(p, subdirs) for p in nfiles}
    npaths = {p: (v[0] or host, v[1]) for p, v in npaths.items() if v}

    def tok(src, files, p):
        return files[p] if files[p] is not None else src.token(p)

    changed = [p for p in npaths if p in ofiles and tok(old, ofiles, p) != tok(new, nfiles, p)]
    old.prefetch(changed)
    new.prefetch(changed)
    probs = []
    for p in changed:
        hst, rest = npaths[p]
        oraw, nraw = old.read(p), new.read(p)
        if not _closed(oraw) and _closed(nraw):
            probs.append((p, hst, url_of(rest), "была открыта для поиска — стала noindex"))
        lost = _counters(oraw) - _counters(nraw)
        if lost:
            probs.append((p, hst, url_of(rest), "пропал счётчик: " + " и ".join(n for n, _m in COUNTERS if n in lost)
                           + " (собрано не в боевом режиме?)"))
    roots = sorted({(p[:-len(p.rsplit("/", 1)[-1])], hst) for p, (hst, rest) in npaths.items() if url_of(rest) == "/"})
    for pre, hst in roots:
        ro, rn = old.read_any(pre + "robots.txt"), new.read_any(pre + "robots.txt")
        newly = _robots_closed(rn) - _robots_closed(ro)
        if newly:
            probs.append((pre + "robots.txt", hst, "/robots.txt", "robots.txt закрывает сайт (Disallow: / для " + ", ".join(sorted(newly)) + ")"))
        if old.read_any(pre + "sitemap.xml") is not None and new.read_any(pre + "sitemap.xml") is None:
            probs.append((pre + "sitemap.xml", hst, "/sitemap.xml", "пропала карта сайта sitemap.xml"))
    return probs


# ---------------------------------------------------------------- help: открыто только по списку (1.20, Олег 11.12.2026)
HELP_HOST = "help.avtoelektrik-pro.kz"
HELP_ALLOW_NAME = "help_index_allow.txt"
HELP_WHY_CLOSED = "была открыта для поиска — стала noindex"
HELP_CLEANUP_OK = ("чистка help по списку help_index_allow.txt (слово Олега 11.12: «Нет вопросов нет всё отлично»; "
                   "план на пн 14.12)")
_HELP_KEEP = re.compile(r"^/(google[0-9a-f]+|yandex_[0-9a-f]+|404)\.html$")


def help_allow(args):
    """-> (открытые пути, {переехавший путь: адрес}) для выкладки help, иначе None (другой сайт или списка нет).
    Список — рядом с инструментом (src/tools), для Action в репо сайта — docs/help_index_allow.txt."""
    repo = _repo_name(args)
    if REPO_SITE.get(repo) != HELP_HOST and repo != HELP_HOST:
        return None
    cands = [os.path.join(os.path.dirname(os.path.abspath(__file__)), HELP_ALLOW_NAME)]
    cands += [os.path.join(r, "docs", HELP_ALLOW_NAME) for r in _roots(args)]
    for f in cands:
        if os.path.isfile(f):
            allow, moved = set(), {}
            with open(f, encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    line = line.split("#", 1)[0].strip()
                    if line.startswith("301 "):
                        src, _, dst = line[4:].partition("->")
                        moved[src.strip()] = dst.strip()
                    elif line:
                        allow.add(line)
            return allow, moved
    return None


def help_reopen_check(old, new, subdirs, allow, moved, host=""):
    """Изменённые и новые страницы help, открытые для поиска, которых нет в списке (кто-то вернул мимо лесенки)."""
    ofiles, nfiles = old.files(), new.files()
    npaths = {p: split_root(p, subdirs) for p in nfiles}
    npaths = {p: (v[0] or host, v[1]) for p, v in npaths.items() if v and p.endswith(".html")}

    def tok(src, files, p):
        return files[p] if files[p] is not None else src.token(p)

    changed = [p for p in npaths if p not in ofiles or tok(old, ofiles, p) != tok(new, nfiles, p)]
    new.prefetch(changed)
    probs = []
    for p in changed:
        hst, rest = npaths[p]
        url = url_of(rest)
        if url in allow or url in moved or _HELP_KEEP.match(url) or not _newidx_page(new.read(p)):
            continue
        probs.append((p, hst, url, "открыта для поиска, но нет в списке help (tools/help_index_allow.txt)"))
    return probs


def render_index(idx, allowed, md=False):
    L = [""]
    many = {}
    for row in allowed:
        many[row[4]] = many.get(row[4], 0) + 1
    for ok, n in many.items():
        if n > 20 and ok == HELP_CLEANUP_OK:
            L.append(f"✔ индексация, разрешено словом Олега: страниц {n} — {ok}")
    allowed = [row for row in allowed if not (row[4] == HELP_CLEANUP_OK and many[row[4]] > 20)]
    for p, hst, url, why, ok in allowed:
        L.append(f"✔ индексация, разрешено словом Олега: {(hst + url) if hst else url} — {why} — {ok}")
    if not idx:
        L.append("ИНДЕКСАЦИЯ НЕ ХУЖЕ, ЧЕМ БЫЛО ✅" if not md else "Индексация не хуже, чем была.")
        return "\n".join(L)
    L.append(f"ЗАКРЫВАЕТСЯ ОТ ПОИСКА ❌ — {len(idx)}. Не публиковать: Google и Яндекс выкинут из выдачи. "
             "Собрать в боевом режиме (avtoelektrik-pro: AEP_PROD=1) или убрать noindex.")
    for p, hst, url, why in idx[:200]:
        L.append(("- " if md else "  ") + f"{(hst + url) if hst else url} — {why}  [{p}]")
    if len(idx) > 200:
        L.append(f"  … и ещё {len(idx) - 200}")
    return "\n".join(L)


# ---------------------------------------------------------------- новые страницы в индексе (1.12, Олег 10.12.2026; 1.13 — «лесенка», 11.12.2026)
NEW_INDEX_MAX = 10            # неизвестный сайт (1.13); раньше для всех было 20
NEW_OK_PREFIX = "лимит-новых:"
LIMITS_FILE_REL = "docs/new-pages-limits.txt"
WEEK_DAYS = 7
WEEK_RED_X = 1.5              # недельная норма превышена в 1,5 раза → красный (в пределах 1,0–1,5 — только предупреждение)
LADDER_MAX_X = 2              # шаг лесенки по данным: не больше ×2 к прошлому действующему лимиту
# репо сайта -> сайт (в репо сайта подпапка «site»/«www» — не имя; sites-www различает сайты по домену-папке)
REPO_SITE = {"avtoelektrik-pro-www": "avtoelektrik-pro.kz", "avtoelektrik-app": "help.avtoelektrik-pro.kz", "pdd-pro-www": "pdd-pro.kz"}
# Стартовые лимиты по правилу Олега 10–11.12 («лесенка», CLAUDE.md проекта): (за выкладку, за 7 дней, лимит «после паузы», шаг по файлу разрешён)
SITE_LIMITS = {
    "avtoelektrik-pro.kz": (20, 50, None, True),                 # эталон: 20 / 50 в неделю
    "help.avtoelektrik-pro.kz": (10, 10, None, False),           # help (пострадавший): только слово Олега, строка в new-pages-limits.txt не действует
    # pdd-pro.kz: пауза с 11.12 — Google взял 4 из 146, новые страницы стоят, пока не возьмёт >= 40 %. Снять записью в docs/new-pages-limits.txt
    # (старт после паузы — как у новых сайтов: 15 за выкладку, лесенка от него).
    "pdd-pro.kz": (0, 0, 15, True),
    "oneservice": (20, 30, None, True),                          # OneService (sites-www): Олег 14.12 «Да сразу» — готовое открываем сразу, без «по 3»
                                                                 # (было 3 / 6 — Олег 11.12 «ставь по три за раз»); качество держит порог готовности 1.16
    "mir-auto.kz": (10, 70, None, True),                         # Мир Авто (1.22.5): Олег 14.12 ~21:50 «будем выпускать по 10 страниц в день… чтобы их
                                                                 # сразу индексировать если индекса не хватает значит выпускаем меньше» — 10 за выкладку,
                                                                 # 10 за сутки (SITE_DAY_LIMITS), 70 за 7 дней (было 10 / 10)
}
# Суточный лимит новых страниц (1.22.5): окно — 24 часа до выкладки (коммит репо состоянием на «выкладка − 24 ч»), считаются и страницы этой выкладки.
# Красный — больше лимита (квота GSC «Запросить индексирование» ~10 в день: что не отправили в индексацию — не выпускаем).
SITE_DAY_LIMITS = {"mir-auto.kz": 10}
DAY_HOURS = 24
SITES_WWW_DEFAULT = (10, 10, None, True)                         # остальные сайты мастеров (sites-www, вкл. mir-auto): 10 / 10
UNKNOWN_LIMIT = (NEW_INDEX_MAX, 10, None, True)                  # неизвестный сайт: 10 / 10
_META_REFRESH = re.compile(rb"<meta\b[^>]*http-equiv\s*=\s*[\"']?refresh", re.I)
_FOLDER_KEYS = ("site", "www", "(корень)", "")


def _newidx_page(raw):
    """Страница, которая может попасть в индекс: не noindex, не заглушка-редирект."""
    return not _closed(raw) and not _META_REFRESH.search(raw[:20000])


def newidx_check(old, new, subdirs, host="", limit=NEW_INDEX_MAX):
    """-> {сайт: [(путь, сайт, адрес, почему)]} — новые страницы в индексе по сайтам (корням выкладки).
    «Новая» = в «стало» открыта для поиска, в «было» отсутствовала или была noindex."""
    ofiles, nfiles = old.files(), new.files()

    def tok(src, files, p):
        return files[p] if files[p] is not None else src.token(p)

    cand, added = [], set()
    for p in nfiles:
        v = split_root(p, subdirs)
        if not v or p.rsplit("/", 1)[-1].lower() == "404.html":
            continue
        if p not in ofiles:
            cand.append((p, v)); added.add(p)
        elif tok(old, ofiles, p) != tok(new, nfiles, p):
            cand.append((p, v))
    new.prefetch([p for p, _ in cand])
    maybe = [(p, v) for p, v in cand if _newidx_page(new.read(p))]
    old.prefetch([p for p, _ in maybe if p not in added])
    out = {}
    for p, v in maybe:
        why = "новая страница" if p in added else None
        if why is None:
            if not _closed(old.read(p)):
                continue
            why = "была noindex, открыта для поиска"
        hst, rest = v[0] or host, v[1]
        pre = p[:len(p) - len(rest) + 1]
        site = hst or pre.strip("/") or "(корень)"
        out.setdefault(site, []).append((p, hst, url_of(rest), why))
    return out


def _site_name(key, repo):
    """Корень выкладки («site», «www» или домен-папка sites-www) -> имя сайта."""
    if key in _FOLDER_KEYS and repo in REPO_SITE:
        return REPO_SITE[repo]
    return key


def builtin_limit(site, repo):
    """-> (за выкладку, за 7 дней, лимит после паузы, лесенка по файлу разрешена, как назван источник)."""
    s = norm_key(site)
    if s in SITE_LIMITS:
        return SITE_LIMITS[s] + ("встроенный",)
    if s.split(".")[0] == "oneservice":
        return SITE_LIMITS["oneservice"] + ("встроенный",)
    if repo == "sites-www" and s not in _FOLDER_KEYS:
        return SITES_WWW_DEFAULT + ("встроенный",)
    return UNKNOWN_LIMIT + ("встроенный, неизвестный сайт",)


def _same_site(who, site, key):
    who = norm_key(who)
    names = {norm_key(site), norm_key(key)}
    names |= {n[:-3] for n in list(names) if n.endswith(".kz")}
    return who == "*" or who in names or (who + ".kz") in names


def load_limits(files):
    """docs/new-pages-limits.txt -> (строки [(сайт, N, дата, основание, файл, номер)], предупреждения).
    Формат: «<сайт> | за выкладку N | дата | основание: GSC …». Строка без основания (или без даты, или без «за выкладку N») не действует."""
    rows, warns, seen = [], [], set()
    for f in files:
        f = os.path.abspath(f)
        if f in seen or not os.path.isfile(f):
            continue
        seen.add(f)
        with open(f, encoding="utf-8", errors="replace") as fh:
            for n, line in enumerate(fh, 1):
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = [p.strip() for p in line.split("|")]
                rest = "|".join(parts[1:])
                m_n = re.search(r"за\s+выкладку\s+(\d+)", rest, re.I)
                m_d = re.search(r"\d{4}-\d{2}-\d{2}|\d{2}\.\d{2}\.\d{4}", rest)
                m_b = re.search(r"основани[ея]\s*:\s*(\S[^|]{2,})", rest, re.I)
                if len(parts) < 3 or not (m_n and m_d and m_b):
                    warns.append(f"{os.path.basename(f)}:{n}: строка не действует (нужно: сайт | за выкладку N | дата | основание: …) — «{line[:80]}»")
                    continue
                rows.append((norm_key(parts[0]), int(m_n.group(1)), m_d.group(0), m_b.group(1).strip(), f, n))
    return rows, warns


def ladder_limit(site, key, base_rel, resume, file_ok, rows, base_src="встроенный"):
    """Лимит за выкладку с учётом шагов лесенки из файла. -> (лимит, источник, [заметки], [красное])."""
    mine = [r for r in rows if _same_site(r[0], site, key) and r[0] != "*"]
    if not mine:
        return base_rel, base_src, [], []
    if not file_ok:
        return base_rel, base_src, [f"{site}: строки в {LIMITS_FILE_REL} не действуют — для help шаг только словом Олега (строка «{NEW_OK_PREFIX}…»)"], []
    eff, src, notes, red = base_rel, base_src, [], []
    for i, (_w, n, date, basis, f, ln) in enumerate(mine):
        prev = eff if eff > 0 else (resume or 0)
        if prev and n > LADDER_MAX_X * prev:
            if i == len(mine) - 1:
                red.append(f"{site}: {os.path.basename(f)}:{ln} — за выкладку {n} при действующем {prev}: шаг больше ×{LADDER_MAX_X} — нужно «да» Олега "
                           f"(строку не применяю, лимит остаётся {eff}).")
            continue
        if not prev and n > 0 and eff == 0:      # пауза без «лимита после паузы» — строкой не снять
            continue
        eff, src = n, f"файл {os.path.basename(f)}, {date}: {basis}"
    return eff, src, notes, red


def _newidx_allowed(site, entries, key=None):
    """Разрешённый словом Олега предел новых страниц для сайта (макс. из подходящих строк) или None."""
    best = None
    for k, date, _lim, text, f, n in entries:
        if not k.startswith(norm_key(NEW_OK_PREFIX)):
            continue
        who = k[len(norm_key(NEW_OK_PREFIX)):].strip("/ ")
        if who != "*" and not _same_site(who, site, key if key is not None else site):
            continue
        m = re.search(r"до\s+(\d+)\s+страниц", text, re.I)
        if m and (best is None or int(m.group(1)) > best[0]):
            best = (int(m.group(1)), f"{date}: {text}")
    return best


def _repo_name(args):
    """Имя репо сайта: --site, GITHUB_REPOSITORY, иначе origin клона из --old/--new."""
    if args.site:
        return args.site
    env = os.environ.get("GITHUB_REPOSITORY", "")
    if env:
        return env.rsplit("/", 1)[-1]
    for spec in (args.old, args.new):
        base = split_spec(spec or "")[0]
        path = base.rsplit("@", 1)[0] if (not os.path.isdir(base) and "@" in base) else base
        if os.path.isdir(path):
            r = _git(path, "remote", "get-url", "origin")
            nm = r.stdout.decode().strip().rstrip("/").rsplit("/", 1)[-1].replace(".git", "") if r.returncode == 0 else ""
            if nm in REPO_SITE or nm == "sites-www":
                return nm
    return ""


def _week_base(old, new, args, seconds=WEEK_DAYS * 86400):
    """Коммит репо, состоянием на ~7 дней назад (последний не новее выкладки − 7 дней): -> (источник, подпись) или (None, причина).
    seconds — другое окно (1.22.5: сутки); --week-base действует только на 7 дней."""
    week = seconds == WEEK_DAYS * 86400
    span = f"{WEEK_DAYS} дней" if week else f"{seconds // 3600} ч"
    if args.no_week:
        return None, "отключена (--no-week)"
    og = old.inner if isinstance(old, SubSource) else old
    ng = new.inner if isinstance(new, SubSource) else new
    g = og if isinstance(og, GitSource) else (ng if isinstance(ng, GitSource) else None)
    if g is None:
        return None, "нет git-репозитория"
    if args.week_base and week:
        r = _git(g.repo, "rev-parse", "--verify", "-q", args.week_base + "^{commit}")
        sha = r.stdout.decode().strip() if r.returncode == 0 else ""
    else:
        ts = _git(g.repo, "show", "-s", "--format=%ct", ng.sha).stdout.decode().strip() if isinstance(ng, GitSource) else ""
        cut = (int(ts) if ts.isdigit() else int(time.time())) - seconds
        r = _git(g.repo, "rev-list", "-1", f"--before={cut}", g.sha)
        sha = r.stdout.decode().strip() if r.returncode == 0 else ""
    if not sha:
        return None, f"в истории нет коммита старше {span} (мелкая выборка: нужен fetch --shallow-since)"
    sub = split_spec(args.old)[1] if args.old else ""
    src = GitSource(g.repo, sha)
    lab = sha[:8]
    if not week:
        when = _git(g.repo, "show", "-s", "--format=%cd", "--date=format:%d.%m %H:%M", sha).stdout.decode().strip()
        lab += f" ({when})" if when else ""
    return (SubSource(src, sub) if sub else src), lab


def newidx_plan(res, args, entries, old, new, subdirs):
    """Лимиты и недельный счёт на каждый сайт, где в выкладке есть новые страницы. -> {key: dict}, [заметки], [красное лесенки]."""
    repo = _repo_name(args)
    files = args.limits_file or [os.path.join(r, LIMITS_FILE_REL) for r in _roots(args)]
    rows, notes_w = load_limits(files)
    plan, notes, red = {}, list(notes_w), []
    keys = set(res)
    if not keys and repo in REPO_SITE:
        keys = {"site"}      # нулевой выкладке тоже покажем лимит сайта (только для строки в отчёте)
    for key in sorted(keys):
        site = _site_name(key, repo)
        rel, week, resume, file_ok, src = builtin_limit(site, repo)
        day = SITE_DAY_LIMITS.get(norm_key(site))
        info = dict(site=site, rel=rel, week=week, src=src, week_n=None, week_note="", day=day, day_n=None, day_note="")
        if args.max_new_indexed is not None:
            info.update(rel=args.max_new_indexed, src="флаг --max-new-indexed", week=None, day=None)
        else:
            eff, src2, nts, rd = ladder_limit(site, key, rel, resume, file_ok, rows, src)
            notes += nts
            red += rd
            if eff != rel:
                week = week * eff // rel if rel else week if eff == 0 else max(week, eff * 2)
                if day:
                    day = day * eff // rel if rel else eff
            info.update(rel=eff, src=src2, week=week, day=day)
        plan[key] = info
    if res and any(i["week"] for i in plan.values() if i["week"] is not None):
        wsrc, wl = _week_base(old, new, args)
        if wsrc is None:
            for i in plan.values():
                i["week_note"] = f"недельный счёт не выполнен: {wl}"
        else:
            wres = newidx_check(wsrc, new, subdirs, args.host)
            for key, i in plan.items():
                if key in res and i["week"] is not None:
                    i["week_n"], i["week_note"] = len(wres.get(key, [])), wl
    if res and any(i["day"] for k, i in plan.items() if k in res):
        dsrc, dl = _week_base(old, new, args, DAY_HOURS * 3600)
        dres = newidx_check(dsrc, new, subdirs, args.host) if dsrc is not None else {}
        for key, i in plan.items():
            if key in res and i["day"]:
                if dsrc is None:
                    i["day_note"] = f"суточный счёт не выполнен: {dl}"
                else:
                    i["day_n"], i["day_note"] = len(dres.get(key, [])), dl
    return plan, notes, red


def _roots(args):
    out = []
    for spec in (args.new, args.old):
        base = split_spec(spec or "")[0]
        out.append(base.rsplit("@", 1)[0] if (not os.path.isdir(base) and "@" in base) else base)
    here = os.path.dirname(os.path.abspath(__file__))
    return out + [os.path.join(here, ".."), os.path.join(here, "..", "..")]


def render_newidx(res, plan, entries, notes=(), ladder_red=(), md=False):
    """-> (текст, красный?)"""
    L = [""]
    red = bool(ladder_red)
    for x in notes:
        L.append("⚠ " + x)
    for x in ladder_red:
        L.append("ЛЕСЕНКА ЛИМИТОВ ❌ — " + x)
    if not res:
        for key, i in plan.items():
            L.append(f"лимит для {i['site']}: {i['rel']} за выкладку (источник: {i['src']})")
        L.append("новых страниц в индексе: 0 ✅" if not md else "Новых страниц в индексе: 0.")
        return "\n".join(L), red
    for key in sorted(res):
        pages = res[key]
        n = len(pages)
        i = plan[key]
        site, limit = i["site"], i["rel"]
        ok = _newidx_allowed(site, entries, key)
        lab = site if site != "(корень)" else "сайт"
        L.append(f"лимит для {lab}: {limit} за выкладку" + (f", {i['week']} за 7 дней" if i["week"] is not None else "")
                 + f" (источник: {i['src']})")
        word_ok = False
        if n <= limit:
            L.append(f"новых страниц в индексе: {n} (сайт {lab}, лимит {limit} за выкладку) ✅")
        elif ok and n <= ok[0]:
            word_ok = True
            L.append(f"✔ новых страниц в индексе: {n} (сайт {lab}) — больше лимита {limit}, но разрешено словом Олега до {ok[0]}: {ok[1]}")
        else:
            red = True
            L.append(f"СЛИШКОМ МНОГО НОВЫХ СТРАНИЦ В ИНДЕКСЕ ❌ — сайт {lab}: {n}, лимит {limit} за выкладку (источник: {i['src']})"
                     + (f"; разрешено словом Олега только до {ok[0]}" if ok else "")
                     + ("; сайт на паузе (пауза с 11.12: снять записью в docs/new-pages-limits.txt)" if limit == 0 else "")
                     + ". Не публиковать (Олег 10.12: «не выпускать страницы 10.000 экземплярами, делать постепенно»; урок help 02.11: 7 700 страниц разом — Google выкинул поддомен). "
                       f"Разбейте на порции по ≤ {limit} (остальное — noindex и вне sitemap до следующей порции) или нужно «да» Олега: "
                       f"строка в {OK_FILE_REL}: «{NEW_OK_PREFIX}{lab} | дата | слово Олега: … до {n} страниц».")
            for p, hst, url, why in sorted(pages, key=lambda x: x[2])[:200]:
                L.append(("- " if md else "  ") + f"{(hst + url) if hst else url} — {why}  [{p}]")
            if n > 200:
                L.append(f"  … и ещё {n - 200}")
        # недельный счёт (1.13): предупреждение сверх нормы, красный — в 1,5 раза больше
        w, wn = i["week"], i["week_n"]
        if wn is not None and w:
            if wn > w * WEEK_RED_X and not word_ok:
                red = True
                L.append(f"НОВЫХ СТРАНИЦ ЗА 7 ДНЕЙ СЛИШКОМ МНОГО ❌ — сайт {lab}: {wn} с {i['week_note']}, норма {w} в неделю (красный с {int(w * WEEK_RED_X) + 1}). "
                         "Подождать до следующей недели или нужно «да» Олега.")
            elif wn > w and not word_ok:
                L.append(f"⚠ новых страниц за 7 дней: {wn} (сайт {lab}, с {i['week_note']}) — выше нормы {w} в неделю; при {int(w * WEEK_RED_X) + 1} станет красным")
            else:
                L.append(f"новых страниц за 7 дней: {wn} (сайт {lab}, с {i['week_note']}, норма {w} в неделю) ✅" if not word_ok
                         else f"новых страниц за 7 дней: {wn} (сайт {lab}) — выкладка разрешена словом Олега")
        elif i["week_note"] and w:
            L.append(f"⚠ {i['week_note']}")
        # суточный счёт (1.22.5, mir-auto): строго — сверх лимита красный
        d, dn = i.get("day"), i.get("day_n")
        if dn is not None and d:
            if dn > d and not word_ok:
                red = True
                L.append(f"НОВЫХ СТРАНИЦ ЗА СУТКИ СЛИШКОМ МНОГО ❌ — сайт {lab}: {dn} за {DAY_HOURS} ч (с {i['day_note']}), лимит {d} в сутки "
                         "(Олег 14.12: «будем выпускать по 10 страниц в день… чтобы их сразу индексировать»). Лишние — noindex и вне sitemap "
                         f"до следующих суток (через {DAY_HOURS} ч после прошлой порции) или нужно «да» Олега.")
            else:
                L.append(f"новых страниц за {DAY_HOURS} ч: {dn} (сайт {lab}, с {i['day_note']}, лимит {d} в сутки) ✅" if not word_ok
                         else f"новых страниц за {DAY_HOURS} ч: {dn} (сайт {lab}) — выкладка разрешена словом Олега")
        elif i.get("day_note") and d:
            L.append(f"⚠ {i['day_note']}")
    return "\n".join(L), red


# ---------------------------------------------------------------- значок во вкладке (1.7, Олег 09.12.2026)
_ICON_LINK = re.compile(rb"<link\b[^>]*\brel\s*=\s*[\"']?(?:shortcut\s+)?icon\b[^>]*>", re.I)
_SVG_IMAGE = re.compile(rb"<image\b[^>]*>", re.I)


def _svg_ext_image(svg):
    """True, если в SVG-значке есть <image> со ссылкой не на data: — браузер такую картинку в значке не грузит (пусто)."""
    for m in _SVG_IMAGE.finditer(svg or b""):
        h = re.search(rb"(?:xlink:)?href\s*=\s*[\"']\s*([^\"']*)", m.group(0), re.I)
        if not h or not h.group(1).strip().lower().startswith(b"data:"):
            return True
    return False


def icon_check(old, new, subdirs, host=""):
    """-> [(путь, сайт, адрес, что не так)]. Только сайты (корни), где в этой выкладке менялись или появились страницы;
    страницы — только изменённые и новые. Обязательный минимум, а не «было → стало»."""
    ofiles, nfiles = old.files(), new.files()
    npaths = {p: split_root(p, subdirs) for p in nfiles}
    npaths = {p: (v[0] or host, v[1]) for p, v in npaths.items() if v}

    def tok(src, files, p):
        return files[p] if files[p] is not None else src.token(p)

    touched = [p for p in npaths if p not in ofiles or tok(old, ofiles, p) != tok(new, nfiles, p)]
    new.prefetch(touched)
    probs, roots = [], {}
    for p in touched:
        hst, rest = npaths[p]
        pre = p[:len(p) - len(rest) + 1]          # «mir-auto.kz/site/» для «/news/x/index.html»; «» для всего дерева
        roots.setdefault(pre, hst)
        if not _ICON_LINK.search(new.read(p)):
            probs.append((p, hst, url_of(rest), 'у страницы нет значка <link rel="icon">'))
    for pre, hst in sorted(roots.items()):
        if pre + "index.html" not in nfiles:     # не корень сайта (подпапка без главной) — значки ищем только у сайтов
            continue
        ico = new.read_any(pre + "favicon.ico")
        if ico is None:
            probs.append((pre + "favicon.ico", hst, "/favicon.ico", "нет /favicon.ico — Яндекс, закладки и старые браузеры берут значок оттуда"))
        elif not ico.startswith(b"\x00\x00\x01\x00"):
            probs.append((pre + "favicon.ico", hst, "/favicon.ico", "favicon.ico — не значок (не формат ICO)"))
        cand = {pre + "favicon.svg", pre + "assets/favicon.svg"}
        for m in _ICON_LINK.finditer(new.read(pre + "index.html")):
            h = re.search(rb"\bhref\s*=\s*[\"']([^\"']+)[\"']", m.group(0), re.I)
            u = h.group(1).decode("utf-8", "replace").split("?")[0].split("#")[0] if h else ""
            if u.lower().endswith(".svg") and not re.match(r"(?i)^(?:https?:)?//", u):
                cand.add(pre + u.lstrip("/"))
        for c in sorted(cand):
            if _svg_ext_image(new.read_any(c)):
                probs.append((c, hst, "/" + c[len(pre):], "SVG-значок ссылается на внешнюю картинку <image href> — браузер рисует его пустым"))
    return probs


def render_icons(probs, allowed, md=False):
    L = [""]
    for p, hst, url, why, ok in allowed:
        L.append(f"✔ значок, разрешено словом Олега: {(hst + url) if hst else url} — {why} — {ok}")
    if not probs:
        L.append("ЗНАЧОК ВО ВКЛАДКЕ НА МЕСТЕ ✅" if not md else "Значок во вкладке на месте.")
        return "\n".join(L)
    L.append(f"ЗНАЧОК ВО ВКЛАДКЕ ❌ — {len(probs)}. Не публиковать: сайт без рабочего значка (правило Олега 09.12 — фавиконка "
             "обязательна). Чинить в движке (make_icons): favicon.ico в корень, SVG — вектором, ссылка в шапке каждой страницы.")
    for p, hst, url, why in probs[:200]:
        L.append(("- " if md else "  ") + f"{(hst + url) if hst else url} — {why}  [{p}]")
    if len(probs) > 200:
        L.append(f"  … и ещё {len(probs) - 200}")
    return "\n".join(L)


# ---------------------------------------------------------------- title услуги по формуле (1.8, Олег 09.12.2026)
_TITLE = re.compile(rb"<title[^>]*>(.*?)</title>", re.I | re.S)
_LD_SERVICE = re.compile(rb'"@type"\s*:\s*(?:\[[^\]]*)?"Service"', re.I)
_OG_ARTICLE = re.compile(rb'property\s*=\s*["\']og:type["\']\s+content\s*=\s*["\']article', re.I)
_PHONE = re.compile(r"(?:\+7|(?<![\d+])8)[\s\u00a0]*\(?\d{3}\)?[\s\u00a0\-]*\d[\d\s\u00a0\-]{5,}\d")
_TITLE_BAD = [(re.compile(r"24\s*/\s*7"), "«24/7»"), (re.compile(r"(?i)с\s+оператором"), "«с оператором»"),
              (re.compile(r"(?i)\bот\s+\d[\d\s\u00a0]*(?:тг|тенге|₸)"), "цена «от … тг»"),
              (re.compile("[\u2714\u2705\u2611\U0001F4A5\U0001F525\u2B50\u2757\u203C]"), "значки ✔️💥"),
              (re.compile(r"\s[|¦]\s"), "разделитель | или ¦")]


# «в Алматы», «в Астане» перед телефоном — город по формуле без «в» (маршрут «в Караганду» — не город услуги, не ловим)
_CITY_IN = re.compile(r"(?<![А-Яа-яЁё])в\s+(?:Алматы|Астане|Алма-Ате|Нур-Султане|Шымкенте|Караганде)(?![А-Яа-яЁё])")
_SERVICE_WORD = re.compile(r"(?i)(?:диагност|выезд|ремонт|цен[аы]|недорог|круглосуточ|гарант|сервис|услуг|срочн|быстр|качеств|24\s*/)")


_H1 = re.compile(rb"<h1\b[^>]*>(.*?)</h1>", re.I | re.S)
_DESC = re.compile(rb"<meta\s+name\s*=\s*[\"']description[\"']\s+content\s*=\s*[\"']([^\"']*)", re.I)
_CITY = re.compile(r"(?<![А-Яа-яЁё])(?:Алмат[ыаеу]|Алма-Ат|Астан[аеуы]|Нур-Султан)")


def _h1_desc(raw):
    h = _H1.search(raw or b"")
    d = _DESC.search(raw or b"")
    h1 = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h.group(1).decode("utf-8", "replace")))).strip() if h else ""
    return h1, (html.unescape(d.group(1).decode("utf-8", "replace")).strip() if d else "")


def _brand_form(title):
    """Title марки / производителя ЭБУ: без телефона, после « — » модели или маркировки через запятую."""
    if not title or _PHONE.search(title):
        return False
    m = re.search(r"\s[—–]\s(.+)$", title)
    return bool(m and m.group(1).count(",") >= 1)


def _title_of(raw):
    m = _TITLE.search(raw or b"")
    return html.unescape(re.sub(r"\s+", " ", m.group(1).decode("utf-8", "replace"))).strip() if m else None


def title_problem(title):
    """Что не так с title страницы услуги по формуле Олега 09.12 (None — всё по формуле)."""
    if not title:
        return "нет <title>"
    for rx, what in _TITLE_BAD:
        if rx.search(title):
            return f"в title {what} — по формуле только направление, город, телефон и имя"
    ph = list(_PHONE.finditer(title))
    if ph:
        m = _CITY_IN.search(title[:ph[0].start()])
        if m:
            return f"перед телефоном «{m.group(0)}» — по формуле город без «в» («Ремонт ЭБУ Алматы +7(701)121-11-10 Олег»)"
        tail = title[ph[-1].end():].strip()
        if not tail or not re.match(r"^[A-ZА-ЯЁІӘҒҚҢӨҰҮҺ][\w\-]*(?:\s+[A-ZА-ЯЁІӘҒҚҢӨҰҮҺ][\w\-]*)?$", tail):
            return "после телефона должно идти только имя мастера («… +7(701)121-11-10 Олег»)"
        return None
    m = re.search(r"\s[—–]\s(.+)$", title)
    if m and m.group(1).count(",") >= 1:      # марка / производитель ЭБУ: модели или маркировки, без телефона и города
        if any(_SERVICE_WORD.match(x.strip()) for x in m.group(1).split(",")):
            return "после « — » у марки должны быть модели или маркировки из текста страницы, а не слова об услуге"
        return None
    return "нет телефона и имени мастера (формула: направление + город + телефон + имя; у марок — « — модели через запятую»)"


# формула студии (1.17, Олег 12.12.2026: «для OneService формула студии хорошо»; «Ставим так: формула студии, главная без города… ставь»)
STUDIO_SITES = {"oneservice": "OneService"}      # сайт (папка sites-www / первая часть домена) → бренд в конце title
STUDIO_TITLE_MAX = 60
_STUDIO_CANON = re.compile(rb'<link\s+rel\s*=\s*["\']canonical["\']\s+href\s*=\s*["\']https?://(?:www\.)?([^/"\']+)', re.I)


def _studio_brand(hst, raw):
    """Бренд студии, если страница с сайта студии (по метке сайта или по canonical), иначе None."""
    k = (hst or "").strip("/").split("/")[0].split(".")[0].lower()
    if k in STUDIO_SITES:
        return STUDIO_SITES[k]
    m = _STUDIO_CANON.search(raw or b"")
    return STUDIO_SITES.get(m.group(1).decode("ascii", "replace").split(".")[0].lower()) if m else None


def studio_title_problem(title, brand):
    """Что не так с title услуги сайта студии (None — по формуле студии): «что ищут + город — <бренд>», ≤ 60 знаков."""
    if not title:
        return "нет <title>"
    if re.search(r"[|¦]", title):
        return f"в title разделитель | или ¦ — бренд ставят в конце через « — » («Создание сайтов в Алматы под ключ — {brand}»)"
    for rx, what in _TITLE_BAD:
        if rx.search(title):
            return f"в title {what} — по формуле студии только то, что ищут, город и бренд"
    if re.search(r"\d[\d\s\u00a0]*(?:₸|тг\b|тенге)", title):
        return "в title цена — цены в title не ставим"
    if not re.search(r"\s[—]\s" + re.escape(brand) + r"$", title):
        return f"title должен заканчиваться на « — {brand}» (формула студии: что ищут + город — {brand})"
    if len(title) > STUDIO_TITLE_MAX:
        return f"title длиннее {STUDIO_TITLE_MAX} знаков ({len(title)}) — на телефоне обрежется, Google перепишет"
    return None


def title_check(old, new, subdirs, host=""):
    """-> [(путь, сайт, адрес, что не так)]. Только страницы услуг: новые и те, где поменялся <title>."""
    ofiles, nfiles = old.files(), new.files()
    npaths = {p: split_root(p, subdirs) for p in nfiles}
    npaths = {p: (v[0] or host, v[1]) for p, v in npaths.items() if v and p.endswith(".html")}

    def tok(src, files, p):
        return files[p] if files[p] is not None else src.token(p)

    touched = [p for p in npaths if p not in ofiles or tok(old, ofiles, p) != tok(new, nfiles, p)]
    new.prefetch(touched)
    old.prefetch([p for p in touched if p in ofiles])
    probs = []
    for p in touched:
        hst, rest = npaths[p]
        url = url_of(rest)
        if url in ("/", ""):
            continue
        raw = new.read(p)
        if not _LD_SERVICE.search(raw) or _OG_ARTICLE.search(raw):
            continue
        t = _title_of(raw)
        oraw = old.read(p) if p in ofiles else None
        if oraw is None or _title_of(oraw) != t:
            sb = _studio_brand(hst, raw)                  # 1.17: сайт студии — своя формула, телефон и имя не нужны
            why = studio_title_problem(t, sb) if sb else title_problem(t)
            if why:
                probs.append((p, hst, url, f"{why}: «{t}»"))
        # марки и ЭБУ по производителям — без города в title, H1 и description (Олег 09.12: «когда идут бренды там Алматы
        # убираем а то они с основными услугами будут конфликтовать»); проверяем, если страница новая или это поменялось
        if _brand_form(t):
            h1, desc = _h1_desc(raw)
            if oraw is None or (_title_of(oraw), _h1_desc(oraw)) != (t, (h1, desc)):
                for what, s in (("title", t), ("H1", h1), ("description", desc)):
                    if _CITY.search(s or ""):
                        probs.append((p, hst, url, f"у марки / производителя ЭБУ город в {what} — город ставят только основные "
                                                   f"услуги, иначе марка перебивает их в поиске: «{s}»"))
    return probs


def render_titles(probs, allowed, md=False):
    L = [""]
    for p, hst, url, why, ok in allowed:
        L.append(f"✔ title, разрешено словом Олега: {(hst + url) if hst else url} — {why} — {ok}")
    if not probs:
        L.append("TITLE УСЛУГ ПО ФОРМУЛЕ ✅" if not md else "Title услуг по формуле.")
        return "\n".join(L)
    L.append(f"TITLE УСЛУГИ НЕ ПО ФОРМУЛЕ ❌ — {len(probs)}. Не публиковать (эталон Олега 09.12): направление + город + "
             "телефон мастера страницы + имя; марки и ЭБУ — « — модели/маркировки из текста страницы», без телефона и города; "
             "сайт студии (OneService, 1.17) — «что ищут + город — OneService», ≤ 60 знаков, без | и цен.")
    for p, hst, url, why in probs[:200]:
        L.append(("- " if md else "  ") + f"{(hst + url) if hst else url} — {why}  [{p}]")
    if len(probs) > 200:
        L.append(f"  … и ещё {len(probs) - 200}")
    return "\n".join(L)


# ---------------------------------------------------------------- сироты (1.9, Олег 09.12.2026)
_A_ANY = re.compile(rb"<a\b[^>]*?\bhref\s*=\s*[\"']([^\"']*)[\"']", re.I)
ORPHAN_FULL_MAX = 3000      # больше страниц в корне (help ~9 700) — проверяем только новые страницы услуг


def _page_url(rest):
    u = url_of(rest).strip("/")
    return "/" + u if u else "/"


def _link_targets(raw, page_url, host):
    from urllib.parse import urljoin, urlparse
    out = set()
    # 1.22.2: адрес файла (/kody/p0a80/en.html) — база сам файл, не «…/en.html/»: иначе «../p3000/en.html» уходил в /kody/p0a80/p3000/…
    # и у страниц en/kk было «0 ссылок» (help: 11 840 ссылок «в никуда» на 400 страницах en/kk; нашла сессия gibridy-research, 14.12)
    base = "https://x" + (page_url if re.search(r"(?i)\.html?$", page_url) else page_url.rstrip("/") + "/")
    for m in _A_ANY.finditer(raw or b""):
        h = html.unescape(m.group(1).decode("utf-8", "replace")).strip()
        if not h or re.match(r"(?i)^(?:#|mailto:|tel:|javascript:|data:|sms:|whatsapp:)", h):
            continue
        if re.match(r"(?i)^(?:https?:)?//", h):
            hh = re.sub(r"(?i)^(?:https?:)?//(?:www\.)?", "", h)
            if not host or not (hh.lower() == host.lower() or hh.lower().startswith(host.lower() + "/")):
                continue
            h = "/" + hh[len(host):].lstrip("/")
        path = urlparse(urljoin(base, h)).path
        path = re.sub(r"/index\.html?$", "/", path).strip("/")
        out.add("/" + path if path else "/")
    return out


def _service_page(url, raw):
    return (url != "/" and not url.startswith("/app") and _LD_SERVICE.search(raw or b"") is not None
            and not _OG_ARTICLE.search(raw or b"") and not _closed(raw or b""))


def orphan_check(old, new, subdirs, host=""):
    """-> (новые сироты [(путь, сайт, адрес, что)], давние сироты [(путь, сайт, адрес)])."""
    ofiles, nfiles = old.files(), new.files()

    def pages(files):
        out = {}
        for p in files:
            if not p.endswith((".html", ".htm")):
                continue
            v = split_root(p, subdirs)
            if not v:
                continue
            hst, rest = v[0] or host, v[1]
            pre = p[:len(p) - len(rest) + 1]
            out[p] = (pre, hst, _page_url(rest))
        return out

    npg, opg = pages(nfiles), pages(ofiles)

    def tok(src, files, p):
        return files[p] if files[p] is not None else src.token(p)

    touched = {npg[p][0] for p in npg if p not in ofiles or tok(old, ofiles, p) != tok(new, nfiles, p)}
    touched |= {opg[p][0] for p in opg if p not in nfiles}
    red, longtime = [], []
    for pre in sorted(touched):
        nroot = {p: v for p, v in npg.items() if v[0] == pre}
        if pre + "index.html" not in nroot:          # не корень сайта
            continue
        hst = nroot[pre + "index.html"][1]
        full = len(nroot) <= ORPHAN_FULL_MAX
        cand = list(nroot) if full else [p for p in nroot if p not in ofiles]
        if not cand:
            continue
        new.prefetch(cand)
        cand = [p for p in cand if _service_page(nroot[p][2], new.read(p))]
        if not cand:
            continue
        new.prefetch(list(nroot))
        inb = {}
        for p, (_, _, u) in nroot.items():
            for x in _link_targets(new.read(p), u, hst):
                if x != u:
                    inb.setdefault(x, set()).add(u)
        orph = [p for p in cand if not inb.get(nroot[p][2])]
        if not orph:
            continue
        oinb = None
        for p in orph:
            u = nroot[p][2]
            if p not in ofiles:
                red.append((p, hst, u, "новая страница услуги без единой ссылки с других страниц сайта")); continue
            if oinb is None:
                oroot = {q: v for q, v in opg.items() if v[0] == pre}
                old.prefetch(list(oroot))
                oinb = {}
                for q, (_, _, ou) in oroot.items():
                    for x in _link_targets(old.read(q), ou, hst):
                        if x != ou:
                            oinb.setdefault(x, set()).add(ou)
            if oinb.get(u):
                red.append((p, hst, u, "в этой выкладке пропали все ссылки на страницу (были с: "
                            + ", ".join(sorted(oinb[u])[:3]) + ")"))
            else:
                longtime.append((p, hst, u))
    return red, longtime


def render_orphans(probs, allowed, longtime, md=False):
    L = [""]
    for p, hst, url, why, ok in allowed:
        L.append(f"✔ сирота, разрешено словом Олега: {(hst + url) if hst else url} — {why} — {ok}")
    if longtime:
        L.append(f"⚠ давние сироты — {len(longtime)} (выкладку не держат, но Google их не находит: поставьте ссылку с /servis, "
                 "хаба или «Связанных услуг»):")
        for p, hst, url in longtime[:100]:
            L.append(("- " if md else "  ") + f"{(hst + url) if hst else url}  [{p}]")
    if not probs:
        L.append("НОВЫХ СТРАНИЦ-СИРОТ НЕТ ✅" if not md else "Новых страниц-сирот нет.")
        return "\n".join(L)
    L.append(f"СТРАНИЦА-СИРОТА ❌ — {len(probs)}. Не публиковать (Олег 09.12: «главные страницы и услуги в индексации»): "
             "на страницу услуги не ведёт ни одна ссылка — Google её не найдёт. Поставить ссылку с /servis, хаба или «Связанных услуг».")
    for p, hst, url, why in probs[:200]:
        L.append(("- " if md else "  ") + f"{(hst + url) if hst else url} — {why}  [{p}]")
    return "\n".join(L)


# ---------------------------------------------------------------- подтверждение прав в поисковиках (1.18, Олег 13.12.2026)
_VERIFY_FILE = re.compile(r"^(?:google[0-9a-f]{16}\.html|yandex_[0-9a-f]{16}\.html|BingSiteAuth\.xml)$", re.I)
_VERIFY_META = re.compile(rb"<meta\b[^>]*\bname\s*=\s*[\"'](google-site-verification|yandex-verification)[\"']", re.I)


def _site_roots(files, subdirs, host):
    """{префикс корня сайта («», «site/», «mir-auto.kz/site/»): домен} — корень там, где лежит главная index.html."""
    out = {}
    for p in files:
        if not p.endswith("index.html"):
            continue
        v = split_root(p, subdirs)
        if v and _page_url(v[1]) == "/":
            out[p[:-len("index.html")]] = v[0] or host
    return out


def _verify_ok(name, data):
    if name.lower().startswith("google"):
        return b"google-site-verification" in data
    if name.lower().startswith("yandex_"):
        return b"Verification" in data
    return b"<users>" in data or b"<user>" in data


def verify_check(old, new, subdirs, host=""):
    """-> (проблемы [(путь, сайт, адрес, что случилось)], заметки) — пропажа файлов и мета-тегов подтверждения прав
    («было → стало»)."""
    roots = _site_roots(old.files(), subdirs, host)
    if not roots:
        return [], []
    oall, nall = old.all_files(), new.all_files()
    probs, notes = [], []
    for pre, hst in sorted(roots.items()):
        for f in sorted(p for p in oall if p.startswith(pre) and _VERIFY_FILE.match(p[len(pre):])):
            name = f[len(pre):]
            who = "Google (GSC)" if name.lower().startswith("google") else ("Яндекс.Вебмастер" if name.lower().startswith("yandex") else "Bing")
            if f not in nall:
                left = sorted(p[len(pre):] for p in nall if p.startswith(pre) and _VERIFY_FILE.match(p[len(pre):])
                              and p[len(pre):][:6].lower() == name[:6].lower())
                if left:       # замена кода: файл того же поисковика есть — не пропажа, но пусть будет видно
                    notes.append(f"{hst or pre or 'сайт'}: файл подтверждения {name} убран, в сайте {', '.join(left)} — "
                                 f"проверьте, что в кабинете ({who}) подтверждён он")
                else:
                    probs.append((f, hst, "/" + name, f"пропал файл подтверждения прав — слетит доступ: {who}"))
            elif _verify_ok(name, old.read_any(f) or b"") and not _verify_ok(name, new.read_any(f) or b""):
                probs.append((f, hst, "/" + name, f"файл подтверждения прав испорчен (в нём больше нет кода): {who}"))
        o, n = old.read_any(pre + "index.html"), new.read_any(pre + "index.html")
        if o and n:
            lost = {x.decode().lower() for x in _VERIFY_META.findall(o)} - {x.decode().lower() for x in _VERIFY_META.findall(n)}
            if lost:
                probs.append((pre + "index.html", hst, "/", "с главной пропал мета-тег подтверждения: " + ", ".join(sorted(lost))))
    return probs, notes


def render_verify(probs, allowed, notes=(), md=False):
    L = [""] + ["⚠ " + n for n in notes]
    for p, hst, url, why, ok in allowed:
        L.append(f"✔ подтверждение прав, разрешено словом Олега: {(hst + url) if hst else url} — {why} — {ok}")
    if not probs:
        L.append("ПОДТВЕРЖДЕНИЕ В ПОИСКОВИКАХ НА МЕСТЕ ✅" if not md else "Файлы подтверждения Google/Яндекса на месте.")
        return "\n".join(L)
    L.append(f"СЛЕТАЕТ ПОДТВЕРЖДЕНИЕ В ПОИСКОВИКАХ ❌ — {len(probs)}. Не публиковать (Олег 13.12: «сайты всегда видны и подтверждены»): "
             "вернуть файл через источник сборки (не руками в боевом репо).")
    for p, hst, url, why in probs[:100]:
        L.append(("- " if md else "  ") + f"{(hst + url) if hst else url} — {why}  [{p}]")
    return "\n".join(L)


# ---------------------------------------------------------------- услуги из меню и хаба «Услуги» (1.18, Олег 13.12.2026)
_HUB_TEXT = re.compile(r"(?i)^\W*(?:все\s+|наши\s+)?услуги")
_HUB_PATH = re.compile(r"(?i)^(?:https?://[^/]+)?/(?:servis|uslugi|services)/?(?:#.*)?$")
_A_FULL = re.compile(rb"<a\b[^>]*?\bhref\s*=\s*[\"']([^\"']*)[\"'][^>]*>(.*?)</a>", re.I | re.S)
_HEADER = re.compile(rb"<header\b.*?</header>", re.I | re.S)
_FOOTER = re.compile(rb"<footer\b.*?</footer>", re.I | re.S)
_NAV = re.compile(rb"<nav\b.*?</nav>", re.I | re.S)


def _menu_links(home):
    """[(href, подпись)] меню главной: первая <header>; нет её — все <nav> вне подвала."""
    m = _HEADER.search(home or b"")
    blocks = [m.group(0)] if m else _NAV.findall(_FOOTER.sub(b"", home or b""))
    out = []
    for b in blocks:
        for a in _A_FULL.finditer(b):
            txt = html.unescape(re.sub(r"<[^>]+>", " ", a.group(2).decode("utf-8", "replace")))
            out.append((html.unescape(a.group(1).decode("utf-8", "replace")).strip(), " ".join(txt.split())))
    return out


def _element_by_id(raw, ident):
    """Кусок разметки элемента с этим id (со всеми вложенными) — раздел главной, на который ведёт «Услуги»."""
    m = re.search(rb"<([a-zA-Z][a-zA-Z0-9]*)\b[^>]*?\bid\s*=\s*[\"']" + re.escape(ident.encode()) + rb"[\"']", raw or b"")
    if not m:
        return b""
    tag, depth = m.group(1), 0
    for x in re.finditer(rb"<(/?)" + tag + rb"\b[^>]*?(/?)>", raw[m.start():], re.I):
        if x.group(2):
            continue
        depth += -1 if x.group(1) else 1
        if depth == 0:
            return raw[m.start():m.start() + x.end()]
    return raw[m.start():]


def _root_pages(files, pre):
    """{адрес страницы: путь файла} внутри корня pre."""
    out = {}
    for p in files:
        if p.startswith(pre) and p.endswith((".html", ".htm")):
            out.setdefault(_page_url("/" + p[len(pre):]), p)
    return out


def _reach(src, pre, hst, pages):
    """-> (адреса, открывающиеся из меню или хаба «Услуги» в один клик; как называется хаб; меню найдено)."""
    home = src.read_any(pre + "index.html") or b""
    menu = _menu_links(home)
    got, hubs = set(), []
    for href, text in menu:
        targets = _link_targets(b'<a href="%s">' % href.replace('"', "%22").encode(), "/", hst)
        got |= targets
        if not (_HUB_TEXT.match(text) or _HUB_PATH.match(href)):
            continue
        anchor = href.split("#", 1)[1] if "#" in href else ""
        url = next(iter(targets), "/" if anchor else "")
        if url == "/" and anchor:
            part = _element_by_id(home, anchor)
            if part:
                got |= _link_targets(part, "/", hst)
                hubs.append("раздел главной #" + anchor)
        elif url and url != "/" and url in pages:
            body = _FOOTER.sub(b"", _HEADER.sub(b"", src.read(pages[url])))
            got |= _link_targets(body, url, hst) | {url}
            hubs.append(url)
    return got, ", ".join(hubs), bool(menu)


def _sitemap_urls(src, pre, pages):
    """Адреса страниц корня, что есть в sitemap.xml (и во вложенных картах, если это список карт)."""
    def locs(path):
        return [html.unescape(x.decode("utf-8", "replace")) for x in re.findall(rb"<loc>\s*([^<\s]+)", src.read_any(pre + path) or b"")]

    def rel(u):
        return re.sub(r"^https?://[^/]+/?", "", u).split("?")[0].split("#")[0]

    got = locs("sitemap.xml")
    if got and all(u.endswith(".xml") for u in got[:3]):
        got = [u for child in got for u in locs(rel(child))]
    out = set()
    for u in got:
        url = _page_url("/" + (rel(u).strip("/") + "/index.html").lstrip("/"))
        if url not in pages:
            url = _page_url("/" + rel(u))
        if url in pages:
            out.add(url)
    return out


def reach_check(old, new, subdirs, host=""):
    """-> (новые недостижимые [(путь, сайт, адрес, что)], давние [(путь, сайт, адрес)], заметки)."""
    ofiles, nfiles = old.files(), new.files()

    def tok(src, files, p):
        return files[p] if files[p] is not None else src.token(p)

    changed = {p for p in nfiles if p not in ofiles or tok(old, ofiles, p) != tok(new, nfiles, p)}
    changed |= {p for p in ofiles if p not in nfiles}
    red, longtime, notes = [], [], []
    for pre, hst in sorted(_site_roots(nfiles, subdirs, host).items()):
        if not any(p.startswith(pre) for p in changed):
            continue
        npages = _root_pages(nfiles, pre)
        listed = _sitemap_urls(new, pre, npages)
        cand = [u for u in listed if u != "/"]
        if len(npages) > ORPHAN_FULL_MAX:
            cand = [u for u in cand if npages[u] not in ofiles]
        new.prefetch([npages[u] for u in cand])
        svc = [u for u in cand if _service_page(u, new.read(npages[u]))]
        if not svc:
            continue
        got, hub, has_menu = _reach(new, pre, hst, npages)
        if not has_menu:
            notes.append(f"{hst or pre or 'сайт'}: меню на главной не найдено — услуги из меню и хаба не проверены")
            continue
        miss = sorted(u for u in svc if u not in got)
        if not miss:
            continue
        opages = _root_pages(ofiles, pre)
        olisted = _sitemap_urls(old, pre, opages) if opages else set()
        ogot = _reach(old, pre, hst, opages)[0] if pre + "index.html" in ofiles else set()
        where = "хаб «Услуги»: " + hub if hub else "хаба «Услуги» в меню нет"
        for u in miss:
            p = npages[u]
            if p not in ofiles:
                red.append((p, hst, u, f"новая страница услуги — нет ни в меню, ни в хабе ({where})"))
            elif u in ogot:
                red.append((p, hst, u, f"в этой выкладке пропала из меню и хаба ({where})"))
            elif u not in olisted or _closed(old.read(p)):
                red.append((p, hst, u, f"страница открыта для поиска в этой выкладке, а в меню и хабе её нет ({where})"))
            else:
                longtime.append((p, hst, u))
    return red, longtime, notes


def render_reach(probs, allowed, longtime, notes, md=False):
    L = [""]
    for p, hst, url, why, ok in allowed:
        L.append(f"✔ услуга вне меню, разрешено словом Олега: {(hst + url) if hst else url} — {why} — {ok}")
    for n in notes:
        L.append("⚠ " + n)
    if longtime:
        L.append(f"⚠ давно не открываются из меню и хаба «Услуги» — {len(longtime)} (выкладку не держат; добавить в хаб или меню):")
        for p, hst, url in longtime[:100]:
            L.append(("- " if md else "  ") + f"{(hst + url) if hst else url}  [{p}]")
    if not probs:
        L.append("НОВЫХ УСЛУГ ВНЕ МЕНЮ И ХАБА НЕТ ✅" if not md else "Новых услуг вне меню и хаба нет.")
        return "\n".join(L)
    L.append(f"УСЛУГА НЕ ОТКРЫВАЕТСЯ ИЗ МЕНЮ И ХАБА ❌ — {len(probs)}. Не публиковать (Олег 13.12: «как на эталоне»): "
             "добавить карточку в хаб «Услуги» или пункт меню.")
    for p, hst, url, why in probs[:200]:
        L.append(("- " if md else "  ") + f"{(hst + url) if hst else url} — {why}  [{p}]")
    return "\n".join(L)


# ---------------------------------------------------------------- шаблонный текст и склейки (1.10, Олег 09.12.2026)
_TPL = re.compile(r'чтобы клиенты могли увидеть|Новости компании, связанные с|Иван Петров|Мария Смирнова|Алексей Ф[её]доров|'
                  r'Обратите внимание на новые часы работы|акции для новых клиентов|Мы стремимся оперативно реагировать|'
                  r'Мы работаем по гибкому графику|Подробнее Заказать|Lorem ipsum|Ваш текст|Название услуги|Описание услуги|'
                  r'Мы с радостью предлагаем|Примеры выполненных работ|Наша команда готова оперативно|Мы расширили спектр услуг|'
                  r'Изменения в графике работы|Your Name|Your Email|Заголовок блока|Текст блока|Сюда можно добавить', re.I)
_GLUE = re.compile(r'[.!?] ([А-ЯЁ][а-яё]+(?: [а-яёA-Za-z0-9\-]+){0,5}) ([А-ЯЁ][а-яё]{3,})')
# Известно, ждёт решения Олега: {"сайт/адрес": {фраза, …}} — показываются, выкладку не держат.
TPL_KNOWN = {}   # 09.12: FAQ грузовой mir-auto исправлен по слову Олега («второй заменить на нормальное») — ждущих решения нет
TPL_KNOWN_WHY = "в FAQ два шаблонных ответа с Тильды — ждёт решения Олега 09.12"


def _tpl_blocks(raw):
    h = (raw or b"").decode("utf-8", "replace")
    m = re.search(r'<main.*?</main>', h, re.S)
    h = m.group(0) if m else h
    h = re.sub(r'<script.*?</script>|<style.*?</style>|<noscript.*?</noscript>|<!--.*?-->|<nav.*?</nav>', ' ', h, flags=re.S)
    h = re.sub(r'<br\s*/?>|</?(p|h\d|li|ul|ol|div|tr|td|section|summary|details|figure|figcaption|blockquote|article|header|footer)\b[^>]*>',
               '\n', h)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', h))
    return [re.sub(r'\s+', ' ', b).strip() for b in t.split('\n') if b.strip()]


def _tpl_find(raw):
    bl = _tpl_blocks(raw)
    tpl = {m.group(0).lower() for b in bl for m in _TPL.finditer(b)}
    glued = [b for b in bl if len(_GLUE.findall(b)) >= 3 and len(b) > 250]
    return tpl, glued


def tpl_check(old, new, subdirs, host=""):
    """-> (новые находки [(путь, сайт, адрес, что)], давние/известные [(путь, сайт, адрес, что)])."""
    ofiles, nfiles = old.files(), new.files()
    npaths = {p: split_root(p, subdirs) for p in nfiles}
    npaths = {p: (v[0] or host, v[1]) for p, v in npaths.items() if v and p.endswith((".html", ".htm"))}

    def tok(src, files, p):
        return files[p] if files[p] is not None else src.token(p)

    touched = [p for p in npaths if p not in ofiles or tok(old, ofiles, p) != tok(new, nfiles, p)]
    new.prefetch(touched)
    old.prefetch([p for p in touched if p in ofiles])
    red, longtime = [], []
    for p in touched:
        hst, rest = npaths[p]
        url = _page_url(rest)
        raw = new.read(p)
        if _closed(raw or b""):
            continue
        tpl, glued = _tpl_find(raw)
        if not tpl and not glued:
            continue
        otpl, oglued = _tpl_find(old.read(p)) if p in ofiles else (set(), [])
        known = TPL_KNOWN.get(((hst or "") + url).strip("/"), set())
        new_tpl = sorted(x for x in tpl if x not in otpl and x not in known)
        new_glued = [g for g in glued if g not in oglued]
        if new_tpl or new_glued:
            why = []
            if new_tpl:
                why.append("заготовки конструктора: «" + "», «".join(new_tpl) + "»")
            if new_glued:
                why.append(f"склеенные карточки ({len(new_glued)}): «{new_glued[0][:120]}…»")
            red.append((p, hst, url, "; ".join(why)))
        else:
            what = sorted(tpl)
            note = TPL_KNOWN_WHY if known and set(what) <= known and not glued else "было и до выкладки"
            longtime.append((p, hst, url, (("«" + "», «".join(what) + "»") if what else f"склеек {len(glued)}") + " — " + note))
    return red, longtime


def render_tpl(probs, longtime, md=False):
    L = [""]
    if longtime:
        L.append(f"⚠ шаблонный текст, известный или давний — {len(longtime)} (выкладку не держит):")
        for p, hst, url, why in longtime[:60]:
            L.append(("- " if md else "  ") + f"{(hst + url) if hst else url} — {why}")
    if not probs:
        L.append("НОВОГО ШАБЛОННОГО ТЕКСТА И СКЛЕЕК НЕТ ✅" if not md else "Нового шаблонного текста и склеек нет.")
        return "\n".join(L)
    L.append(f"ШАБЛОННЫЙ ТЕКСТ / СКЛЕЕННЫЕ КАРТОЧКИ ❌ — {len(probs)}. Не публиковать (Олег 09.12: «подменный и шаблонный "
             "текст — ловить; замену текста — только по согласованию с Олегом»): убрать заготовку конструктора или разбить "
             "карточки «заголовок + описание» по строкам (site_shop.unglue_cards).")
    for p, hst, url, why in probs[:200]:
        L.append(("- " if md else "  ") + f"{(hst + url) if hst else url} — {why}  [{p}]")
    return "\n".join(L)


# ---------------------------------------------------------------- меню на телефоне (1.11, Олег 09.12.2026)
# «Вкладка в меню на коробке идёт очень длинная после текста ещё идёт продолжение пустое по идее Так не должно быть
# исправляй и также посмотри на остальных сайтах чтобы такого момента у нас уже не было». Открываем бургер (#nav-t) в
# headless Chrome на 390/375/360 px: под последним пунктом больше MENU_GAP_MAX px пустоты — красный. Страницы раздаются
# из самого источника «стало» (папка или git). Нет Chrome — ⚠ «не проверено» (выкладку не держит; в Action Chrome есть).
MENU_GAP_MAX = 24
MENU_WIDTHS = (390, 375, 360)
MENU_PAGES_PER_SITE = 3
MENU_JS = r"""(function(){
  var c=document.getElementById('nav-t'),m=document.querySelector('header nav.menu');
  if(!c||!m)return {none:true};
  var was=c.checked,res={none:false};c.checked=true;
  var cs=getComputedStyle(m);
  if(cs.display==='none'||cs.position!=='fixed'){res.skip=true;}
  else{var r=m.getBoundingClientRect(),last=-1,k=m.children;
    for(var i=0;i<k.length;i++){var b=k[i].getBoundingClientRect();if(b.width&&b.height&&b.bottom>last)last=b.bottom;}
    res.gap=last<0?Math.round(r.height):Math.round(r.bottom-last);res.h=Math.round(r.height);}
  c.checked=was;return res;})()"""


def _chrome_path():
    import shutil
    for c in (os.environ.get("CHROME") or "", r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"):
        if c and os.path.isfile(c):
            return c
    for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        p = shutil.which(n)
        if p:
            return p
    return ""


class _CDP:
    """Минимальный WebSocket-клиент DevTools (только stdlib)."""

    def __init__(self, url):
        import base64, socket
        hostport, path = url.split("://", 1)[1].split("/", 1)
        host, port = hostport.split(":")
        self.s = socket.create_connection((host, int(port)), timeout=60)
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall(("GET /%s HTTP/1.1\r\nHost: %s\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                        "Sec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n" % (path, hostport, key)).encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.s.recv(4096)
        self.buf, self.n = buf.split(b"\r\n\r\n", 1)[1], 0

    def _read(self, k):
        while len(self.buf) < k:
            d = self.s.recv(1 << 20)
            if not d:
                raise IOError("devtools: соединение закрыто")
            self.buf += d
        r, self.buf = self.buf[:k], self.buf[k:]
        return r

    def call(self, method, params=None):
        import json, struct
        self.n += 1
        p = json.dumps({"id": self.n, "method": method, "params": params or {}}).encode()
        m = os.urandom(4)
        h = bytes([0x81]) + (bytes([0x80 | len(p)]) if len(p) < 126 else
                             bytes([0x80 | 126]) + struct.pack(">H", len(p)) if len(p) < 65536 else
                             bytes([0x80 | 127]) + struct.pack(">Q", len(p)))
        self.s.sendall(h + m + bytes(b ^ m[i % 4] for i, b in enumerate(p)))
        while True:
            data = b""
            while True:
                b1, b2 = self._read(2)
                ln = b2 & 0x7F
                if ln == 126:
                    ln = struct.unpack(">H", self._read(2))[0]
                elif ln == 127:
                    ln = struct.unpack(">Q", self._read(8))[0]
                data += self._read(ln)
                if b1 & 0x80:
                    break
            msg = json.loads(data.decode("utf-8", "replace"))
            if msg.get("id") == self.n:
                if "error" in msg:
                    raise IOError("devtools %s: %s" % (method, msg["error"]))
                return msg.get("result", {})


def _menu_server(src, prefix):
    """Раздать файлы сайта из источника (папка/git) как боевой nginx: $uri, $uri.html, $uri/index.html."""
    import http.server, mimetypes, threading, urllib.parse

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            path = urllib.parse.unquote(self.path.split("?", 1)[0].split("#", 1)[0]).lstrip("/")
            if not path or path.endswith("/"):
                cands = [path + "index.html"]
            elif os.path.splitext(path)[1]:
                cands = [path]
            else:
                cands = [path + ".html", path + "/index.html"]
            for c in cands:
                data = src.read_any(prefix + c)
                if data is not None:
                    self.send_response(200)
                    self.send_header("Content-Type", mimetypes.guess_type(c)[0] or "application/octet-stream")
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                    return
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()

    class S(http.server.ThreadingHTTPServer):
        daemon_threads = True
        request_queue_size = 64

    srv = S(("127.0.0.1", 0), H)
    srv.handle_error = lambda *a: None
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return "http://127.0.0.1:%d/" % srv.server_address[1], srv


def menu_check(old, new, subdirs, host=""):
    """-> (проблемы [(путь, сайт, адрес, что)], заметка, сколько страниц проверено). Сайты, где в выкладке менялись страницы:
    главная + до 2 изменённых страниц с бургером."""
    import json, shutil, tempfile, time, urllib.request
    ofiles, nfiles = old.files(), new.files()
    npaths = {p: split_root(p, subdirs) for p in nfiles}
    npaths = {p: (v[0] or host, v[1]) for p, v in npaths.items() if v and p.endswith((".html", ".htm"))}

    def tok(src, files, p):
        return files[p] if files[p] is not None else src.token(p)

    touched = [p for p in npaths if p not in ofiles or tok(old, ofiles, p) != tok(new, nfiles, p)]
    sites = {}
    for p in sorted(touched):
        hst, rest = npaths[p]
        pre = p[:len(p) - len(rest.lstrip("/"))]
        sites.setdefault(pre, {"host": hst, "pages": []})["pages"].append(p)
    plan = []
    for pre, s in sites.items():
        picks = [pre + "index.html"] if (pre + "index.html") in npaths else []
        picks += [p for p in s["pages"] if p not in picks and "/app/" not in p and not p.endswith("404.html")]
        n = 0
        for p in picks:
            raw = new.read(p) or b""
            if b'id="nav-t"' not in raw:
                continue
            plan.append((pre, s["host"], p, npaths[p][1]))
            n += 1
            if n >= MENU_PAGES_PER_SITE:
                break
    if not plan:
        return [], "", 0
    chrome = _chrome_path()
    if not chrome:
        return [], "меню на телефоне НЕ проверено — нет Chrome (задайте CHROME=…); проверит Action «Потери текста»", 0
    prof = tempfile.mkdtemp(prefix="tlg-menu-")
    args = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
            "--blink-settings=imagesEnabled=false", "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
            "--remote-debugging-port=0", "--user-data-dir=" + prof, "about:blank"]
    if sys.platform.startswith("linux"):
        args.insert(1, "--no-sandbox")          # раннер Actions (Ubuntu 24.04): песочница Chrome без userns не стартует
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    servers, probs = {}, []
    try:
        port, tl = 0, None
        for _ in range(300):
            try:
                if not port:
                    port = int(open(os.path.join(prof, "DevToolsActivePort"), encoding="utf-8").read().split()[0])
                tl = json.load(urllib.request.urlopen("http://127.0.0.1:%d/json/list" % port, timeout=5))
                break
            except Exception:
                if proc.poll() is not None:
                    break
                time.sleep(0.1)
        if not tl:
            return [], "меню на телефоне НЕ проверено — Chrome не запустился (%s)" % chrome, 0
        ws = _CDP(next(t for t in tl if t.get("type") == "page")["webSocketDebuggerUrl"])
        ws.call("Page.enable")
        ws.call("Emulation.setTouchEmulationEnabled", {"enabled": True})
        for pre, hst, p, rest in plan:
            if pre not in servers:
                servers[pre] = _menu_server(new, pre)
            base = servers[pre][0]
            url = _page_url(rest)
            ws.call("Emulation.setDeviceMetricsOverride", {"width": 390, "height": 844, "deviceScaleFactor": 2, "mobile": True})
            ws.call("Runtime.evaluate", {"expression": "window.__tlg=1"})
            ws.call("Page.navigate", {"url": base + url.lstrip("/")})
            t0 = time.time()
            while time.time() - t0 < 20:
                v = ws.call("Runtime.evaluate", {"expression": "!window.__tlg&&document.readyState",
                                                 "returnByValue": True})["result"].get("value")
                if v == "complete":
                    break
                time.sleep(0.1)
            gaps = []
            for w in MENU_WIDTHS:
                ws.call("Emulation.setDeviceMetricsOverride", {"width": w, "height": 844, "deviceScaleFactor": 2, "mobile": True})
                r = ws.call("Runtime.evaluate", {"expression": MENU_JS, "returnByValue": True})["result"].get("value") or {}
                if (r.get("gap") or 0) > MENU_GAP_MAX:
                    gaps.append("%d px: пусто %d px" % (w, r["gap"]))
            if gaps:
                probs.append((p, hst, url, "под последним пунктом открытого меню пусто (" + "; ".join(gaps) + ")"))
    except Exception as e:
        return [], "меню на телефоне НЕ проверено — сбой Chrome: %s" % e, 0
    finally:
        for s in servers.values():
            s[1].shutdown()
        proc.terminate()
        try:
            proc.wait(10)
        except Exception:
            proc.kill()
        shutil.rmtree(prof, ignore_errors=True)
    return probs, "", len(plan)


def render_menu(probs, allowed, note, checked, md=False):
    L = [""]
    for p, hst, url, why, ok in allowed:
        L.append(("- " if md else "") + f"✔ меню, разрешено словом Олега: {(hst + url) if hst else url} — {ok}")
    if note:
        L.append("⚠ " + note)
    if not probs:
        if checked:
            L.append(f"МЕНЮ НА ТЕЛЕФОНЕ БЕЗ ПУСТОТЫ ✅ (страниц {checked}, 360/375/390 px)" if not md
                     else f"Меню на телефоне без пустоты (страниц {checked}).")
        return "\n".join(L)
    L.append(f"МЕНЮ НА ТЕЛЕФОНЕ ❌ — {len(probs)}. Не публиковать (Олег 09.12: «после текста ещё идёт продолжение пустое… "
             f"так не должно быть»): меню — по высоте пунктов (height:auto; max-height; overflow:auto), снизу край, ниже — "
             f"подложка (site_new.py, @media max-width:820px). Порог — {MENU_GAP_MAX} px.")
    for p, hst, url, why in probs[:100]:
        L.append(("- " if md else "  ") + f"{(hst + url) if hst else url} — {why}  [{p}]")
    return "\n".join(L)


# ---------------------------------------------------------------- кнопки поверх друг друга (1.14, Сергей 11.12.2026)
# «Наплыв кнопок»: на компьютере «наверх» (.to-top, bottom:20px) вставала под «Оставить заявку» (.pbot-fab) и торчала из-под
# неё. Проверка: видимые fixed/sticky-элементы не пересекаются больше чем на FLOAT_OVERLAP_MAX px по обеим осям.
FLOAT_OVERLAP_MAX = 2
FLOAT_VIEWS = ((1440, 900, False), (1280, 800, False), (1024, 768, False), (821, 800, False),
               (390, 844, True), (375, 812, True), (360, 740, True))
FLOAT_PAGES_PER_SITE = 3
FLOAT_JS = r"""(function(){
  window.scrollTo(0,500);
  var tt=document.querySelector('.to-top');
  if(tt){tt.style.transition='none';tt.classList.add('show');}
  var sel=[['.to-top','кнопка «наверх»'],['.pbot-fab','кнопка «Спросить мастера»'],['.mbar','нижняя панель'],
           ['.mu-mini','мини-плеер'],['header','шапка']],items=[];
  sel.forEach(function(s){
    var el=document.querySelector(s[0]);if(!el)return;
    var cs=getComputedStyle(el);
    if(cs.display==='none'||cs.visibility==='hidden'||parseFloat(cs.opacity)<0.05)return;
    if(cs.position!=='fixed'&&cs.position!=='sticky')return;
    var r=el.getBoundingClientRect();if(r.width<1||r.height<1)return;
    if(r.bottom<0||r.top>innerHeight||r.right<0||r.left>innerWidth)return;
    items.push({n:s[1],l:r.left,t:r.top,r:r.right,b:r.bottom});});
  return {items:items};})()"""


def float_overlaps(items, limit=FLOAT_OVERLAP_MAX):
    """[(имя1, имя2, ширина, высота пересечения)] для пар прямоугольников, пересекающихся больше limit px по обеим осям."""
    res = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            ow = min(a["r"], b["r"]) - max(a["l"], b["l"])
            oh = min(a["b"], b["b"]) - max(a["t"], b["t"])
            if ow > limit and oh > limit:
                res.append((a["n"], b["n"], round(ow), round(oh)))
    return res


def float_check(old, new, subdirs, host=""):
    """-> (проблемы [(путь, сайт, адрес, что)], заметка, сколько страниц проверено). Сайты, где в выкладке менялись страницы:
    главная + до 2 изменённых страниц, где есть «наверх» или «Спросить мастера» или нижняя панель."""
    import json, shutil, tempfile, time, urllib.request
    ofiles, nfiles = old.files(), new.files()
    npaths = {p: split_root(p, subdirs) for p in nfiles}
    npaths = {p: (v[0] or host, v[1]) for p, v in npaths.items() if v and p.endswith((".html", ".htm"))}

    def tok(src, files, p):
        return files[p] if files[p] is not None else src.token(p)

    touched = [p for p in npaths if p not in ofiles or tok(old, ofiles, p) != tok(new, nfiles, p)]
    sites = {}
    for p in sorted(touched):
        hst, rest = npaths[p]
        pre = p[:len(p) - len(rest.lstrip("/"))]
        sites.setdefault(pre, {"host": hst, "pages": []})["pages"].append(p)
    plan = []
    for pre, s in sites.items():
        picks = [pre + "index.html"] if (pre + "index.html") in npaths else []
        picks += [p for p in s["pages"] if p not in picks and "/app/" not in p and not p.endswith("404.html")]
        n = 0
        for p in picks:
            raw = new.read(p) or b""
            if not (b"to-top" in raw or b"pbot-fab" in raw or b'class="mbar"' in raw):
                continue
            plan.append((pre, s["host"], p, npaths[p][1]))
            n += 1
            if n >= FLOAT_PAGES_PER_SITE:
                break
    if not plan:
        return [], "", 0
    chrome = _chrome_path()
    if not chrome:
        return [], "кнопки поверх друг друга НЕ проверены — нет Chrome (задайте CHROME=…); проверит Action «Потери текста»", 0
    prof = tempfile.mkdtemp(prefix="tlg-float-")
    args = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
            "--blink-settings=imagesEnabled=false", "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
            "--remote-debugging-port=0", "--user-data-dir=" + prof, "about:blank"]
    if sys.platform.startswith("linux"):
        args.insert(1, "--no-sandbox")
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    servers, probs = {}, []
    try:
        port, tl = 0, None
        for _ in range(300):
            try:
                if not port:
                    port = int(open(os.path.join(prof, "DevToolsActivePort"), encoding="utf-8").read().split()[0])
                tl = json.load(urllib.request.urlopen("http://127.0.0.1:%d/json/list" % port, timeout=5))
                break
            except Exception:
                if proc.poll() is not None:
                    break
                time.sleep(0.1)
        if not tl:
            return [], "кнопки поверх друг друга НЕ проверены — Chrome не запустился (%s)" % chrome, 0
        ws = _CDP(next(t for t in tl if t.get("type") == "page")["webSocketDebuggerUrl"])
        ws.call("Page.enable")
        for pre, hst, p, rest in plan:
            if pre not in servers:
                servers[pre] = _menu_server(new, pre)
            base = servers[pre][0]
            url = _page_url(rest)
            ws.call("Emulation.setDeviceMetricsOverride", {"width": 1280, "height": 800, "deviceScaleFactor": 1, "mobile": False})
            ws.call("Runtime.evaluate", {"expression": "window.__tlg=1"})
            ws.call("Page.navigate", {"url": base + url.lstrip("/")})
            t0 = time.time()
            while time.time() - t0 < 20:
                v = ws.call("Runtime.evaluate", {"expression": "!window.__tlg&&document.readyState",
                                                 "returnByValue": True})["result"].get("value")
                if v == "complete":
                    break
                time.sleep(0.1)
            found = []
            for w, h, mob in FLOAT_VIEWS:
                ws.call("Emulation.setTouchEmulationEnabled", {"enabled": bool(mob)})
                ws.call("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": 2 if mob else 1, "mobile": mob})
                r = ws.call("Runtime.evaluate", {"expression": FLOAT_JS, "returnByValue": True})["result"].get("value") or {}
                for a, b, ow, oh in float_overlaps(r.get("items") or []):
                    found.append("%d px: %s и %s перекрываются на %d×%d px" % (w, a, b, ow, oh))
            if found:
                probs.append((p, hst, url, "; ".join(found)))
    except Exception as e:
        return [], "кнопки поверх друг друга НЕ проверены — сбой Chrome: %s" % e, 0
    finally:
        for s in servers.values():
            s[1].shutdown()
        proc.terminate()
        try:
            proc.wait(10)
        except Exception:
            proc.kill()
        shutil.rmtree(prof, ignore_errors=True)
    return probs, "", len(plan)


def render_float(probs, allowed, note, checked, md=False):
    L = [""]
    for p, hst, url, why, ok in allowed:
        L.append(("- " if md else "") + f"✔ кнопки, разрешено словом Олега: {(hst + url) if hst else url} — {ok}")
    if note:
        L.append("⚠ " + note)
    if not probs:
        if checked:
            L.append(f"КНОПКИ НЕ ПЕРЕКРЫВАЮТ ДРУГ ДРУГА ✅ (страниц {checked}, 821–1440 и 360–390 px)" if not md
                     else f"Кнопки не перекрывают друг друга (страниц {checked}).")
        return "\n".join(L)
    L.append(f"КНОПКИ ПОВЕРХ ДРУГ ДРУГА ❌ — {len(probs)}. Не публиковать (Сергей 11.12: «наплыв кнопок»): «наверх», «Спросить "
             f"мастера», нижняя панель, мини-плеер и шапка не должны перекрываться больше чем на {FLOAT_OVERLAP_MAX} px "
             f"(site_new.py: .to-top, .pbot-fab, .mbar, .mu-mini).")
    for p, hst, url, why in probs[:100]:
        L.append(("- " if md else "  ") + f"{(hst + url) if hst else url} — {why}  [{p}]")
    return "\n".join(L)


# ---------------------------------------------------------------- картинки, ссылки, переходы (1.5, Олег 07.12.2026)
# Олег 07.12: «нужно организовать так чтобы ничего не терялось картинки тексты количество текста переходы ссылки».
# Повод: выкладка PageSpeed 07.12 молча сняла WebP и размеры картинок с 427 страниц — текст и индексация были целы.
_IMG_TAG = re.compile(rb"<img\b[^>]*>", re.I)
_A_HREF = re.compile(rb"<a\b[^>]*?\bhref\s*=\s*[\"']([^\"']*)[\"']", re.I)
_REF = re.compile(rb"\b(?:src|href|srcset|poster|data-src)\s*=\s*[\"']([^\"']+)[\"']", re.I)
_REDIR = re.compile(r"\blocation\s*(=|~\*?|\^~)?\s*(\S+)\s*\{[^}]*\breturn\s+30[1278]\b"
                    r"|\brewrite\s+(\S+)\s+\S+\s+(?:permanent|redirect)\s*;", re.I)
_REDIR_FILE = re.compile(r"(?:^|/)redirects?[^/]*\.conf$", re.I)


def _media(raw):
    """Сколько на странице картинок, у скольких есть размеры (width+height), сколько WebP-источников."""
    imgs = _IMG_TAG.findall(raw)
    dims = sum(1 for t in imgs if re.search(rb"\swidth\s*=", t, re.I) and re.search(rb"\sheight\s*=", t, re.I))
    webp = len(re.findall(rb"<source\b[^>]*\btype\s*=\s*[\"']image/webp", raw, re.I))
    return len(imgs), dims, webp


def _norm_href(h):
    h = html.unescape(h).strip()
    if not h or h.startswith("#") or h.lower().startswith(("javascript:", "data:")):
        return ""
    h = h.split("#", 1)[0]
    h = re.sub(r"(^|/)index\.html?$", r"\1", h)
    if len(h) > 1:
        h = h.rstrip("/") or "/"
    return h


_NEWS_PATH = re.compile(r"^/(novosti-i-rekomendatsii|novosti|news|stati|statyi|blog)/[^/]+$")


def _news_rotation(lost, gained, host, nurls):
    """1.22.3: ссылки из lost, которые ушли по ротации новостей (Олег 14.12: «новая пришла — одну старую убираем»).
    Ротация = ссылка на новость/статью, сама страница осталась в новой сборке, и на странице появилась ссылка на новую новость."""
    def path(h):
        m = re.match(r"^https?://(?:www\.)?([^/]+)(/.*)?$", h, re.I)
        if m:
            if host and m.group(1).lower() != host.lower().removeprefix("www."):
                return ""
            h = m.group(2) or "/"
        return h if h.startswith("/") else ""
    if not any(_NEWS_PATH.match(path(g)) for g in gained):
        return set()
    out = set()
    for x in lost:
        p = path(x)
        if p and _NEWS_PATH.match(p) and (host, p.rstrip("/") or "/") in nurls:
            out.add(x)
    return out


def _links(raw):
    """Все адреса ссылок <a href> страницы (внутренние, внешние, tel:, WhatsApp…), без якорей."""
    out = set()
    for h in _A_HREF.findall(raw):
        h = _norm_href(h.decode("utf-8", "replace"))
        if h:
            out.add(h)
    return out


def _refs(raw):
    """Адреса от корня сайта, на которые ссылается страница: картинки, ссылки, скрипты, стили (/x/y)."""
    out = set()
    for v in _REF.findall(raw):
        v = html.unescape(v.decode("utf-8", "replace"))
        for part in v.split(","):                       # srcset: «a.webp 1x, b.webp 2x»
            u = part.strip().split(" ", 1)[0].split("#", 1)[0].split("?", 1)[0]
            if u.startswith("/") and not u.startswith("//"):
                out.add(u)
    return out


def _redirect_texts(src):
    """-> {метка_папки: [текст файла переадресаций, …]} или {} (файлов нет). Ищем redirects*.conf у репо сайта:
    в git — по всему дереву; в папке сборки — в ней (2 уровня) и уровнем выше (site/ → соседний redirects-nginx.conf)."""
    base = src.inner if isinstance(src, SubSource) else src
    out = {}
    if isinstance(base, GitSource):
        for p in base.all_files():
            if _REDIR_FILE.search(p):
                d = p.rsplit("/", 1)[0] if "/" in p else ""
                out.setdefault(d, []).append((base.read_any(p) or b"").decode("utf-8", "replace"))
    elif isinstance(base, DirSource):
        root = base.root
        for d, dirs, fs in os.walk(root):
            rel = os.path.relpath(d, root).replace(os.sep, "/")
            depth = 0 if rel == "." else rel.count("/") + 1
            dirs[:] = [x for x in dirs if x not in (".git", "node_modules")] if depth < 2 else []
            for f in fs:
                if _REDIR_FILE.search(f):
                    with open(os.path.join(d, f), "rb") as fh:
                        out.setdefault("" if rel == "." else rel, []).append(fh.read().decode("utf-8", "replace"))
        if not out:
            up = os.path.dirname(root)
            for f in sorted(os.listdir(up)) if os.path.isdir(up) else []:
                if _REDIR_FILE.search(f) and os.path.isfile(os.path.join(up, f)):
                    with open(os.path.join(up, f), "rb") as fh:
                        out.setdefault("", []).append(fh.read().decode("utf-8", "replace"))
    return out


def _redirect_rules(texts):
    """{(метка_папки, «= /старый/адрес»)} — откуда ведёт каждый переход 301/302. Цель перехода может меняться — это не потеря."""
    rules = set()
    for d, lst in texts.items():
        for t in lst:
            for line in t.splitlines():
                line = line.split("#", 1)[0]
                for m in _REDIR.finditer(line):
                    key = ((m.group(1) or "") + " " + m.group(2)).strip() if m.group(2) else "rewrite " + m.group(3)
                    rules.add((d, key))
    return rules


def _rule_parts(key):
    """«= /x» → ('=', '/x'); «~ ^/a» → ('~', '^/a'); «rewrite ^/a» → ('~', '^/a'); «/x» → ('', '/x')."""
    k, _, v = key.partition(" ")
    if k == "rewrite":
        return "~", v
    if k in ("=", "~", "~*", "^~"):
        return k, v
    return "", key


def _rule_hits(kind, pat, url):
    """Ловит ли правило nginx адрес url."""
    if kind == "=":
        return url == pat
    if kind in ("~", "~*"):
        try:
            return re.search(pat, url, re.I if kind == "~*" else 0) is not None
        except re.error:
            return False
    return url.startswith(pat)


def _redirect_covered(d, key, newr):
    """Правило «пропало», но его адрес всё ещё переводит другое правило (шаблон заменили точными строками и наоборот)."""
    kind, pat = _rule_parts(key)
    rules = [_rule_parts(k) for dd, k in newr if dd == d]
    if kind in ("=", "", "^~"):
        return any(_rule_hits(nk, np, pat) for nk, np in rules)
    try:
        rx = re.compile(pat, re.I if kind == "~*" else 0)
    except re.error:
        return False
    return any(nk in ("=", "", "^~") and rx.search(np) for nk, np in rules)


_EXACT301 = re.compile(r"\blocation\s*=\s*(\S+)\s*\{\s*return\s+30[1278]\s+([^;\s]+)\s*;", re.I)


def _site_urls(files, subdirs, d):
    """Адреса страниц и файлов сайта, к которому относится файл переадресаций из папки d («/x/index.html» → «/x»)."""
    pre = d + "/" if d else ""
    out = set()
    for p in files:
        if pre and not p.startswith(pre):
            continue
        v = split_root(p, subdirs)
        if not v:
            continue
        u = url_of(v[1])
        out.add(u.rstrip("/") or "/")
    return out


def _redirect_dead(texts, files, subdirs):
    """1.19 -> {(метка_папки, «/откуда»): «/откуда → … → /куда»} — точные 301, которые через цепочку точных правил
    (до 5 шагов) ведут на адрес, которого нет среди страниц и файлов сайта (404), или по кругу."""
    bad = {}
    for d, lst in texts.items():
        rules = {}
        for txt in lst:
            for line in txt.splitlines():
                for m in _EXACT301.finditer(line.split("#", 1)[0]):
                    rules[m.group(1)] = m.group(2)
        urls = _site_urls(files, subdirs, d) if rules else set()
        if not urls:
            continue
        for s, cur in rules.items():
            chain, ok = [s], None
            for _ in range(6):
                if "$" in cur or not cur.startswith("/") or cur.startswith("//"):
                    ok = True                      # регулярка или внешний адрес — не проверяем
                    break
                p = cur.split("?", 1)[0].split("#", 1)[0]
                if p in rules:
                    if p in chain:
                        chain.append(p + " (по кругу)")
                        ok = False
                        break
                    chain.append(p)
                    cur = rules[p]
                    continue
                ok = (p.rstrip("/") or "/") in urls
                if not ok:
                    chain.append(p)
                break
            if ok is False:
                bad[(d, s)] = " → ".join(chain)
    return bad


def assets_check(old, new, subdirs, host=""):
    """-> (проблемы [(путь, сайт, адрес, что случилось, вид)], заметки). Только ухудшения «было → стало»:
    картинок стало меньше; у картинок пропали размеры; пропали WebP; пропали ссылки; страница ссылается на удалённый
    файл (картинка/страница/скрипт); пропал переход 301 из файла переадресаций."""
    ofiles, nfiles = old.files(), new.files()
    npaths = {p: split_root(p, subdirs) for p in nfiles}
    npaths = {p: (v[0] or host, v[1]) for p, v in npaths.items() if v}

    def tok(src, files, p):
        return files[p] if files[p] is not None else src.token(p)

    changed = [p for p in npaths if p in ofiles and tok(old, ofiles, p) != tok(new, nfiles, p)]
    nurls = {(h, url_of(r).rstrip("/") or "/") for h, r in npaths.values() if re.search(r"(^|/)index\.html?$", r)}
    rotated = set()
    old.prefetch(changed)
    new.prefetch(changed)
    probs, notes = [], []
    for p in changed:
        hst, rest = npaths[p]
        url = url_of(rest)
        oraw, nraw = old.read(p), new.read(p)
        (oi, od, ow), (ni, nd, nw) = _media(oraw), _media(nraw)
        if ni < oi:
            probs.append((p, hst, url, f"картинок стало меньше: {oi} → {ni}", "img"))
        if nd < od:
            probs.append((p, hst, url, f"у картинок пропали размеры (width/height): {od} → {nd}", "dims"))
        if nw < ow:
            probs.append((p, hst, url, f"пропали лёгкие WebP-версии картинок: {ow} → {nw}", "webp"))
        olinks, nlinks = _links(oraw), _links(nraw)
        lost = sorted(olinks - nlinks)
        if lost:
            # 1.22.3 (Олег 14.12): ротация новостей — новая новость встала первой, самая старая ушла из блока «свежие».
            # Не потеря, если: ушла ссылка на новость/статью, сама она осталась в сборке, а на странице появилась новая новость.
            rot = _news_rotation(lost, nlinks - olinks, hst, nurls)
            if rot:
                rotated.update(rot)
                lost = [x for x in lost if x not in rot]
        if lost:
            show = ", ".join(lost[:5]) + (f" … и ещё {len(lost) - 5}" if len(lost) > 5 else "")
            probs.append((p, hst, url, f"пропали ссылки ({len(lost)}): {show}", "links"))

    if rotated:
        notes.append(f"ротация новостей (Олег 14.12, не потеря): из блоков «свежие новости» ушли {len(rotated)} старые новости, "
                     "сами страницы на месте — " + ", ".join(sorted(rotated)[:5]) + (f" … и ещё {len(rotated) - 5}" if len(rotated) > 5 else ""))

    # страница ссылается на файл, которого больше нет (удалили картинку/страницу/скрипт, а ссылка осталась)
    oall, nall = old.all_files(), new.all_files()
    removed = set()
    for p in oall - nall:
        v = split_root(p, subdirs)
        if not v:
            continue
        hst, rest = (v[0] or host, v[1])
        removed.add((hst, rest))
        if re.search(r"(^|/)index\.html?$", rest):
            u = url_of(rest)
            removed.add((hst, u))
            removed.add((hst, u.rstrip("/") or "/"))
    if removed:
        new.prefetch(list(npaths))
        for p, (hst, rest) in npaths.items():
            dead = sorted(u for u in _refs(new.read(p)) if (hst, u) in removed or (hst, u.rstrip("/") + "/") in removed)
            if dead:
                show = ", ".join(dead[:5]) + (f" … и ещё {len(dead) - 5}" if len(dead) > 5 else "")
                probs.append((p, hst, url_of(rest), f"ссылается на удалённый файл ({len(dead)}): {show}", "dead"))

    # переходы 301: каждый «откуда» из файла переадресаций должен остаться
    ot, nt = _redirect_texts(old), _redirect_texts(new)
    if ot:
        if not nt:
            nb = new.inner if isinstance(new, SubSource) else new
            if isinstance(nb, GitSource):
                for d in sorted(ot):
                    probs.append(((d + "/" if d else "") + "redirects*.conf", host, "/", "пропал файл переадресаций 301", "redir"))
            else:
                notes.append("переходы 301 не проверены: рядом с новой сборкой нет файла переадресаций (redirects*.conf) — "
                             "сравните с клоном сайта, где он лежит")
        else:
            newr = _redirect_rules(nt)
            lost = sorted(x for x in _redirect_rules(ot) - newr if not _redirect_covered(x[0], x[1], newr))
            for d, key in lost:
                src_url = key.split(" ", 1)[-1]
                probs.append(((d + "/" if d else "") + "redirects*.conf", host, src_url,
                              f"пропал переход 301 «{key}» — старый адрес начнёт отдавать 404", "redir"))
        # 1.19: переход 301 ведёт в 404 — красный только новое (правило появилось или его цель пропала в этой выкладке)
        nb = _redirect_dead(nt, nall, subdirs)
        ob = _redirect_dead(ot, oall, subdirs)
        old_long = []
        for (d, s), how in sorted(nb.items()):
            if (d, s) in ob:
                old_long.append(how)
            else:
                probs.append(((d + "/" if d else "") + "redirects*.conf", host, s,
                              f"переход 301 ведёт на несуществующую страницу (404): {how}", "r404"))
        if old_long:
            notes.append(f"давние переходы 301 → 404 ({len(old_long)}, выкладку не держат — починить 301 на нужную страницу): "
                         + "; ".join(old_long[:10]) + (f" … и ещё {len(old_long) - 10}" if len(old_long) > 10 else ""))
    return probs, notes


_KIND = {"img": "картинок стало меньше", "dims": "пропали размеры картинок", "webp": "пропали WebP",
         "links": "пропали ссылки", "dead": "ссылки на удалённые файлы", "redir": "пропали переходы 301",
         "r404": "переходы 301 ведут в 404"}


def render_assets(probs, allowed, notes, md=False):
    L = [""]
    for p, hst, url, why, kind, ok in allowed:
        L.append(f"✔ картинки/ссылки/переходы, разрешено словом Олега: {(hst + url) if hst else url} — {why} — {ok}")
    for n in notes:
        L.append("⚠ " + n)
    if not probs:
        L.append("КАРТИНКИ, ССЫЛКИ И ПЕРЕХОДЫ НЕ ПОТЕРЯНЫ ✅" if not md else "Картинки, ссылки и переходы не потеряны.")
        return "\n".join(L)
    count = {}
    for x in probs:
        count[x[4]] = count.get(x[4], 0) + 1
    L.append(f"ПОТЕРЯ КАРТИНОК / ССЫЛОК / ПЕРЕХОДОВ ❌ — {len(probs)}: "
             + "; ".join(f"{_KIND[k]} — {n}" for k, n in sorted(count.items(), key=lambda kv: -kv[1]))
             + ". Не публиковать: вернуть (сборка в копию боевого сайта, где лежат картинки) или показать Олегу.")
    for p, hst, url, why, kind in probs[:120]:
        L.append(("- " if md else "  ") + f"{(hst + url) if hst else url} — {why}  [{p}]")
    if len(probs) > 120:
        L.append(f"  … и ещё {len(probs) - 120}")
    return "\n".join(L)


# ---------------------------------------------------------------- дубли title/description (1.16, Олег 12.12.2026)
DUP_FULL_MAX = 3000          # больше страниц в корне (help ~9 700): дубли — только среди изменённых/новых страниц (полная сверка — по запросу)
_CANON = re.compile(rb"<link\b[^>]*\brel\s*=\s*[\"']canonical[\"'][^>]*>", re.I)
_CANON_HREF = re.compile(rb"\bhref\s*=\s*[\"']([^\"']*)", re.I)
_DESC2 = re.compile(rb"<meta\b[^>]*\bname\s*=\s*[\"']description[\"'][^>]*>", re.I)
_CONTENT = re.compile(rb"\bcontent\s*=\s*(?:\"([^\"]*)\"|'([^']*)')", re.I)


def _norm_ws(s):
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def _meta_info(raw, url=""):
    """-> None (страница не в индексе: noindex / заглушка / canonical на другую) или (title, description)."""
    if not _newidx_page(raw):
        return None
    head = raw[:120000]
    cm = _CANON.search(head)
    if cm:
        hm = _CANON_HREF.search(cm.group(0))
        if hm:
            norm = lambda x: "/" + re.sub(r"(?:^|/)index\.html?$", "", re.sub(r"(?i)^(?:https?:)?//[^/]+", "", x.strip())).strip("/")
            if norm(html.unescape(hm.group(1).decode("utf-8", "replace"))) != norm(url or "/"):
                return None        # canonical на другую страницу: в индекс эта не пойдёт, дублем не считается
    t = _TITLE.search(head)
    title = _norm_ws(t.group(1).decode("utf-8", "replace")) if t else ""
    dm = _DESC2.search(head)
    desc = ""
    if dm:
        cc = _CONTENT.search(dm.group(0))
        if cc:
            desc = _norm_ws((cc.group(1) if cc.group(1) is not None else cc.group(2)).decode("utf-8", "replace"))
    return title, desc


def _site_pages(files, subdirs, host):
    """{путь: (корень_сайта, хост, адрес)} для HTML-страниц (без 404.html и файлов подтверждения прав)."""
    out = {}
    for p in files:
        if not p.endswith((".html", ".htm")) or p.rsplit("/", 1)[-1].lower() == "404.html":
            continue
        v = split_root(p, subdirs)
        if not v:
            continue
        hst, rest = v[0] or host, v[1]
        out[p] = (p[:len(p) - len(rest) + 1], hst, _page_url(rest))
    return out


def collect_dups(src, files, pages, pre, only=None):
    """Группы дублей среди страниц корня pre, открытых для поиска. -> {'title': {значение: [путь…]}, 'description': {…}} (группы ≥ 2).
    only — читать только эти пути (большие сайты)."""
    paths = [p for p, v in pages.items() if v[0] == pre and (only is None or p in only)]
    src.prefetch(paths)
    tt, dd = {}, {}
    for p in paths:
        info = _meta_info(src.read(p), pages[p][2])
        if info is None:
            continue
        if info[0]:
            tt.setdefault(info[0], []).append(p)
        if info[1]:
            dd.setdefault(info[1], []).append(p)
    return {"title": {k: v for k, v in tt.items() if len(v) > 1}, "description": {k: v for k, v in dd.items() if len(v) > 1}}


def dup_check(old, new, subdirs, host=""):
    """-> (красные [(путь, сайт, адрес, что)], жёлтые {корень: {'title': [(значение, [адреса])], 'description': […]}}, заметки, число прочитанных корней).
    Красный — НОВАЯ группа дублей или страница, добавленная в уже существующую группу (в этой выкладке). Давние дубли — жёлтые."""
    ofiles, nfiles = old.files(), new.files()
    npg, opg = _site_pages(nfiles, subdirs, host), _site_pages(ofiles, subdirs, host)

    def tok(src, files, p):
        return files[p] if files[p] is not None else src.token(p)

    changed = {p for p in npg if p not in ofiles or tok(old, ofiles, p) != tok(new, nfiles, p)}
    touched = {npg[p][0] for p in changed} | {opg[p][0] for p in opg if p not in nfiles}
    red, yellow, notes = [], {}, []
    for pre in sorted(touched):
        nroot = [p for p, v in npg.items() if v[0] == pre]
        if not any(p == pre + "index.html" for p in nroot):
            continue
        big = len(nroot) > DUP_FULL_MAX
        hst = npg[pre + "index.html"][1]
        only = {p for p in nroot if p in changed} if big else None
        if big:
            notes.append(f"{hst or pre.strip('/') or 'сайт'}: {len(nroot)} страниц (> {DUP_FULL_MAX}) — дубли title/description ищутся только среди "
                         f"изменённых и новых страниц ({len(only)}); полная сверка — python tools/text_loss_gate.py --dups-report <файл> --new <папка>")
        old.prefetch([p for p in changed if p in ofiles and npg[p][0] == pre])
        g = collect_dups(new, nfiles, npg, pre, only)
        label = hst or pre.strip("/") or "(корень)"
        for kind in ("title", "description"):
            for val, members in sorted(g[kind].items(), key=lambda kv: kv[0]):
                added, still = [], []
                for p in members:
                    if p in ofiles and tok(old, ofiles, p) == tok(new, nfiles, p) and p in opg:
                        # не менялась: была в этой группе, если была открыта (иначе — открыта в этой выкладке, но это тоже изменение токена не даёт)
                        still.append(p)
                    elif p in ofiles:
                        info = _meta_info(old.read(p), opg[p][2]) if p in opg else None
                        (still if info and (info[0] if kind == "title" else info[1]) == val else added).append(p)
                    else:
                        added.append(p)
                urls = [(npg[p][1] + npg[p][2]) if npg[p][1] else npg[p][2] for p in members]
                if added:
                    for p in added:
                        _, h2, u2 = npg[p]
                        others = [x for x in urls if x != ((h2 + u2) if h2 else u2)]
                        red.append((p, h2, u2, f"{kind} совпадает ещё с {len(others)} стр.: " + ", ".join(others[:4])
                                    + (" …" if len(others) > 4 else "") + f" — «{val[:90]}»"))
                else:
                    yellow.setdefault(label, {"title": [], "description": []})[kind].append((val, urls))
    return red, yellow, notes


def render_dups(probs, allowed, yellow, notes, md=False):
    L = [""]
    for x in notes:
        L.append("⚠ " + x)
    for p, hst, url, why, ok in allowed:
        L.append(f"✔ дубль, разрешено словом Олега: {(hst + url) if hst else url} — {why} — {ok}")
    ng = sum(len(v["title"]) + len(v["description"]) for v in yellow.values())
    if ng:
        pg = {}
        for lab, v in yellow.items():
            for kind in ("title", "description"):
                for _, urls in v[kind]:
                    pg.setdefault(lab + ":" + kind, set()).update(urls)
        L.append(f"⚠ давние дубли title/description — групп {ng} (выкладку не держат, чинить отдельно): "
                 + "; ".join(f"{k} — {len(s)} стр." for k, s in sorted(pg.items())))
        shown = 0
        for lab, v in sorted(yellow.items()):
            for kind in ("title", "description"):
                for val, urls in v[kind]:
                    if shown >= 12:
                        break
                    L.append(("- " if md else "  ") + f"[{lab} {kind}] «{val[:80]}» — {len(urls)} стр.: " + ", ".join(urls[:3]) + (" …" if len(urls) > 3 else ""))
                    shown += 1
        if ng > shown:
            L.append(f"  … и ещё {ng - shown} групп (полный список: --dups-report)")
    if not probs:
        L.append("НОВЫХ ДУБЛЕЙ TITLE/DESCRIPTION НЕТ ✅" if not md else "Новых дублей title/description нет.")
        return "\n".join(L)
    L.append(f"НОВЫЕ ДУБЛИ TITLE/DESCRIPTION ❌ — {len(probs)}. Не публиковать (Олег 12.12, регламент SEO: у каждой страницы свой title и description; "
             "Яндекс.Вебмастер считает дубли ошибкой). Поправить title/description новой страницы или показать Олегу.")
    for p, hst, url, why in probs[:200]:
        L.append(("- " if md else "  ") + f"{(hst + url) if hst else url} — {why}  [{p}]")
    return "\n".join(L)


# ---------------------------------------------------------------- порог готовности открываемых страниц (1.16, Олег 12.12.2026)
READY_PREFIX = "готовность:"
READY_SIM_MAX = 60.0         # % шинглов страницы, общих с самым похожим соседом по разделу, — больше → «похожа на шаблон»
READY_LINKS_MIN = 3          # входящих ссылок из текста других открытых страниц сайта (меню и подвал не считаем)
READY_SAMPLE = 300           # в разделе больше страниц — сравнивать с выборкой (+ все открываемые)
READY_SHINGLE = 5
_STRIP_NAV = re.compile(rb"<(nav|header|footer|template|script|style|noscript)\b.*?</\1\s*>", re.I | re.S)
_HAS_NAV = re.compile(rb"<(?:nav|header|footer)\b", re.I)
_MAIN = re.compile(r"<main\b.*?</main\s*>", re.I | re.S)


def _lang_section(url):
    segs = [s for s in url.strip("/").split("/") if s]
    lang = "ru"
    if segs and segs[0].lower() in ("kk", "kz", "en", "ru"):
        lang = segs[0].lower()
        segs = segs[1:]
    return lang, (segs[0] if len(segs) >= 2 else "(корень)")


def _main_tokens(raw):
    s = raw.decode("utf-8", "replace")
    m = _MAIN.search(s)
    lines = visible_lines(m.group(0) if m else s)
    return [w.lower() for w in _WORD.findall(" ".join(lines))]


def _shingles(toks, n=READY_SHINGLE):
    return {" ".join(toks[i:i + n]) for i in range(len(toks) - n + 1)} if len(toks) >= n else set()


def ready_check(old, new, subdirs, host, nwi_res):
    """Для страниц, открытых для поиска в этой выкладке (были noindex или отсутствовали): слов, шаблонность, входящие ссылки.
    -> [{p, host, url, words, sim, nb, inb, inb_all, red: [причины]}]"""
    opened = [(p, h, u, why) for pages in nwi_res.values() for p, h, u, why in pages]
    if not opened:
        return []
    nfiles = new.files()
    npg = _site_pages(nfiles, subdirs, host)
    by_pre = {}
    for p, h, u, why in opened:
        if p in npg:
            by_pre.setdefault(npg[p][0], []).append(p)
    out = []
    for pre, targets in sorted(by_pre.items()):
        nroot = {p: v for p, v in npg.items() if v[0] == pre}
        hst = nroot[targets[0]][1]
        new.prefetch(list(nroot))
        raws_open, urlmap = {}, {}
        inb, inb_all = {}, {}
        can_split = False
        for p, (_, _, u) in nroot.items():
            raw = new.read(p)
            is_open = _newidx_page(raw)
            if not is_open:
                continue
            urlmap[p] = u
            if _HAS_NAV.search(raw):
                can_split = True
            for x in _link_targets(raw, u, hst):
                if x != u:
                    inb_all.setdefault(x, set()).add(u)
            for x in _link_targets(_STRIP_NAV.sub(b" ", raw), u, hst):
                if x != u:
                    inb.setdefault(x, set()).add(u)
        sh_cache = {}

        def sh(p):
            if p not in sh_cache:
                sh_cache[p] = _shingles(_main_tokens(new.read(p)))
            return sh_cache[p]

        sect = {}
        for p, (_, _, u) in nroot.items():
            sect.setdefault(_lang_section(u), []).append(p)
        for p in sorted(targets):
            u = nroot[p][2]
            toks = _main_tokens(new.read(p))
            mine = _shingles(toks)
            key = _lang_section(u)
            neigh = [q for q in sect.get(key, []) if q != p]
            if len(neigh) > READY_SAMPLE:
                keep = set(targets)
                neigh = [q for q in sorted(neigh, key=lambda q: hashlib.md5(q.encode()).hexdigest())[:READY_SAMPLE]] \
                    + [q for q in neigh if q in keep and q not in neigh[:READY_SAMPLE]]
            new.prefetch(neigh)
            best, bq = 0.0, ""
            if mine:
                for q in neigh:
                    c = len(mine & sh(q)) * 100.0 / len(mine)
                    if c > best:
                        best, bq = c, q
            ct = len(inb.get(u, ())) if can_split else len(inb_all.get(u, ()))
            ca = len(inb_all.get(u, ()))
            why = []
            if best > READY_SIM_MAX:
                why.append(f"похожа на шаблон: {nroot[bq][1] + nroot[bq][2] if nroot[bq][1] else nroot[bq][2]}, {best:.0f} %")
            if ct < READY_LINKS_MIN:
                why.append(f"ссылок на неё {ct} < {READY_LINKS_MIN}" + ("" if can_split else " (меню отделить нельзя — считаны все)"))
            out.append(dict(p=p, host=nroot[p][1], url=u, words=len(toks), sim=best, nb=(nroot[bq][2] if bq else ""),
                            inb=ct, inb_all=ca, split=can_split, why=why, section=key[1], lang=key[0], n_neigh=len(neigh)))
    return out


def render_ready(rows, allowed, md=False):
    L = [""]
    if not rows:
        L.append("порог готовности: открываемых страниц нет" if not md else "Порог готовности: открываемых страниц нет.")
        return "\n".join(L)
    bad = [r for r in rows if r["why"]]
    L.append(f"Порог готовности открываемых страниц (шаблонность ≤ {READY_SIM_MAX:g} % общих 5-словных шинглов с соседом по разделу; "
             f"≥ {READY_LINKS_MIN} ссылок из текста других открытых страниц) — страниц: {len(rows)}")
    for r in rows:
        a = (r["host"] + r["url"]) if r["host"] else r["url"]
        mark = "❌" if r["why"] else "✅"
        L.append(("- " if md else "  ") + f"{a} — слов {r['words']}, сходство {r['sim']:.0f} % (сосед {r['nb'] or '—'}, раздел {r['lang']}/{r['section']}, сравнено {r['n_neigh']}), "
                 f"входящих ссылок {r['inb']}" + (f" (с меню/подвалом {r['inb_all']})" if r["split"] else " (меню не отделить)") + f" {mark}")
    for r in allowed:
        a = (r["host"] + r["url"]) if r["host"] else r["url"]
        L.append(f"✔ готовность, разрешено словом Олега: {a} — {'; '.join(r['why'])} — {r['ok']}")
    if bad:
        L.append(f"СТРАНИЦА НЕ ГОТОВА К ОТКРЫТИЮ ❌ — {len(bad)}. Не публиковать (Олег: «страницу открываем только доведённой, не шаблон»): "
                 "доработать текст/добавить ссылки с других страниц или показать Олегу.")
        for r in bad:
            a = (r["host"] + r["url"]) if r["host"] else r["url"]
            L.append(("- " if md else "  ") + f"{a} — " + "; ".join(r["why"]))
    else:
        L.append("ВСЕ ОТКРЫВАЕМЫЕ СТРАНИЦЫ ГОТОВЫ ✅" if not md else "Все открываемые страницы готовы.")
    return "\n".join(L)


def ready_apply_ok(rows, entries):
    """Исключение: «готовность: <адрес> | дата | слово Олега: …». -> (ещё красные, разрешённые)."""
    pref = norm_key(READY_PREFIX)
    allowed = []
    for r in rows:
        if not r["why"]:
            continue
        keys = page_keys(r["p"], r["host"], r["url"])
        for k, date, _lim, text, f, n in entries:
            if k.startswith(pref) and k[len(pref):].strip("/ ") in keys:
                r["ok"] = f"{date}: {text}"
                allowed.append(dict(r))
                r["why"] = []
                break
    return allowed


# ---------------------------------------------------------------- стандарт текста страниц (1.21, Олег 14.12.2026)
STD_PREFIX = "стандарт:"
STD_MIN_WORDS = 1500         # услуга: минимум слов (Олег 14.12: «Да так»)
STD_NORM = (1800, 3000)      # норма — ориентир для отчёта; потолка нет (Олег 14.12: «если где-то больше текста… не обязательно уменьшать»)
STD_TOP_WORDS = 2500         # услуги с самым большим спросом (ЭБУ, диагностика, автоэлектрик) — ниже только ⚠
STD_FAQ_MIN = 10
STD_BRAND_DRAFT = (800, 6)   # марка: черновик стандарта (reports/Стандарт текста страниц.md) — только ⚠
STD_FULL_MAX = 3000          # больше страниц в корне (help) — только новые и изменённые
STD_HIDDEN_MIN = 30          # слов в скрытом блоке (display:none / font-size:0 / вынос за экран) — признак скрытого текста
STD_CROSS_MAX = 50.0         # % 5-словных шинглов страницы, общих со страницей нашего ДРУГОГО сайта — ⚠
STD_CROSS_MIN_WORDS = 150    # короче — не сравниваем (заглушки, контакты)
STD_CROSS_MOD = 16           # выборка шинглов в слепке чужих сайтов: хеш % 16 == 0
STD_CROSS_FILE = "cross_sites.sig"     # слепок наших сайтов: рядом с инструментом (src/tools, <репо>/.github)
STD_SHOW = 15                # сколько давних страниц ниже стандарта печатать
_STD_FAQ = re.compile(rb'<details\b[^>]*\bclass\s*=\s*["\'](?:[^"\']*\s)?q(?:[\s"\'])', re.I)
# страницы с разметкой Service, которые не страницы услуг: контакты, хабы «Услуги», «об Олеге», работы, районы, цены, отзывы
_STD_NOT_SERVICE = re.compile(r"^(?:kontakty|contacts?|o-nas|ob-[\w-]+|about[\w-]*|nashi-raboty|raboty|portfolio|rayony|rajony|"
                              r"servis|uslugi(?:-[\w-]+)?|ceny|prices?|otzyvy|reviews)$")
# главные услуги с самым большим спросом (Олег 14.12: «ЭБУ, диагностика, автоэлектрик») — по адресу на любом нашем сайте
_STD_TOP = re.compile(r"^(?:remont-avtokompyutera|remont-ebu(?:-almaty|-astana)?|kompyuternaya-diagnostika-(?:avto-v-almaty|astana)|"
                      r"avtoelektrik-(?:almaty|astana))$")
# услуги, которые Олег не развивает (CLAUDE.md проекта: вскрытие — «не продвигать»; AdBlue и снятие ограничения — «не рекламировать,
# не развиваем спецом, но не прятать») — ниже стандарта не в очередь доводки, только пометка
# страница марки с title по формуле услуги (mir-auto: «Автоэлектрик BMW Астана +7… Макс») — по адресу /avtoelektrik-<марка>[-город]
_STD_BRAND_SLUG = re.compile(r"^avtoelektrik-(?!(?:astana|almaty|po-|gruzov|na-|vyezd|24|kruglosut|legkov))[a-z0-9]+(?:-(?:astana|almaty))?$")
_STD_NO_GROW = re.compile(r"(?:^|[/-])(?:adblue|ogranicheniya-skorosti)(?:[/-]|$)")
_STD_NO_GROW_ETALON = re.compile(r"(?:^|[/-])vskrytie(?:[/-]|$)")     # вскрытие не развиваем только у Олега (на mir-auto — свой мастер)


def _std_no_grow(hst, url, repo=""):
    if _STD_NO_GROW.search(url):
        return True
    return bool(_STD_NO_GROW_ETALON.search(url)) and (hst or REPO_SITE.get(repo, "")) in ("", "avtoelektrik-pro.kz")
_STD_HID_STYLE = re.compile(r"display\s*:\s*none|visibility\s*:\s*hidden|font-size\s*:\s*0+(?:\.0+)?(?:px|pt|em|rem|%)?\s*(?:;|!|$)|"
                            r"font-size\s*:\s*1px|text-indent\s*:\s*-\d{3,}|(?:left|top)\s*:\s*-\d{4,}px", re.I)
# классы интерактивных блоков (меню, вкладки, ответы FAQ, окна, помощник, «ещё»), которые прячут и показывают скриптом, — не скрытый текст
_STD_HID_OK = re.compile(r"(?i)menu|modal|pop|dialog|tab|acc|faq|toggle|drop|burger|nav|sheet|overlay|toast|cookie|chat|bot|widget|"
                         r"panel|slide|hint|tip|more|answer|collapse|spoiler|lightbox|gallery|form|mob|desk|js-|step|quiz|result|calc|"
                         r"player|sr-only|visually-hidden|screen-reader|hide|show|open|expand|lang|search|cart|notice|alert|banner")
_STD_HID_TAGS = {"details", "dialog", "form", "button", "select", "option", "template", "label", "input", "textarea"}
_STD_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
_STD_GENERIC_A = re.compile(r"(?i)^(?:подробнее|читать\s+далее|читать\s+полностью|далее|здесь|тут|по\s+ссылке|узнать\s+больше|"
                            r"click\s+here|read\s+more|here|more)\W*$")
_STD_PREP = {"в", "во", "на", "по", "для", "с", "со", "и"}
# города и районы (Google: «блоки текста с городами и регионами» — переспам): 8+ подряд в одном блоке без предложения — ⚠
_STD_PLACES = re.compile(r"(?i)^(?:алмат\w*|астан\w*|шымкент\w*|караганд\w*|актобе|актау|атырау|павлодар\w*|семе[йя]\w*|костанай\w*|"
                         r"кокшетау|петропавловск\w*|талдыкорган\w*|тараз\w*|туркестан\w*|кызылорд\w*|уральск\w*|усть-каменогорск\w*|"
                         r"жезказган\w*|экибастуз\w*|темиртау|конаев\w*|капшагай\w*|каскелен\w*|талгар\w*|есик\w*|жаркент\w*|"
                         r"алатауск\w*|ауэзовск\w*|бостандыкск\w*|жетысуск\w*|медеуск\w*|наурызбайск\w*|турксибск\w*|алмалинск\w*|"
                         r"есильск\w*|сарыаркинск\w*|байконурск\w*|нура\w*|мкр\.?|микрорайон\w*|район\w*)$")


def _std_tok(s):
    return [t.replace("ё", "е") for t in _WORD.findall((s or "").casefold())]


def _std_tm(a, b):
    """Слово запроса и слово текста — одно и то же с точностью до окончания («ремонт» — «ремонта», «Астана» — «Астане»)."""
    if a == b:
        return True
    if len(a) < 4 or len(b) < 4:
        return False
    n = len(os.path.commonprefix([a, b]))
    return n >= 4 and n >= min(len(a), len(b)) - 2


def _std_hits(toks, q):
    """Сколько раз запрос q (список слов) стоит в toks целиком: слова подряд, допустим один предлог/союз между ними."""
    if not q:
        return 0
    n, i, hits = len(toks), 0, 0
    while i < n:
        if _std_tm(q[0], toks[i]):
            j, k, skip = i + 1, 1, 0
            while k < len(q) and j < n:
                if _std_tm(q[k], toks[j]):
                    k += 1; j += 1
                elif skip == 0 and toks[j] in _STD_PREP:
                    skip = 1; j += 1
                else:
                    break
            if k == len(q):
                hits += 1
                i = j
                continue
        i += 1
    return hits


def _std_query(title, h1=""):
    """Главный запрос страницы — из title: до телефона (формула Олега), иначе до « — » / « | »; нет title — из H1."""
    t = (title or h1 or "").strip()
    if not t:
        return []
    ph = _PHONE.search(t)
    if ph:
        t = t[:ph.start()]
    else:
        t = re.split(r"\s[—–|¦:]\s|:\s", t)[0]
    q = _std_tok(t)
    return q[:6]


class _StdParser(HTMLParser):
    """Основной блок страницы (<main>): строки текста, H2, alt картинок, ссылки с анкорами, скрытые блоки."""

    def __init__(self, skip_tags):
        super().__init__(convert_charrefs=True)
        self.skip_tags = skip_tags
        self.skip = 0
        self.blocks, self._cur = [], []
        self.h2, self._h2 = [], None
        self.alts = []
        self.links, self._a = [], None
        self.hidden, self._hid = [], []
        self._lvl = {}
        self.kinds = []          # вид каждой строки: «nav» (крошки внутри <main>), «h» (заголовок), «p» (текст)
        self.nav = self.head = 0

    def _flush(self):
        if self._cur:
            s = " ".join("".join(self._cur).split())
            if s:
                self.blocks.append(s)
                self.kinds.append("nav" if self.nav else ("h" if self.head else "p"))
            self._cur = []

    def _hidden_el(self, tag, a):
        st = a.get("style") or ""
        if tag in _STD_HID_TAGS or not st or not _STD_HID_STYLE.search(st):
            return False
        ident = (a.get("class") or "") + " " + (a.get("id") or "")
        return not _STD_HID_OK.search(ident)

    def handle_starttag(self, tag, attrs):
        if tag == "body":
            self.skip = 0
        if tag in self.skip_tags:
            self._flush()
            self.skip += 1
            return
        if self.skip:
            return
        a = {k: (v or "") for k, v in attrs}
        if tag == "img":
            self.alts.append(a.get("alt", "").strip())
            return
        if tag in _STD_VOID:
            if tag in BLOCK_TAGS:
                self._flush()
            return
        self._lvl[tag] = self._lvl.get(tag, 0) + 1
        if tag in BLOCK_TAGS or tag == "nav":
            self._flush()
        if tag == "nav":
            self.nav += 1
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.head += 1
        if tag == "h2":
            self._h2 = []
        elif tag == "a":
            self._a = [a.get("href", ""), [], len(self.blocks), bool(self.nav)]
        if self._hidden_el(tag, a):
            self._hid.append([tag, self._lvl[tag], []])

    def handle_startendtag(self, tag, attrs):
        if self.skip or tag in self.skip_tags:
            return
        if tag == "img":
            self.alts.append((dict(attrs).get("alt") or "").strip())
        elif tag in BLOCK_TAGS:
            self._flush()

    def handle_endtag(self, tag):
        if tag in self.skip_tags:
            self._flush()
            if self.skip:
                self.skip -= 1
            return
        if self.skip or tag in _STD_VOID:
            return
        if tag == "h2" and self._h2 is not None:
            self.h2.append(" ".join("".join(self._h2).split()))
            self._h2 = None
        elif tag == "a" and self._a is not None:
            if not self._a[3]:      # ссылки крошек (nav) в анкорах не считаем
                self.links.append((self._a[0], " ".join("".join(self._a[1]).split()), self._a[2]))
            self._a = None
        if tag in BLOCK_TAGS or tag == "nav":
            self._flush()
        if tag == "nav" and self.nav:
            self.nav -= 1
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6") and self.head:
            self.head -= 1
        lv = self._lvl.get(tag, 0)
        for i in range(len(self._hid) - 1, -1, -1):
            if self._hid[i][0] == tag and self._hid[i][1] == lv:
                txt = " ".join("".join(self._hid[i][2]).split())
                if txt:
                    self.hidden.append(txt)
                del self._hid[i:]
                break
        if lv:
            self._lvl[tag] = lv - 1

    def handle_data(self, data):
        if self.skip:
            return
        self._cur.append(data)
        if self._h2 is not None:
            self._h2.append(data)
        if self._a is not None:
            self._a[1].append(data)
        if self._hid:
            self._hid[0][2].append(data)

    def close(self):
        super().close()
        self._flush()


def std_metrics(raw):
    """Метрики стандарта по основному блоку страницы. Слова — как в отчёте потерь (через пробел), видимый текст <main>
    без script/style/svg/noscript/template (нет <main> — вся страница без шапки, меню и подвала). FAQ — блоки <details class="q">."""
    s = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else raw
    m = _MAIN.search(s)
    p = _StdParser({"script", "style", "svg", "noscript", "template"} if m else SKIP_TAGS)
    try:
        p.feed(m.group(0) if m else s)
        p.close()
    except Exception:
        p._flush()
    b = raw if isinstance(raw, bytes) else raw.encode("utf-8")
    title = _title_of(b) or ""
    h1, _d = _h1_desc(b)
    return dict(words=sum(len(x.split()) for x in p.blocks), faq=len(_STD_FAQ.findall(b)), h2=p.h2,
                blocks=[x for x, k in zip(p.blocks, p.kinds) if k != "nav"],          # без крошек: для признаков переспама
                pblocks=[x for x, k in zip(p.blocks, p.kinds) if k == "p"],           # только текст (не заголовки): «рядом», списки
                alts=p.alts, links=p.links, hidden=p.hidden, title=title, h1=h1, q=_std_query(title, h1))


def _std_kind(url, raw, hst=""):
    """Тип страницы для стандарта: «услуга» (Service, не статья, не главная, не /app, не хаб/контакты; ru), «марка» (title « — модели»),
    «студия» (OneService), «язык» (kk/en версии услуги), «статья», «код» (разбор кода), иначе None. Закрытые (noindex) — None."""
    if not raw or not _newidx_page(raw) or url in ("/", "") or url.startswith("/app"):
        return None
    slug = url.strip("/").rsplit("/", 1)[-1].lower()
    if _OG_ARTICLE.search(raw):
        return "статья"
    if re.search(r"(?:^|/)kody/", url.lower()):
        return "код"
    if not _LD_SERVICE.search(raw) or _STD_NOT_SERVICE.match(slug):
        return None
    if _brand_form(_title_of(raw) or "") or _STD_BRAND_SLUG.match(slug):
        return "марка"
    if _studio_brand(hst, raw):
        return "студия"
    if _lang_section(url)[0] in ("kk", "kz", "en"):
        return "язык"
    return "услуга"


def std_spam(m):
    """Признаки переспама (reports/Стандарт текста страниц.md, «Потолок переспама»; не голый %). -> [(явный?, вид, что)].
    Явные (для услуги — красный): запрос в ≥ 80 % H2, «запросный» список, скрытый текст. Остальное — ⚠."""
    out, q = [], m["q"]
    if len(q) >= 3 and len(m["h2"]) >= 4:
        n = sum(1 for h in m["h2"] if _std_hits(_std_tok(h), q))
        share = n * 100.0 / len(m["h2"])
        if share >= 80:
            out.append((True, "h2", f"главный запрос «{' '.join(q)}» в {n} из {len(m['h2'])} подзаголовков H2 ({share:.0f} % ≥ 80 %)"))
        elif share >= 50:
            out.append((False, "h2", f"главный запрос «{' '.join(q)}» в {n} из {len(m['h2'])} подзаголовков H2 ({share:.0f} % ≥ 50 %)"))
    if len(q) >= 2:
        toks_all = _std_tok(" ".join(m["blocks"]))
        tot = _std_hits(toks_all, q)
        if tot > 6 or (m["words"] and tot > m["words"] / 250.0 and tot > 2):
            out.append((False, "count", f"главный запрос целиком {tot} раз на {m['words']} слов (больше 6 или чаще 1 на 250 слов)"))
        near = 0
        for blk in m["pblocks"]:
            if _std_hits(_std_tok(blk), q) >= 2:
                near += 1
        sents = [x for blk in m["pblocks"] for x in re.split(r"(?<=[.!?…])\s+", blk) if x]
        prev = False
        for x in sents:
            cur = _std_hits(_std_tok(x), q) > 0
            if cur and prev:
                near += 1
            prev = cur
        if near:
            out.append((False, "near", f"главный запрос целиком дважды рядом (в одном абзаце или в соседних предложениях): {near} раз"))
        alt_hits = sum(1 for a in m["alts"] if a and _std_hits(_std_tok(a), q))
        if alt_hits >= 3 or (alt_hits >= 2 and alt_hits * 100.0 / max(1, len(m["alts"])) > 30):
            out.append((False, "alt", f"главный запрос в alt у {alt_hits} из {len(m['alts'])} картинок"))
        head = q[:2]
        for blk in m["pblocks"]:
            items = [x for x in re.split(r"\s*[,;•·]\s*", blk) if x]
            if len(items) >= 4 and not re.search(r"[.!?]\s", blk) and sum(1 for x in items if _std_hits(_std_tok(x), head)) >= 4:
                out.append((True, "list", f"список запросов через запятую, без предложений: «{blk[:120]}»"))
                break
        for what, s in (("title", m["title"]), ("H1", m["h1"])):
            if s and (_std_hits(_std_tok(s), q) >= 2 or len(s.split()) > 12):
                out.append((False, "head-" + what, f"{what} с запросом дважды или длиннее 12 слов: «{s[:100]}»"))
    for blk in m["pblocks"]:
        items = [x.strip() for x in re.split(r"\s*[,;•·]\s*|\s+и\s+", blk) if x.strip()]
        places = sum(1 for x in items if len(x.split()) <= 3 and _STD_PLACES.match(x.split()[0]))
        if places >= 8 and not re.search(r"[.!?]\s", blk):
            out.append((False, "places", f"блок из {places} названий городов/районов подряд: «{blk[:120]}»"))
            break
    hw = [h for h in m["hidden"] if len(h.split()) >= STD_HIDDEN_MIN]
    if hw:
        out.append((True, "hidden", f"скрытый текст (display:none / font-size:0 / вынос за экран вне меню и ответов): {len(hw)} блок(ов), "
                          f"«{hw[0][:100]}»"))
    seen, dup, adj, gen = {}, [], 0, 0
    last = None
    for href, txt, bi in m["links"]:
        t = " ".join(_std_tok(txt))
        if not t:
            continue
        if _STD_GENERIC_A.match(txt.strip()):
            gen += 1
        if len(t.split()) >= 2:
            seen[t] = seen.get(t, 0) + 1
            if last and last[0] == t and last[1] == bi:
                adj += 1
        last = (t, bi)
    dup = sorted(((n, t) for t, n in seen.items() if n > 3), reverse=True)
    if dup:
        out.append((False, "anchor-dup", "один и тот же анкор больше 3 раз: " + ", ".join(f"«{t}» ×{n}" for n, t in dup[:3])))
    if adj:
        out.append((False, "anchor-adj", f"один и тот же анкор подряд в одном абзаце: {adj} раз"))
    if gen:
        out.append((False, "anchor-gen", f"анкоры без смысла («подробнее», «читать далее», «здесь»): {gen}"))
    return out


def _std_shingles_sampled(sh):
    out = set()
    for x in sh:
        h = int.from_bytes(hashlib.md5(x.encode("utf-8")).digest()[:4], "little")
        if h % STD_CROSS_MOD == 0:
            out.add(h)
    return out


def _std_site_label(pre, hst, repo):
    if hst:
        return hst
    return REPO_SITE.get(repo, "") if pre.strip("/") in _FOLDER_KEYS else (pre.strip("/") or REPO_SITE.get(repo, ""))


def _std_corpus_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), STD_CROSS_FILE)


def std_corpus_load(path=None):
    """Слепок страниц наших сайтов: [(сайт, адрес, {выборка хешей})] или [] (нет файла)."""
    import base64
    import json
    import struct
    path = path or _std_corpus_path()
    if not os.path.isfile(path):
        return [], ""
    try:
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
    except Exception as e:
        return [], f"слепок {os.path.basename(path)} не читается: {e}"
    out = []
    for e in d.get("pages", []):
        raw = base64.b64decode(e.get("h", ""))
        out.append((e.get("site", ""), e.get("url", ""), set(struct.unpack("<%dI" % (len(raw) // 4), raw))))
    return out, d.get("built", "")


def std_corpus_build(src_spec, subdirs, host, repo, out_path):
    """Дописать в слепок (out_path) страницы одного источника: услуги, марки и главные, открытые для поиска, ≥ 150 слов.
    Записи того же сайта заменяются. Запуск: --cross-build <файл> --new <источник> --subdir … --site <репо>."""
    import base64
    import json
    import struct
    src = make_source(src_spec)
    files = src.files()
    pages = _site_pages(files, subdirs, host)
    src.prefetch(list(pages))
    fresh = []
    for p, (pre, hst, url) in sorted(pages.items()):
        raw = src.read(p)
        if not _newidx_page(raw):
            continue
        kind = _std_kind(url, raw, hst)
        if url != "/" and kind not in ("услуга", "марка", "студия", "язык"):
            continue
        toks = _main_tokens(raw)
        if len(toks) < STD_CROSS_MIN_WORDS:
            continue
        hs = sorted(_std_shingles_sampled(_shingles(toks)))
        site = _std_site_label(pre, hst, repo)
        fresh.append(dict(site=site, url=url, h=base64.b64encode(struct.pack("<%dI" % len(hs), *hs)).decode("ascii")))
    sites = {e["site"] for e in fresh}
    old = []
    if os.path.isfile(out_path):
        with open(out_path, encoding="utf-8") as fh:
            old = [e for e in json.load(fh).get("pages", []) if e.get("site") not in sites]
    allp = sorted(old + fresh, key=lambda e: (e["site"], e["url"]))
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(dict(v=1, built=time.strftime("%Y-%m-%d"), mod=STD_CROSS_MOD, shingle=READY_SHINGLE,
                       note="Слепок страниц наших сайтов для межсайтовой похожести (гейт 1.21): выборка 5-словных шинглов <main>, хеш md5[:4] % 16 == 0. "
                            "Обновить: python tools/text_loss_gate_sync.py --cross-refresh",
                       pages=allp), fh, ensure_ascii=False, separators=(",", ":"))
        fh.write("\n")
    return len(fresh), sorted(sites)


def std_check(old, new, subdirs, host="", repo=""):
    """Стандарт текста страниц (1.21). -> dict(red=[(путь, сайт, адрес, что)], warn=[(путь, сайт, адрес, что)],
    rows=[метрики новых/изменённых услуг], low=[давние услуги ниже стандарта], cross=[(сайт, адрес, %, похожая)], notes=[])."""
    ofiles, nfiles = old.files(), new.files()
    npg, opg = _site_pages(nfiles, subdirs, host), _site_pages(ofiles, subdirs, host)

    def tok(src, files, p):
        return files[p] if files[p] is not None else src.token(p)

    changed = {p for p in npg if p not in ofiles or tok(old, ofiles, p) != tok(new, nfiles, p)}
    res = dict(red=[], warn=[], rows=[], low=[], cross=[], notes=[], checked=0, old_spam=0)
    if not changed:
        return res
    roots = sorted({npg[p][0] for p in changed if npg[p][0] + "index.html" in npg})
    new.prefetch(sorted(changed))
    old.prefetch(sorted(p for p in changed if p in ofiles))
    targets = []      # (путь, корень, сайт, адрес, вид) — изменённые/новые открытые страницы любого вида стандарта
    for pre in roots:
        nroot = [p for p, v in npg.items() if v[0] == pre]
        big = len(nroot) > STD_FULL_MAX
        cand = [p for p in nroot if p in changed] if big else nroot
        if big:
            res["notes"].append(f"{npg[pre + 'index.html'][1] or pre.strip('/') or 'сайт'}: {len(nroot)} страниц (> {STD_FULL_MAX}) — "
                                f"стандарт проверяется только у новых и изменённых")
        new.prefetch(cand)
        for p in sorted(cand):
            _pre, hst, url = npg[p]
            raw = new.read(p)
            kind = _std_kind(url, raw, hst)
            if kind is None:
                continue
            is_ch = p in changed
            if kind == "услуга":
                res["checked"] += 1
            if not is_ch:
                if kind == "услуга":
                    m = std_metrics(raw)
                    if m["words"] < STD_MIN_WORDS or m["faq"] < STD_FAQ_MIN:
                        res["low"].append((p, hst, url, m["words"], m["faq"], _std_no_grow(hst, url, repo)))
                continue
            targets.append((p, pre, hst, url, kind))
            m = std_metrics(raw)
            oraw = old.read(p) if p in ofiles else None
            om = std_metrics(oraw) if oraw is not None else None
            opened = oraw is None or not _newidx_page(oraw)
            if kind == "услуга":
                why = []
                if opened:
                    if m["words"] < STD_MIN_WORDS:
                        why.append(f"{'новая' if oraw is None else 'открытая из noindex'} страница услуги: {m['words']} слов < {STD_MIN_WORDS}")
                    if m["faq"] < STD_FAQ_MIN:
                        why.append(f"{'новая' if oraw is None else 'открытая из noindex'} страница услуги: вопросов FAQ {m['faq']} < {STD_FAQ_MIN}")
                else:
                    if om["words"] >= STD_MIN_WORDS > m["words"]:
                        why.append(f"слов было {om['words']}, стало {m['words']} — ниже стандарта {STD_MIN_WORDS}")
                    if om["faq"] >= STD_FAQ_MIN > m["faq"]:
                        why.append(f"вопросов FAQ было {om['faq']}, стало {m['faq']} — меньше {STD_FAQ_MIN}")
                for w in why:
                    res["red"].append((p, hst, url, w))
                slug = url.strip("/").rsplit("/", 1)[-1].lower()
                if _STD_TOP.match(slug) and m["words"] < STD_TOP_WORDS:
                    res["warn"].append((p, hst, url, f"услуга с самым большим спросом: {m['words']} слов < {STD_TOP_WORDS} (норма топа)"))
                res["rows"].append(dict(p=p, host=hst, url=url, words=m["words"], faq=m["faq"],
                                        owords=om["words"] if om else None, ofaq=om["faq"] if om else None, opened=opened))
            elif kind == "марка" and ((opened and (m["words"] < STD_BRAND_DRAFT[0] or m["faq"] < STD_BRAND_DRAFT[1]))
                                       or (om and (om["words"] >= STD_BRAND_DRAFT[0] > m["words"] or om["faq"] >= STD_BRAND_DRAFT[1] > m["faq"]))):
                res["warn"].append((p, hst, url, f"марка ниже чернового стандарта ({STD_BRAND_DRAFT[0]} слов, FAQ {STD_BRAND_DRAFT[1]}): "
                                                 f"слов {m['words']}, FAQ {m['faq']}"))
            elif kind in ("студия", "язык") and opened and (m["words"] < STD_MIN_WORDS or m["faq"] < STD_FAQ_MIN):
                res["warn"].append((p, hst, url, f"{'сайт студии' if kind == 'студия' else 'языковая версия'} — стандарт услуги только "
                                                 f"для сведения: слов {m['words']}, FAQ {m['faq']}"))
            okeys = {k for _x, k, _w in std_spam(om)} if om else set()
            for explicit, k, w in std_spam(m):
                if k in okeys:            # тот же признак был и на прежней версии — не новость, только счётчик
                    res["old_spam"] += 1
                elif explicit and kind == "услуга":
                    res["red"].append((p, hst, url, "переспам: " + w))
                else:
                    res["warn"].append((p, hst, url, f"переспам ({kind}): " + w))
    # межсайтовая похожесть: изменённые/новые страницы против страниц ДРУГИХ наших сайтов (другие корни этой выкладки + слепок)
    if targets:
        others = {}
        corpus, built = std_corpus_load()
        if not corpus and not built:
            res["notes"].append(f"межсайтовая похожесть: слепка {STD_CROSS_FILE} нет рядом с инструментом — сравнено только с другими сайтами этой выкладки")
        elif built and not corpus:
            res["notes"].append("межсайтовая похожесть: " + built)
        all_roots = sorted({v[0] for v in npg.values() if v[0] + "index.html" in npg})
        for p, pre, hst, url, kind in targets:
            toks = _main_tokens(new.read(p))
            if len(toks) < STD_CROSS_MIN_WORDS:
                continue
            mine = _shingles(toks)
            if not mine:
                continue
            site = _std_site_label(pre, hst, repo)
            best, bwho = 0.0, ""
            for r2 in all_roots:
                if r2 == pre:
                    continue
                if r2 not in others:
                    plist = [q for q, v in npg.items() if v[0] == r2]
                    new.prefetch(plist)
                    others[r2] = [(npg[q][1] or r2.strip("/"), npg[q][2], _shingles(_main_tokens(new.read(q)))) for q in plist
                                  if _newidx_page(new.read(q))]
                for s2, u2, sh2 in others[r2]:
                    if not sh2:
                        continue
                    c = len(mine & sh2) * 100.0 / len(mine)
                    if c > best:
                        best, bwho = c, f"{s2}{u2}"
            if corpus and site:
                ms = _std_shingles_sampled(mine)
                if len(ms) >= 25:          # выборка меньше — оценка шумная (короткие страницы), не сравниваем
                    local = {x for r2 in all_roots if r2 != pre for x in [_std_site_label(r2, npg[r2 + 'index.html'][1], repo)]}
                    for s2, u2, hs in corpus:
                        if s2 == site or s2 in local or not hs:
                            continue
                        c = len(ms & hs) * 100.0 / len(ms)
                        if c > best:
                            best, bwho = c, f"{s2}{u2} (слепок {built})"
            if best > STD_CROSS_MAX:
                res["cross"].append((p, hst, url, best, bwho))
    return res


def std_apply_ok(res, entries):
    """Исключение красного стандарта: «стандарт: <адрес> | дата | слово Олега: …» -> разрешённые [(путь, сайт, адрес, что, слово)]."""
    pref = norm_key(STD_PREFIX)
    allowed, keep = [], []
    for p, hst, url, why in res["red"]:
        keys = page_keys(p, hst, url)
        ok = next((f"{e[1]}: {e[3]}" for e in entries if e[0].startswith(pref) and e[0][len(pref):].strip("/ ") in keys), None)
        (allowed.append((p, hst, url, why, ok)) if ok else keep.append((p, hst, url, why)))
    res["red"] = keep
    return allowed


def render_std(res, allowed, md=False):
    L = [""]
    a = lambda h, u: (h + u) if h else u
    li = "- " if md else "  "
    for x in res["notes"]:
        L.append("⚠ " + x)
    if res["rows"] or res["checked"]:
        L.append(f"Стандарт текста страниц (1.21, Олег 14.12): услуга ≥ {STD_MIN_WORDS} слов (норма {STD_NORM[0]}–{STD_NORM[1]}, "
                 f"топ-спрос {STD_TOP_WORDS}+; потолка нет), FAQ ≥ {STD_FAQ_MIN} — услуг на изменённых сайтах: {res['checked']}, "
                 f"новых/изменённых: {len(res['rows'])}")
    for r in res["rows"]:
        ok = r["words"] >= STD_MIN_WORDS and r["faq"] >= STD_FAQ_MIN
        was = "новая" if r["owords"] is None else (f"было {r['owords']} / {r['ofaq']}" + (", открыта из noindex" if r["opened"] else ""))
        L.append(li + f"{a(r['host'], r['url'])} — слов {r['words']}, FAQ {r['faq']} ({was}) {'✅' if ok else '⚠'}")
    for p, hst, url, why, ok in allowed:
        L.append(f"✔ стандарт, разрешено словом Олега: {a(hst, url)} — {why} — {ok}")
    if res["low"]:
        grow = [x for x in res["low"] if not x[5]]
        L.append(f"⚠ давние страницы услуг ниже стандарта — {len(res['low'])} (выкладку не держат; очередь доводки"
                 + (f"; из них {len(res['low']) - len(grow)} — услуги, которые Олег не развивает" if len(grow) != len(res["low"]) else "") + "):")
        for p, hst, url, w, f, nogrow in sorted(res["low"], key=lambda x: (x[5], x[3]))[:STD_SHOW]:
            L.append(li + f"{a(hst, url)} — слов {w}, FAQ {f}" + (" (не развиваем)" if nogrow else ""))
        if len(res["low"]) > STD_SHOW:
            L.append(f"  … и ещё {len(res['low']) - STD_SHOW}")
    if res["old_spam"]:
        L.append(f"⚠ давние признаки переспама на изменённых страницах (были и на прежней версии, не показаны): {res['old_spam']}")
    if res["warn"]:
        L.append(f"⚠ стандарт — предупреждения ({len(res['warn'])}, выкладку не держат):")
        for p, hst, url, why in res["warn"][:60]:
            L.append(li + f"{a(hst, url)} — {why}")
        if len(res["warn"]) > 60:
            L.append(f"  … и ещё {len(res['warn']) - 60}")
    if res["cross"]:
        L.append(f"⚠ похожа на страницу нашего другого сайта больше {STD_CROSS_MAX:g} % (5-словные шинглы, как 1.16; выкладку не держит — "
                 f"копия = Google прячет одну из двух): {len(res['cross'])}")
        for p, hst, url, c, who in res["cross"][:40]:
            L.append(li + f"{a(hst, url)} — {c:.0f} % с {who}")
    if not res["red"]:
        if res["rows"] or res["checked"] or res["warn"]:
            L.append("СТАНДАРТ ТЕКСТА УСЛУГ ✅" if not md else "Стандарт текста услуг соблюдён.")
        else:
            L.append("стандарт текста: новых и изменённых страниц услуг нет" if not md else "Стандарт текста: новых и изменённых страниц услуг нет.")
        return "\n".join(L)
    L.append(f"СТАНДАРТ ТЕКСТА СТРАНИЦЫ УСЛУГИ ❌ — {len(res['red'])}. Не публиковать (Олег 14.12 «Да так»: страница услуги — минимум "
             f"{STD_MIN_WORDS} слов, FAQ ≥ {STD_FAQ_MIN}; явный переспам — нет): дописать полезным (случаи, порядок проверки, FAQ) или показать Олегу.")
    for p, hst, url, why in res["red"][:200]:
        L.append(li + f"{a(hst, url)} — {why}  [{p}]")
    return "\n".join(L)


# ---------------------------------------------------------------- чужой номер на странице (1.22, С9-6, урок ГБО 13.12)
# Чей номер у страницы — по title (формула Олега 09.12: направление + город + телефон + имя), иначе по реестру
# (адрес страницы → свой мастер из sites/<сайт>/project.json niche.page_contacts), иначе главный номер сайта.
# Красное — на странице номер ДРУГОГО нашего мастера (кнопка tel:/WhatsApp, schema telephone, видимый текст <main>)
# или кнопка tel:/WhatsApp ведёт на номер, которого нет в реестре. Незнакомый номер в тексте — ⚠ (запчасти, партнёр и т. п.).
# Давнее (было и на прежней версии) — ⚠ «давние», выкладку не держит. Исключение — «номер: <адрес> | дата | слово Олега: …».
PHONE_PREFIX = "номер:"
PHONE_FILE = "masters_phones.json"
_PH_TEXT = re.compile(r"(?<![\d+])(?:\+\s?7|8)[\s ]*\(?\s*7\d\d\s*\)?[\s \-]*\d[\d\s \-]{5,11}\d(?!\d)")
_PH_TEL = re.compile(r"""href\s*=\s*["']\s*tel:([^"']+)""", re.I)
_PH_WA = re.compile(r"""href\s*=\s*["'](?:https?:)?//(?:wa\.me/|api\.whatsapp\.com/send/?\?[^"']*?phone=)\+?(\d+)"""
                    r"""|href\s*=\s*["']whatsapp://send\?[^"']*?phone=\+?(\d+)""", re.I)
_PH_LD = re.compile(r'"telephone"\s*:\s*"([^"]+)"')
_PH_SCRIPT = re.compile(r"<script\b([^>]*)>.*?</script\s*>", re.I | re.S)
_PH_MAIN = re.compile(r"<main\b.*?</main\s*>", re.I | re.S)
# главная, «Контакты», хаб «Услуги», «О нас»: там законно стоят номера всех мастеров СВОЕГО сайта (у направления свой мастер)
_PH_HUB = re.compile(r"^/(?:|kontakty|contacts|servis|uslugi|uslugi-[a-z0-9-]+|ceny|prices|mastera|o-nas|ob-[a-z0-9-]+|about[a-z0-9-]*)/?$")


def phone_norm(s):
    """'+7 (701) 121-11-10' / '87011211110' / 'tel:+77011211110' -> '77011211110' (иначе None)."""
    d = re.sub(r"\D", "", s or "")
    if len(d) == 11 and d[0] in "78":
        return "7" + d[1:]
    return None


def _phones_in(text, partial=None):
    """Полные номера (11 цифр с 7/8) из текста; неполные «+7 …» с 10 цифрами — в partial (если передан список)."""
    out = []
    for m in _PH_TEXT.finditer(text or ""):
        n = phone_norm(m.group(0))
        if n:
            out.append(n)
        elif partial is not None and len(re.sub(r"\D", "", m.group(0))) == 10 and m.group(0).lstrip().startswith("+"):
            partial.append(" ".join(m.group(0).split()))
    return out


def phone_facts(raw):
    """Номера страницы по местам: title, кнопки (tel:/WhatsApp вне скриптов), schema telephone, видимый текст (<main> или страница)."""
    text = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else raw
    ld = [phone_norm(x) for x in _PH_LD.findall(text)]
    body = _PH_SCRIPT.sub(lambda m: "" if "ld+json" not in m.group(1).lower() else m.group(0), text)
    btn = [phone_norm(x) for x in _PH_TEL.findall(body)] + [phone_norm(a or b) for a, b in _PH_WA.findall(body)]
    m = _PH_MAIN.search(body)
    part = []
    text_n = set()
    for line in visible_lines(m.group(0) if m else body):
        text_n.update(_phones_in(line, part))
    return dict(title=set(_phones_in(_title_of(raw) or "")), btn={x for x in btn if x}, ld={x for x in ld if x},
                text=text_n, partial=set(part))


def _phone_reg_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), PHONE_FILE)


def phone_reg_load(path=None):
    """-> (реестр | None, заметка). Реестр: who {номер: подпись}, group {номер: frozenset номеров того же мастера},
    sites {сайт: (главный номер, {адрес: номер})}, ignore {номера-примеры}."""
    import json
    path = path or _phone_reg_path()
    if not os.path.isfile(path):
        return None, f"реестра номеров {os.path.basename(path)} нет рядом с гейтом — проверка «чужой номер» пропущена"
    try:
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
    except Exception as e:
        return None, f"реестр номеров {os.path.basename(path)} не читается: {e}"
    who, group, site_nums = {}, {}, {}
    for mm in d.get("masters", []):
        nums = frozenset(x for x in (phone_norm(p) for p in mm.get("phones", [])) if x)
        for n in nums:
            who[n] = mm.get("who", "")
            group[n] = nums
        for st in mm.get("sites", []):
            site_nums.setdefault(st, set()).update(nums)
    sites = {}
    for s, v in d.get("sites", {}).items():
        sites[s] = (phone_norm(v.get("main", "")), {norm_key(u): phone_norm(n) for u, n in (v.get("pages") or {}).items()})
    ign = {x for x in (phone_norm(p) for p in d.get("ignore", [])) if x}
    return dict(who=who, group=group, sites=sites, site_nums=site_nums, ignore=ign, built=d.get("built", "")), ""


def _phone_site(reg, hst, repo):
    s = hst or REPO_SITE.get(repo, "")
    if s in reg["sites"]:
        return s
    s2 = s[4:] if s.startswith("www.") else s
    if s2 in reg["sites"]:
        return s2
    near = [k for k in reg["sites"] if k.split(".")[0] == s2]      # папка sites-www без домена: oneservice -> oneservice.kz
    return near[0] if len(near) == 1 else ""


def phone_owner(reg, facts, hst, url, repo=""):
    """Чьи номера у страницы: (номера, откуда) или (None, '') — сайт не из реестра и в title номера нет."""
    t = facts["title"] - reg["ignore"]
    known = {n for n in t if n in reg["group"]}
    if known:
        own = set(t)
        for n in known:
            own |= reg["group"][n]
        return own, "title"
    if t:
        return set(t), "title"
    s = _phone_site(reg, hst, repo)
    if not s:
        return None, ""
    main, pages = reg["sites"][s]
    n = pages.get(norm_key(url))
    if n:
        return set(reg["group"].get(n, {n})), "реестр страницы"
    if main:
        return set(reg["group"].get(main, {main})), "главный номер сайта"
    return None, ""


_PHONE_WHERE = {"btn": "кнопка tel:/WhatsApp", "ld": "schema telephone", "text": "текст страницы"}


def phone_problems(reg, raw, hst, url, repo=""):
    """-> [(красное?, ключ, текст)] для одной страницы."""
    f = phone_facts(raw)
    own, why = phone_owner(reg, f, hst, url, repo)
    if not own:
        return []
    out = []
    lab = lambda n: f"+{n[0]} {n[1:4]} {n[4:7]} {n[7:9]} {n[9:]}"
    whose = " / ".join(sorted({reg["who"].get(n, "") for n in own} - {""})) or "?"
    ok = set(own) | reg["ignore"]
    if _PH_HUB.match(url or "/"):
        ok |= reg["site_nums"].get(_phone_site(reg, hst, repo), set())
    for kind in ("btn", "ld", "text"):
        for n in sorted(f[kind] - ok):
            if n in reg["who"]:
                out.append((True, f"{kind}:{n}", f"{_PHONE_WHERE[kind]}: номер {reg['who'][n]} {lab(n)}, а страница — "
                                                 f"{whose} {lab(min(own))} ({why})"))
            elif kind == "text":
                out.append((False, f"{kind}:{n}", f"{_PHONE_WHERE[kind]}: незнакомый номер {lab(n)} (нет в реестре; "
                                                  f"страница — {whose} {lab(min(own))})"))
            else:
                out.append((True, f"{kind}:{n}", f"{_PHONE_WHERE[kind]}: номер {lab(n)}, которого нет в реестре мастеров, а страница — "
                                                 f"{whose} {lab(min(own))} ({why})"))
    for x in sorted(f["partial"]):
        out.append((False, "part:" + re.sub(r"\D", "", x), f"неполный номер в тексте «{x}» (10 цифр; страница — {whose} {lab(min(own))})"))
    return out


def phone_check(old, new, subdirs, host="", repo=""):
    """Чужой номер на странице (1.22). -> dict(red=[(путь, сайт, адрес, что)], old=[…давние…], warn=[…], notes=[], checked=N)."""
    res = dict(red=[], old=[], warn=[], notes=[], checked=0)
    reg, note = phone_reg_load()
    if reg is None:
        res["notes"].append(note)
        return res
    ofiles, nfiles = old.files(), new.files()
    npg = _site_pages(nfiles, subdirs, host)

    def tok(src, files, p):
        return files[p] if files[p] is not None else src.token(p)

    changed = sorted(p for p in npg if p not in ofiles or tok(old, ofiles, p) != tok(new, nfiles, p))
    if not changed:
        return res
    new.prefetch(changed)
    old.prefetch([p for p in changed if p in ofiles])
    for p in changed:
        _pre, hst, url = npg[p]
        raw = new.read(p)
        probs = phone_problems(reg, raw, hst, url, repo)
        res["checked"] += 1
        if not probs:
            continue
        was = {k for _r, k, _t in phone_problems(reg, old.read(p), hst, url, repo)} if p in ofiles else set()
        for red, k, why in probs:
            if k in was:
                res["old"].append((p, hst, url, why))
            elif red:
                res["red"].append((p, hst, url, why))
            else:
                res["warn"].append((p, hst, url, why))
    return res


def phone_apply_ok(res, entries):
    """Исключение: «номер: <адрес> | дата | слово Олега: …» -> разрешённые [(путь, сайт, адрес, что, слово)]."""
    pref = norm_key(PHONE_PREFIX)
    allowed, keep = [], []
    for p, hst, url, why in res["red"]:
        keys = page_keys(p, hst, url)
        ok = next((f"{e[1]}: {e[3]}" for e in entries if e[0].startswith(pref) and e[0][len(pref):].strip("/ ") in keys), None)
        (allowed.append((p, hst, url, why, ok)) if ok else keep.append((p, hst, url, why)))
    res["red"] = keep
    return allowed


def render_phones(res, allowed, md=False):
    L = [""]
    a = lambda h, u: (h + u) if h else u
    li = "- " if md else "  "
    for x in res["notes"]:
        L.append("⚠ " + x)
    for p, hst, url, why, ok in allowed:
        L.append(f"✔ номер, разрешено словом Олега: {a(hst, url)} — {why} — {ok}")
    if res["old"]:
        L.append(f"⚠ давние номера не того мастера (были и на прежней версии; выкладку не держат, починить — номер выбирает Олег): {len(res['old'])}")
        for p, hst, url, why in res["old"][:40]:
            L.append(li + f"{a(hst, url)} — {why}")
    if res["warn"]:
        L.append(f"⚠ незнакомые и неполные номера в тексте (нет в реестре мастеров; выкладку не держат): {len(res['warn'])}")
        for p, hst, url, why in res["warn"][:40]:
            L.append(li + f"{a(hst, url)} — {why}")
    if not res["red"]:
        if res["checked"]:
            L.append("ЧУЖИХ НОМЕРОВ НЕТ ✅" if not md else "Чужих номеров нет.")
        return "\n".join(L)
    L.append(f"ЧУЖОЙ НОМЕР НА СТРАНИЦЕ ❌ — {len(res['red'])}. Не публиковать (урок ГБО 13.12): кнопки, schema и текст страницы — "
             f"номер того же мастера, что в title (или в реестре сайта). Номер выбирает Олег; партнёр со своим номером — своя страница.")
    for p, hst, url, why in res["red"][:200]:
        L.append(li + f"{a(hst, url)} — {why}  [{p}]")
    return "\n".join(L)


def phone_reg_build(src_spec, out_path):
    """Реестр номеров из avtoelektrik-src: src/marshruty.json (мастера эталона) + sites/*/project.json (phone, phone2,
    whatsapp, niche.page_contacts). Мастера с общим номером склеиваются. -> (мастеров, сайтов)."""
    import datetime
    import json
    src = make_source(src_spec)
    names = src.all_files() if hasattr(src, "all_files") else set(src.files())
    want = sorted(p for p in names if p == "src/marshruty.json" or re.fullmatch(r"sites/[^/]+/project\.json", p))
    groups, sites, ignore = [], {}, set()

    def add(nums, who, site):
        nums = {x for x in (phone_norm(n) for n in nums) if x}
        if nums:
            groups.append([nums, {who} if who else set(), {site}])

    oleg = ""
    for p in want:
        data = src.read_any(p)
        if not data:
            continue
        d = json.loads(data.decode("utf-8"))
        if p == "src/marshruty.json":
            ignore |= {x for x in (phone_norm(n) for n in d.get("phone_examples", [])) if x}
            for key, m in (d.get("masters") or {}).items():
                for s in [k for k, v in (d.get("sites") or {}).items() if key in v.get("masters", [])]:
                    add([m.get("phone", "")], m.get("name", ""), s)
                    if key == "oleg":
                        oleg = phone_norm(m.get("phone", ""))
                        sites.setdefault(s, {"main": oleg, "pages": {}})
            continue
        site = re.sub(r"^https?://", "", d.get("site", "")).strip("/")
        if not site:
            continue
        add([d.get("phone", ""), d.get("phone2", ""), d.get("whatsapp", "")], d.get("name", ""), site)
        pages = {}
        for u, v in ((d.get("niche") or {}).get("page_contacts") or {}).items():
            n = phone_norm((v or {}).get("phone", ""))
            if not n:
                continue
            mm = re.search(r"[Мм]астер\s*(?:—|-)?\s*([A-ZА-ЯЁӘҒҚҢӨҰҮҺІ][\w-]+)", (v or {}).get("contacts_note", ""))
            add([n], mm.group(1) if mm else "", site)
            pages[u] = n
        sites[site] = {"main": phone_norm(d.get("phone", "")) or "", "pages": pages}
    for s in REPO_SITE.values():                       # help и pdd-pro.kz — сайты Олега
        if s not in sites and oleg:
            sites[s] = {"main": oleg, "pages": {}}
    merged = []
    for g in groups:
        for m in merged:
            if m[0] & g[0]:
                m[0] |= g[0]
                m[1] |= g[1]
                m[2] |= g[2]
                break
        else:
            merged.append([set(g[0]), set(g[1]), set(g[2])])
    out = {"_": "Реестр наших номеров для гейта 1.22 «чужой номер на странице». Собирается из avtoelektrik-src: "
                "src/marshruty.json + sites/*/project.json (python tools/text_loss_gate.py --phones-build tools/masters_phones.json "
                "--new <avtoelektrik-src>@origin/main или text_loss_gate_sync.py --phones-refresh). Руками не править.",
           "built": datetime.date.today().isoformat(),
           "masters": [{"who": " / ".join(sorted(x for x in w if re.search("[А-Яа-яЁё]", x)) or sorted(w)), "phones": sorted(n),
                        "sites": sorted(s)} for n, w, s in merged],
           "sites": {k: sites[k] for k in sorted(sites)},
           "ignore": sorted(ignore)}
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    return len(merged), len(sites)


# ---------------------------------------------------------------- папка --subdir пустая или не найдена (1.22.5, «Главная» 14.12)
# Урок 14.12: --subdir oneservice.kz/site вместо oneservice/site — гейт видел 0 страниц, сравнивать было нечего, и писал зелёный.
def subdir_check(new, subdirs):
    """-> [(папка, подсказка)] — папки --subdir, где в «стало» нет ни одной страницы .html."""
    import difflib
    nfiles = new.files()
    pages = [p for p in nfiles if p.lower().endswith((".html", ".htm"))]
    out = []
    for sd in subdirs:
        if any(split_root(p, [sd]) for p in pages):
            continue
        sp = [x for x in sd.strip("/").split("/") if x]
        hint = ""
        if sp:
            tail = "/".join(sp[1:])
            cands = sorted({p.split("/")[0] for p in pages if p.count("/") >= len(sp) and (not tail or p.split("/", 1)[1].startswith(tail + "/"))})
            near = difflib.get_close_matches(sp[0], cands, n=3, cutoff=0.5) if len(sp) > 1 else []
            near = near or [c for c in cands if sp[0].split(".")[0] in c][:3]
            if near:
                hint = "похоже на: " + ", ".join(n + ("/" + tail if tail else "") for n in near)
        out.append((sd or "(всё дерево)", hint))
    return out


def render_subdirs(bad, md=False):
    if not bad:
        return ""
    L = ["", f"ПАПКА САЙТА НЕ НАЙДЕНА ИЛИ ПУСТАЯ ❌ — в «стало» 0 страниц: проверять нечего, зелёный был бы ложным. "
             "Не публиковать по этому отчёту: проверьте --subdir (в sites-www — папка репо, например oneservice/site, а не oneservice.kz/site)."]
    for sd, hint in bad:
        L.append(("- " if md else "  ") + f"--subdir «{sd}»" + (f" — {hint}" if hint else ""))
    return "\n".join(L) + "\n\n"


# ---------------------------------------------------------------- ссылка на несуществующий якорь (1.22.2, «Главная» 14.12)
# href="#id" или "/страница#id": на целевой странице нет элемента с таким id (или <a name>) — пункт меню / кнопка «в никуда».
# 14.12 так были сломаны «Направления» на такси (/#napravleniya), «Что с коробкой?» на АКПП Алматы (/#simptomy) и «Подобрать вышку»
# на автовышках (/#podbor) — гейт их не видел. Красный — битый якорь, которого не было на прежней версии страницы-источника; давний — ⚠.
# Не проверяются: «#», «#top», «#!…»/«#/…» (маршруты скриптов), «#:~:text=», якоря со «=»; ссылки на другие сайты и на несуществующие
# страницы (это — проверка ссылок), ссылки внутри <script> (вкладки приложения), цели-оболочки приложения (нет <main>, свой скрипт —
# главная help: экраны рисует зашифрованный app.js). id, вписанные в скрипты страницы (id="…" в строке JS), считаются существующими.
ANCHOR_PREFIX = "якорь:"   # исключение — только строкой с этим словом: старые бессрочные строки страницы битый якорь не прощают
ANCHOR_FULL_MAX = 3000       # в корне больше страниц (help) — источники только новые и изменённые
_ANCHOR_IDS = re.compile(rb"""(?:\bid|<a\b[^>]*?\bname)\s*=\s*\\?["']([^"'\\<>]+)\\?["']""", re.I)
_ANCHOR_JS_ID = re.compile(rb"""\.id\s*=\s*["']([^"'\\<>]+)["']""")
_ANCHOR_SCRIPT = re.compile(rb"<script\b[^>]*>.*?</script\s*>", re.I | re.S)   # ссылки, собранные скриптом (вкладки /app: #zayavka), — не якоря


def _anchor_skip(frag):
    return (not frag or frag.lower() == "top" or frag[0] in "!/" or frag.startswith(":~:") or "=" in frag)


def _anchor_links(raw, page_url, host):
    """-> [(адрес цели, якорь, href)] для внутренних ссылок с якорем (адрес цели — как у _link_targets)."""
    from urllib.parse import urljoin, urlparse, unquote
    out = []
    base = "https://x" + (page_url if re.search(r"(?i)\.html?$", page_url) else page_url.rstrip("/") + "/")
    for m in _A_ANY.finditer(_ANCHOR_SCRIPT.sub(b" ", raw or b"")):
        h0 = html.unescape(m.group(1).decode("utf-8", "replace")).strip()
        if "#" not in h0 or re.match(r"(?i)^(?:mailto:|tel:|javascript:|data:|sms:|whatsapp:)", h0):
            continue
        h, frag = h0.split("#", 1)
        frag = unquote(frag).strip()
        if _anchor_skip(frag):
            continue
        if not h:
            out.append((page_url, frag, h0))
            continue
        if re.match(r"(?i)^(?:https?:)?//", h):
            hh = re.sub(r"(?i)^(?:https?:)?//(?:www\.)?", "", h)
            if not host or not (hh.lower() == host.lower() or hh.lower().startswith(host.lower() + "/")):
                continue
            h = "/" + hh[len(host):].lstrip("/")
        if re.match(r"(?i)^[a-z][a-z0-9+.-]*:", h):
            continue
        path = urlparse(urljoin(base, h)).path
        path = re.sub(r"/index\.html?$", "/", path).strip("/")
        out.append(("/" + path if path else "/", frag, h0))
    return out


_ANCHOR_SHELL = re.compile(rb"""<script\b[^>]*\bsrc\s*=\s*["']/(?!/)""", re.I)


def anchor_ids(raw):
    """id и <a name> страницы; None — страница-оболочка приложения (нет <main>, свой скрипт рисует экран: главная help) — не проверяем."""
    from urllib.parse import unquote
    if not re.search(rb"<main\b", raw or b"", re.I) and _ANCHOR_SHELL.search(raw or b""):
        return None
    ids = {html.unescape(x.decode("utf-8", "replace")).strip() for x in _ANCHOR_IDS.findall(raw or b"")}
    ids |= {x.decode("utf-8", "replace").strip() for x in _ANCHOR_JS_ID.findall(raw or b"")}
    return ids | {unquote(x) for x in ids}


def _anchor_broken(src, pages_by_url, p, url, hst, cache):
    """Битые якоря страницы p: {href: что}."""
    out = {}
    links = _anchor_links(src.read(p), url, hst)
    for tgt, frag, href in links:
        tp = pages_by_url.get(tgt)
        if tp is None:
            continue                      # нет такой страницы — не про якорь
        if tp not in cache:
            cache[tp] = anchor_ids(src.read(tp))
        if cache[tp] is not None and frag not in cache[tp]:
            out[href] = (f"«{href}» — на {'этой же странице' if tp == p else tgt} нет id «{frag}»")
    return out


def anchor_check(old, new, subdirs, host=""):
    """-> dict(red=[(путь, сайт, адрес, что)], old=[…давние…], notes=[], checked=N)."""
    res = dict(red=[], old=[], notes=[], checked=0)
    ofiles, nfiles = old.files(), new.files()
    npg, opg = _site_pages(nfiles, subdirs, host), _site_pages(ofiles, subdirs, host)

    def tok(src, files, p):
        return files[p] if files[p] is not None else src.token(p)

    changed = {p for p in npg if p not in ofiles or tok(old, ofiles, p) != tok(new, nfiles, p)}
    if not changed:
        return res
    roots = sorted({npg[p][0] for p in changed})
    ncache, ocache = {}, {}
    for pre in roots:
        nroot = {p: v for p, v in npg.items() if v[0] == pre}
        oroot = {p: v for p, v in opg.items() if v[0] == pre}
        big = len(nroot) > ANCHOR_FULL_MAX
        srcs = sorted(p for p in nroot if p in changed) if big else sorted(nroot)
        if big:
            res["notes"].append(f"{nroot[srcs[0]][1] or pre.strip('/') or 'сайт'}: {len(nroot)} страниц — якоря проверяются только "
                                f"со страниц новых и изменённых (ссылки на убранный id со старых страниц не видны)")
        nby = {v[2]: p for p, v in nroot.items()}
        oby = {v[2]: p for p, v in oroot.items()}
        new.prefetch(list(nroot) if not big else srcs)
        ofetched = False
        for p in srcs:
            _pre, hst, url = nroot[p]
            bad = _anchor_broken(new, nby, p, url, hst, ncache)
            res["checked"] += 1
            if not bad:
                continue
            was = {}
            if p in oroot:
                if not ofetched:
                    old.prefetch(list(oroot))
                    ofetched = True
                was = _anchor_broken(old, oby, p, oroot[p][2], hst, ocache)
            for href, why in sorted(bad.items()):
                (res["old"] if href in was else res["red"]).append((p, hst, url, why))
    return res


def render_anchors(res, allowed, md=False):
    L = [""]
    a = lambda h, u: (h + u) if h else u
    li = "- " if md else "  "
    for x in res["notes"]:
        L.append("⚠ " + x)
    for p, hst, url, why, ok in allowed:
        L.append(f"✔ якорь, разрешено словом Олега: {a(hst, url)} — {why} — {ok}")
    if res["old"]:
        L.append(f"⚠ давние ссылки на несуществующий якорь (были и на прежней версии; выкладку не держат, починить): {len(res['old'])}")
        for p, hst, url, why in res["old"][:40]:
            L.append(li + f"{a(hst, url)} — {why}")
        if len(res["old"]) > 40:
            L.append(f"  … и ещё {len(res['old']) - 40}")
    if not res["red"]:
        if res["checked"]:
            L.append("ЯКОРЕЙ В НИКУДА НЕТ ✅" if not md else "Якорей в никуда нет.")
        return "\n".join(L)
    L.append(f"ССЫЛКА НА НЕСУЩЕСТВУЮЩИЙ ЯКОРЬ ❌ — {len(res['red'])}. Не публиковать: пункт меню / кнопка ведёт «в никуда» "
             f"(14.12: такси /#napravleniya, АКПП Алматы /#simptomy, автовышки /#podbor). Вернуть id блоку или поправить ссылку. Исключение — только «якорь: <адрес> | дата | слово Олега».")
    for p, hst, url, why in res["red"][:200]:
        L.append(li + f"{a(hst, url)} — {why}  [{p}]")
    if len(res["red"]) > 200:
        L.append(f"  … и ещё {len(res['red']) - 200}")
    return "\n".join(L)


def dups_report(src_spec, subdirs, host, out_path):
    """Полный список групп дублей title/description (для ручного разбора): --dups-report файл --new <источник>."""
    new = make_source(src_spec)
    nfiles = new.files()
    npg = _site_pages(nfiles, subdirs, host)
    res = {}
    for pre in sorted({v[0] for v in npg.values()}):
        if pre + "index.html" in npg:
            res[pre] = collect_dups(new, nfiles, npg, pre)
    L = []
    for pre, g in res.items():
        L.append(f"## {pre or '(корень)'}")
        for kind in ("title", "description"):
            L.append(f"### {kind}: групп {len(g[kind])}, страниц {sum(len(v) for v in g[kind].values())}")
            for val, mem in sorted(g[kind].items(), key=lambda kv: -len(kv[1])):
                L.append(f"- «{val}» — {len(mem)} стр.")
                for p in mem:
                    L.append(f"  - {npg[p][1] + npg[p][2] if npg[p][1] else npg[p][2]}")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    return res, npg


def addr(r):
    return (r["host"] + r["url"]) if r["host"] else r["url"]


def apply_ok(rows, entries):
    allowed = []
    for r in rows:
        if not r["flagged"]:
            continue
        keys = page_keys(r["path"], r["host"], r["url"])
        loss = r["old"] - r["new"]
        for key, date, limit, text, f, n in entries:
            if key in keys and (limit is None or loss <= limit):
                r["flagged"] = False
                r["ok"] = f"{date}: {text}"
                allowed.append(r)
                break
    return allowed


# ---------------------------------------------------------------- вывод
def render(rows, stats, args, allowed, warns, ok_note, old, new, md=False):
    bad = sorted([r for r in rows if r["flagged"]], key=lambda r: r["new"] - r["old"])
    L = []
    h = (lambda s: f"### {s}") if md else (lambda s: s)
    L.append(f"Гейт «ничего не потерялось» v{VERSION}: {old.label}  →  {new.label}")
    L.append(f"Порог: страница теряет ≥ {args.min_words} слов И ≥ {args.min_pct:g} %, либо исчезла. "
             f"Страниц: было {stats['pages_old']}, стало {stats['pages_new']}; файлов изменено {stats['changed']} (из них с другим текстом {stats['text_changed']}), "
             f"добавлено {stats['added']}, исчезло {stats['vanished']}. "
             f"Слов на изменённых страницах: {stats['words_old']} → {stats['words_new']} "
             f"({stats['words_new'] - stats['words_old']:+d}).")
    for w in warns:
        L.append("⚠ " + w)
    if ok_note:
        L.append("⚠ " + ok_note)
    for r in allowed:
        L.append(f"✔ разрешено словом Олега: {addr(r)} ({r['old']}→{r['new']}) — {r['ok']}")
    warned = [r for r in rows if r.get("warn") and not r["flagged"]]
    if not bad:
        L.append("ПОТЕРЬ ТЕКСТА НЕТ ✅" if not md else "Потерь текста нет.")
        _render_warn(L, warned, args, md)
        return "\n".join(L)
    L.append("")
    L.append(f"ПОТЕРЯ ТЕКСТА ❌ — страниц: {len(bad)}. Не публиковать и не коммитить, пока Олег не ответил по каждой.")
    ml = args.md_max_lines if md else args.max_lines      # в issue строк меньше: у GitHub лимит на длину текста
    if len(bad) > 3:                                      # сначала весь список страниц одним взглядом, потом подробности
        L.append("")
        L.append("Все страницы:")
        for r in bad:
            L.append(("- " if md else "  ") + (f"{addr(r)} — ИСЧЕЗЛА (было {r['old']})" if r["kind"] == "gone"
                     else f"{addr(r)} — {r['old']}→{r['new']} слов (−{r['old'] - r['new']}, −{(r['old'] - r['new']) * 100.0 / r['old']:.0f} %)"))
    for i, r in enumerate(bad):
        L.append("")
        if i >= args.max_pages:
            L.append(("- " if md else "  ") + f"{addr(r)}: {r['old']}→{r['new']} слов")
            continue
        if r["kind"] == "gone":
            L.append(h(f"{addr(r)} — СТРАНИЦА ИСЧЕЗЛА (было {r['old']} слов)  [{r['path']}]"))
        else:
            d = r["old"] - r["new"]
            L.append(h(f"{addr(r)} — было {r['old']}, стало {r['new']} слов (−{d}, −{d * 100.0 / r['old']:.1f} %)  [{r['path']}]"))
        gone = r["gone"]
        if gone:
            gw = sum(len(s.split()) for s in gone)
            L.append(f"ушло строк: {len(gone)} (≈{gw} слов); самые длинные:" if len(gone) > ml
                     else f"ушедшие строки ({len(gone)}, ≈{gw} слов):")
            show = sorted(gone, key=lambda s: -len(s.split()))[:ml] if len(gone) > ml else gone
            cap = 220 if md else 400
            for s in show:
                s = s if len(s) <= cap else s[:cap - 3] + "…"
                L.append(("- " if md else "  - ") + s)
            if len(gone) > ml:
                L.append(f"  … и ещё {len(gone) - ml}")
        else:
            L.append("(отдельных ушедших строк нет: текст сжат/склеен — сравните страницы целиком)")
    _render_warn(L, warned, args, md)
    L.append("")
    L.append("Что делать: показать список Олегу (в «Главную»). Вернуть смысл — или, если Олег сказал «да, это дубль/вода», "
             f"записать его слово в {OK_FILE_REL} (только по его «да»).")
    return "\n".join(L)


def _render_warn(L, warned, args, md):
    """Не блокирует: страница под порогом, но абзац целиком исчез (как «Меня зовут Олег…» на большой странице)."""
    if not warned:
        return
    L.append("")
    L.append(f"⚠ Внимание (не блокирует): на {len(warned)} стр. под порогом исчезли абзацы ≥ {args.warn_line_words} слов — "
             "если это не правка смысла, оставьте; если не уверены — покажите Олегу:")
    for r in sorted(warned, key=lambda r: -max(len(x.split()) for x in r["warn"]))[:10]:
        L.append(("- " if md else "  ") + f"{addr(r)} ({r['old']}→{r['new']}):")
        for x in r["warn"][:3]:
            L.append(("  - " if md else "      - ") + (x if len(x) <= 300 else x[:297] + "…"))


def main(argv=None):
    try:   # консоль Windows (cp1251) не умеет ⚠ ✅ ❌; вывод всегда в UTF-8
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Гейт потерь видимого текста между двумя версиями сайта",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--old", help="папка | путь_к_репо@коммит | …::подпапка — как было")
    ap.add_argument("--new", help="папка | путь_к_репо@коммит | …::подпапка — как стало")
    ap.add_argument("--repo", help="короткая запись: репо, сравнить --base с --head")
    ap.add_argument("--base", default="HEAD~1")
    ap.add_argument("--head", default="HEAD")
    ap.add_argument("--subdir", action="append", help="папка сайта в репо (site, www, \"*/site\"); можно несколько")
    ap.add_argument("--min-words", type=int, default=DEFAULT_MIN_WORDS)
    ap.add_argument("--min-pct", type=float, default=DEFAULT_MIN_PCT)
    ap.add_argument("--ok-file", action="append", help="файл исключений (по умолчанию docs/text-loss-ok.txt)")
    ap.add_argument("--md", help="записать отчёт в Markdown (для issue) в этот файл")
    ap.add_argument("--warn-line-words", type=int, default=40,
                    help="предупреждать (не блокируя), если на странице под порогом исчез абзац из N+ слов; 0 — выключить")
    ap.add_argument("--max-new-indexed", type=int, default=None,
                    help="сколько НОВЫХ страниц в индексе можно выпустить за одну выкладку на сайт; переопределяет ВСЕ лимиты (для ручных прогонов); "
                         "по умолчанию — лимит сайта (1.13: встроенный / docs/new-pages-limits.txt / слово Олега)")
    ap.add_argument("--site", default="", help="репо/сайт, если по origin его не узнать (avtoelektrik-pro-www, avtoelektrik-app, pdd-pro-www, sites-www)")
    ap.add_argument("--limits-file", action="append", help="файл шагов лесенки (по умолчанию docs/new-pages-limits.txt)")
    ap.add_argument("--week-base", default="", help="коммит «состояние неделю назад» для недельного счёта (по умолчанию ищется по git-истории)")
    ap.add_argument("--no-week", action="store_true", help="не считать новые страницы за 7 дней")
    ap.add_argument("--host", default="", help="метка сайта (домен) для адресов страниц и исключений, если подпапка её не даёт")
    ap.add_argument("--cross-build", help="не сравнивать, а дописать в этот файл слепок страниц источника --new для межсайтовой похожести (1.21)")
    ap.add_argument("--phones-build", help="не сравнивать, а собрать реестр номеров мастеров (1.22) из avtoelektrik-src (--new <репо>@origin/main) в этот файл")
    ap.add_argument("--dups-report", help="не сравнивать, а записать в этот файл ВСЕ группы дублей title/description источника --new (1.16)")
    ap.add_argument("--max-lines", type=int, default=25, help="сколько ушедших строк печатать на страницу")
    ap.add_argument("--md-max-lines", type=int, default=8, help="то же в отчёте --md (для issue; при нехватке места уменьшается само)")
    ap.add_argument("--max-pages", type=int, default=60, help="сколько страниц подробно печатать (остальные — списком)")
    args = ap.parse_args(argv)

    if args.dups_report:
        if not args.new:
            ap.error("--dups-report требует --new")
        res, _ = dups_report(args.new, args.subdir or [""], args.host, args.dups_report)
        print("групп title:", sum(len(g["title"]) for g in res.values()), "групп description:", sum(len(g["description"]) for g in res.values()))
        return 0
    if args.phones_build:
        if not args.new:
            ap.error("--phones-build требует --new (avtoelektrik-src@origin/main)")
        n, ns = phone_reg_build(args.new, args.phones_build)
        print(f"реестр номеров {args.phones_build}: мастеров {n}, сайтов {ns}")
        return 0
    if args.cross_build:
        if not args.new:
            ap.error("--cross-build требует --new")
        n, sites = std_corpus_build(args.new, args.subdir or [""], args.host, args.site, args.cross_build)
        print(f"слепок {args.cross_build}: записано страниц {n}, сайты: {', '.join(sites) or '—'}")
        return 0
    if args.repo:
        if args.old or args.new:
            ap.error("--repo не сочетается с --old/--new")
        args.old, args.new = f"{args.repo}@{args.base}", f"{args.repo}@{args.head}"
    if not args.old or not args.new:
        ap.error("нужно --repo или пара --old/--new")
    subdirs = args.subdir or [""]

    old, new = make_source(args.old), make_source(args.new)
    rows, stats = compare(old, new, subdirs, args.min_words, args.min_pct, args.warn_line_words, args.host)

    global _RUN_SITE
    _RUN_SITE = _run_site(args, old, new)
    entries, warns = load_ok(find_ok_files(args), () if args.ok_file else git_ok_texts(old, new))
    # файл исключений менялся между версиями? — напомнить, что запись должна быть по слову Олега
    ok_note = ""
    old_g = old.inner if isinstance(old, SubSource) else old
    new_g = new.inner if isinstance(new, SubSource) else new
    if isinstance(old_g, GitSource) and isinstance(new_g, GitSource) and old_g.repo == new_g.repo:
        def _entries(g):     # только записи (без шапки-комментариев): пустой файл → пустой файл не считается изменением
            t = _git(g.repo, "show", f"{g.sha}:{OK_FILE_REL}").stdout.decode("utf-8", "replace")
            return {x.strip() for x in t.splitlines() if x.strip() and not x.strip().startswith("#")}
        if _entries(old_g) != _entries(new_g):
            ok_note = f"в этом диапазоне менялся {OK_FILE_REL}: проверьте, что каждая запись — со словом Олега"
    allowed = apply_ok(rows, entries)

    bad = [r for r in rows if r["flagged"]]
    idx, idx_ok = [], []
    found = index_check(old, new, subdirs, args.host)
    hlp = help_allow(args)
    if hlp:
        found += help_reopen_check(old, new, subdirs, hlp[0], hlp[1], args.host)
    for p, hst, url, why in found:
        if hlp and why == HELP_WHY_CLOSED and url not in hlp[0]:     # чистка help: закрывать вне списка разрешено
            idx_ok.append((p, hst, url, why, HELP_CLEANUP_OK))
            continue
        keys = page_keys(p, hst, url)
        # 1.6: пропажу счётчика прощает только запись, где слово Олега — про счётчик (иначе, например, «да» на noindex страницы
        # навсегда прикрывало бы и пропажу Метрики/GA4 на ней)
        cnt = why.startswith(COUNTER_WHY)
        ok = next((f"{e[1]}: {e[3]}" for e in entries if e[0] in keys and (not cnt or COUNTER_OK.search(e[3]))), None)
        (idx_ok.append((p, hst, url, why, ok)) if ok else idx.append((p, hst, url, why)))
    ast, ast_ok = [], []
    ast_all, ast_notes = assets_check(old, new, subdirs, args.host)
    for p, hst, url, why, kind in ast_all:
        keys = page_keys(p, hst, url)
        ok = next((f"{e[1]}: {e[3]}" for e in entries if e[0] in keys), None)
        (ast_ok.append((p, hst, url, why, kind, ok)) if ok else ast.append((p, hst, url, why, kind)))
    ico, ico_ok = [], []
    for p, hst, url, why in icon_check(old, new, subdirs, args.host):
        keys = page_keys(p, hst, url)
        ok = next((f"{e[1]}: {e[3]}" for e in entries if e[0] in keys), None)
        (ico_ok.append((p, hst, url, why, ok)) if ok else ico.append((p, hst, url, why)))
    ttl, ttl_ok = [], []
    for p, hst, url, why in title_check(old, new, subdirs, args.host):
        keys = page_keys(p, hst, url)
        ok = next((f"{e[1]}: {e[3]}" for e in entries if e[0] in keys), None)
        (ttl_ok.append((p, hst, url, why, ok)) if ok else ttl.append((p, hst, url, why)))
    tpl, tpl_long = tpl_check(old, new, subdirs, args.host)     # исключения Олега на потери шаблон не прощают — только TPL_KNOWN
    mnu, mnu_ok = [], []
    mnu_all, mnu_note, mnu_n = menu_check(old, new, subdirs, args.host)
    for p, hst, url, why in mnu_all:
        keys = page_keys(p, hst, url)
        ok = next((f"{e[1]}: {e[3]}" for e in entries if e[0] in keys), None)
        (mnu_ok.append((p, hst, url, why, ok)) if ok else mnu.append((p, hst, url, why)))
    flt, flt_ok = [], []
    flt_all, flt_note, flt_n = float_check(old, new, subdirs, args.host)
    for p, hst, url, why in flt_all:
        keys = page_keys(p, hst, url)
        ok = next((f"{e[1]}: {e[3]}" for e in entries if e[0] in keys), None)
        (flt_ok.append((p, hst, url, why, ok)) if ok else flt.append((p, hst, url, why)))
    orp, orp_ok = [], []
    orp_red, orp_long = orphan_check(old, new, subdirs, args.host)
    for p, hst, url, why in orp_red:
        keys = page_keys(p, hst, url)
        ok = next((f"{e[1]}: {e[3]}" for e in entries if e[0] in keys), None)
        (orp_ok.append((p, hst, url, why, ok)) if ok else orp.append((p, hst, url, why)))
    vrf, vrf_ok = [], []
    vrf_all, vrf_notes = verify_check(old, new, subdirs, args.host)
    for p, hst, url, why in vrf_all:
        keys = page_keys(p, hst, url)
        ok = next((f"{e[1]}: {e[3]}" for e in entries if e[0] in keys), None)
        (vrf_ok.append((p, hst, url, why, ok)) if ok else vrf.append((p, hst, url, why)))
    rch, rch_ok = [], []
    rch_red, rch_long, rch_notes = reach_check(old, new, subdirs, args.host)
    for p, hst, url, why in rch_red:
        keys = page_keys(p, hst, url)
        ok = next((f"{e[1]}: {e[3]}" for e in entries if e[0] in keys), None)
        (rch_ok.append((p, hst, url, why, ok)) if ok else rch.append((p, hst, url, why)))
    nwi_res = newidx_check(old, new, subdirs, args.host)
    dup_red, dup_yellow, dup_notes = dup_check(old, new, subdirs, args.host)
    dup, dup_ok = [], []
    for p, hst, url, why in dup_red:
        keys = page_keys(p, hst, url)
        ok = next((f"{e[1]}: {e[3]}" for e in entries if e[0] in keys), None)
        (dup_ok.append((p, hst, url, why, ok)) if ok else dup.append((p, hst, url, why)))
    rdy_rows = ready_check(old, new, subdirs, args.host, nwi_res)
    rdy_ok = ready_apply_ok(rdy_rows, entries)
    rdy = [r for r in rdy_rows if r["why"]]
    std_res = std_check(old, new, subdirs, args.host, _repo_name(args))
    std_ok = std_apply_ok(std_res, entries)
    std = std_res["red"]
    phn_res = phone_check(old, new, subdirs, args.host, _repo_name(args))
    phn_ok = phone_apply_ok(phn_res, entries)
    phn = phn_res["red"]
    anc_res = anchor_check(old, new, subdirs, args.host)
    anc_pref = norm_key(ANCHOR_PREFIX)
    anc_ok, keep = [], []
    for p, hst, url, why in anc_res["red"]:
        keys = page_keys(p, hst, url)
        ok = next((f"{e[1]}: {e[3]}" for e in entries if e[0].startswith(anc_pref) and e[0][len(anc_pref):].strip("/ ") in keys), None)
        (anc_ok.append((p, hst, url, why, ok)) if ok else keep.append((p, hst, url, why)))
    anc_res["red"] = keep
    anc = anc_res["red"]
    nwi_plan, nwi_notes, nwi_ladder = newidx_plan(nwi_res, args, entries, old, new, subdirs)
    nwi_text, nwi = render_newidx(nwi_res, nwi_plan, entries, nwi_notes, nwi_ladder)
    sub_bad = subdir_check(new, subdirs)
    text = (render_subdirs(sub_bad) + render(rows, stats, args, allowed, warns, ok_note, old, new) + nwi_text + render_index(idx, idx_ok)
            + render_assets(ast, ast_ok, ast_notes) + render_icons(ico, ico_ok) + render_titles(ttl, ttl_ok)
            + render_orphans(orp, orp_ok, orp_long) + render_tpl(tpl, tpl_long) + render_menu(mnu, mnu_ok, mnu_note, mnu_n)
            + render_float(flt, flt_ok, flt_note, flt_n) + render_dups(dup, dup_ok, dup_yellow, dup_notes)
            + render_ready(rdy_rows, rdy_ok) + render_verify(vrf, vrf_ok, vrf_notes) + render_reach(rch, rch_ok, rch_long, rch_notes)
            + render_std(std_res, std_ok) + render_phones(phn_res, phn_ok) + render_anchors(anc_res, anc_ok))
    print(text)
    if args.md:
        for ml in (args.md_max_lines, 4, 2, 0):      # у GitHub лимит ~65 тыс. знаков на issue: уменьшаем подробности, список страниц остаётся
            args.md_max_lines = min(args.md_max_lines, ml)
            md = (render_subdirs(sub_bad, md=True) + render(rows, stats, args, allowed, warns, ok_note, old, new, md=True)
                  + render_newidx(nwi_res, nwi_plan, entries, nwi_notes, nwi_ladder, md=True)[0]
                  + render_index(idx, idx_ok, md=True)
                  + render_assets(ast if ml > 2 else ast[:40], ast_ok, ast_notes, md=True)
                  + render_icons(ico if ml > 2 else ico[:40], ico_ok, md=True)
                  + render_titles(ttl if ml > 2 else ttl[:40], ttl_ok, md=True)
                  + render_orphans(orp if ml > 2 else orp[:40], orp_ok, orp_long if ml > 2 else orp_long[:20], md=True)
                  + render_tpl(tpl if ml > 2 else tpl[:40], tpl_long if ml > 2 else tpl_long[:20], md=True)
                  + render_menu(mnu, mnu_ok, mnu_note, mnu_n, md=True)
                  + render_float(flt, flt_ok, flt_note, flt_n, md=True)
                  + render_dups(dup if ml > 2 else dup[:40], dup_ok, dup_yellow, dup_notes, md=True)
                  + render_ready(rdy_rows, rdy_ok, md=True)
                  + render_verify(vrf, vrf_ok, vrf_notes, md=True)
                  + render_reach(rch if ml > 2 else rch[:40], rch_ok, rch_long if ml > 2 else rch_long[:20], rch_notes, md=True)
                  + render_std(std_res, std_ok, md=True)
                  + render_phones(phn_res, phn_ok, md=True)
                  + render_anchors(anc_res, anc_ok, md=True))
            if len(md) <= 55000:
                break
        if len(md) > 60000:
            md = md[:60000] + "\n\n… (отчёт обрезан, полный — в логе запуска Action)"
        with open(args.md, "w", encoding="utf-8") as fh:
            fh.write(md + "\n")
    return 1 if (bad or idx or ast or ico or ttl or orp or tpl or mnu or flt or nwi or dup or rdy or vrf or rch or std or phn or anc or sub_bad) else 0


def guard(repo, new_dir, subdir, host="", ref=None):
    """Для публикаторов (sites_publish, pdd_publish, publish_web…): сравнить СВЕЖУЮ сборку new_dir с БОЕВЫМ коммитом клона repo
    (origin/main после fetch, иначе HEAD) по подпапке subdir репо и при потере текста остановить публикацию: sys.exit(текст).
    Вызывать ДО записи сборки в клон/коммита. Исключения — docs/text-loss-ok.txt в клоне, только по слову Олега."""
    if ref is None:       # по умолчанию — боевой коммит: origin/main после fetch (нет сети или ветки — HEAD)
        _git(repo, "fetch", "-q", "origin", "main")
        ref = "origin/main" if _git(repo, "rev-parse", "--verify", "-q", "origin/main^{commit}").returncode == 0 else "HEAD"
    # ref="HEAD" — для публикаторов, что правят рабочее дерево клона поверх HEAD (publish_web): иначе отставший клон даёт ложные «исчезла»
    argv = ["--old", f"{repo}@{ref}::{subdir}", "--new", new_dir]
    if host:
        argv += ["--host", host]
    rc = main(argv)
    if rc:
        sys.exit(f"СТОП: гейт потерь текста / индексации / картинок, ссылок, переходов (код {rc}) — публикацию не продолжаю, ничего не коммитить. "
                 "Список выше: вернуть смысл или показать Олегу («Главную»). Код 2 — сбой самой проверки.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception as e:      # сбой инструмента — НЕ «потеря текста»: код 2, чтобы их не путать
        import traceback
        traceback.print_exc()
        print(f"ОШИБКА инструмента ({type(e).__name__}: {e}) — проверка не выполнена (код 2).", file=sys.stderr)
        sys.exit(2)
