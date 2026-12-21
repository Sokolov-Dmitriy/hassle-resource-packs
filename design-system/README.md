# Design System (`mods/hassle-resource-packs/design-system/`)

Слоёная система сборки тем для ресурс-паков Hassle Workshop (`workshop-style`, `bmw-m`, `heartbreak`, `yellow-black`).

Все исходники лежат вне папок сборок, поэтому `validate_resource_pack.py` видит только чистые `config.json` и `assets/theme.css`.

## Структура
- `tokens/<pack>.json` — дизайн-токены и характер конкретной сборки (цвета поверхностей, карточек «Вы», слотов, бейджей, 1 акцент, радиусы, стиль заголовка, флаги `{{#if ...}}`, EOL выхода).
- `layers/01-system-core.css.tmpl` — базовый системный слой (заголовки без заливки фоном, серверные диалоги `Window`, плашки читаемости HUD на дневном фоне).
- `layers/02-trade-and-market.css.tmpl` — торговый и рыночный слой (`Auction`, `Trade`, `TradeItems`, `Stall` / `StallManage` / `StallCard`).
- `layers/03-world-and-player.css.tmpl` — слой мира и игрока (`CarsShop` под флагом `cars_shop_custom`, `Fuel` электро, `InfoCard` / `Business` / `Appartament`, прозрачный `TuningMenu`, тихие слоты `InventoryNew`, `Authorization`, спокойный `PauseMenu` под флагом `pause_menu_unified`).
- `overrides/<pack>/base.css` — базовые стили конкретной сборки (legacy-секции экранов).
- `overrides/<pack>/hero.css` — *(опционально)* точечные переопределения для визитных Hero-экранов поверх системного слоя.
- `build_themes.py` — детерминированный генератор в `<pack>/assets/theme.css` (без `@import`, без CSS-переменных `--ws-`/`--hws-`, с точным сохранением LF/CRLF без BOM).

## Команды
```powershell
# Пересобрать все сборки
python design-system/build_themes.py --all

# Пересобрать и скопировать все сборки в Documents\Hassle Online\Workshop\dev-resource-packs\<id>\
python design-system/build_themes.py --all --deploy-dev

# Пересобрать одну сборку
python design-system/build_themes.py --pack heartbreak

# Проверить, что assets/theme.css совпадает с дизайн-системой
python design-system/build_themes.py --all --check

# Прогнать юнит-тесты генератора и нового правила линтера
python -m unittest discover -s design-system -v

# Проверить Gameface-ограничения и визуальную гигиену (включая filled-title-banner)
python scripts/lint_theme_css.py --all
```

## Как изменить стиль сразу во всех сборках
1. Правь нужный слой в `layers/*.css.tmpl` (или конкретный `tokens/<pack>.json`).
2. Запусти `python design-system/build_themes.py --all`.
3. Проверь `python scripts/lint_theme_css.py --all` и `validate_resource_pack.py`.
4. Прогони QA-стенд (`workshop-rp-bridge/start-qa.bat`).
