# Hassle Resource Packs

Публичные ресурс-паки для **Hassle Workshop** (`kind: "resource_pack"`).

## Структура репозитория

- В ветке `master` каждый ресурс-пак хранится в отдельной поддиректории (`workshop-style/`, ...).
- Для отправки версии на ревью в Hassle Workshop выделяется отдельная ветка, в корне которой лежат `config.json` и `assets/`:

```bash
git subtree split --prefix=heartbreak -b heartbreak/v0.4.0
git push -u origin heartbreak/v0.4.0
```

## Список паков

- `workshop-style/` (`sokolovds.workshop-style`, `0.2.3`) — **Workshop UI Pack** (новый HUD, 8 тактических спидометров, колесо оружия)
- `heartbreak/` (`sokolovds.heartbreak`, `0.4.4`) — **HEARTBREAK UI Pack** (новый HUD, 8 уникальных артов на спидометры, колесо оружия)
- `bmw-m/` (`sokolovds.bmw-m`, `0.1.3`) — **BMW M Performance UI Pack**
- `yellow-black/` (`sokolovds.yellow-black`, `0.1.1`) — **Yellow Black UI Pack** (насыщенный чёрный фон, золотой акцент `#FED42B`, собственные 4K-фоны, хронограф-спидометры, HUD и перекомпонованные окна)
- `design-system/` — слоёный генератор тем (`python design-system/build_themes.py --all --check`)
- `scripts/lint_theme_css.py` — линтер `theme.css` для проверки совместимости с Coherent Gameface, кодировки, палитры и визуальных антипаттернов.

## Проверка перед релизом

```powershell
# 1. Проверка CSS и совместимости с Coherent Gameface по всем пакам
python scripts/lint_theme_css.py --all

# 2. Валидация пака для Hassle Workshop CI (пример для yellow-black)
python ../../workshop-ci/scripts/validate_resource_pack.py --repo yellow-black --expected-id sokolovds.yellow-black --expected-version 0.1.0
```

Пример публикации ветки пака для ревью (`yellow-black`):

```bash
git subtree split --prefix=yellow-black -b yellow-black/v0.1.0
git push -u origin yellow-black/v0.1.0
```
