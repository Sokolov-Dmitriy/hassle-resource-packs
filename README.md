# Hassle Resource Packs

Публичные ресурс-паки для **Hassle Workshop** (`kind: "resource_pack"`).

## Структура репозитория

- В ветке `master` каждый ресурс-пак хранится в отдельной поддиректории (`workshop-style/`, ...).
- Для отправки версии на ревью в Hassle Workshop выделяется отдельная ветка, в корне которой лежат `config.json` и `assets/`:

```bash
git subtree split --prefix=heartbreak -b heartbreak/v0.2.0
git push -u origin heartbreak/v0.2.0
```

## Список паков

- `workshop-style/` (`sokolovds.workshop-style`) — **Workshop UI Pack**
- `heartbreak/` (`sokolovds.heartbreak`) — **HEARTBREAK UI Pack**
- `bmw-m/` (`sokolovds.bmw-m`) — **BMW M Performance UI Pack**
- `scripts/lint_theme_css.py` — линтер `theme.css` для проверки совместимости с Coherent Gameface, кодировки, палитры и визуальных антипаттернов.

## Проверка перед релизом

```powershell
# 1. Проверка CSS и совместимости с Coherent Gameface по всем пакам
python scripts/lint_theme_css.py --all

# 2. Валидация пака для Hassle Workshop CI (пример для bmw-m)
python ../reseller-workshop/workshop-ci/scripts/validate_resource_pack.py --repo bmw-m --expected-id sokolovds.bmw-m --expected-version 0.1.0
```

Пример публикации ветки пака для ревью (`bmw-m`):

```bash
git subtree split --prefix=bmw-m -b bmw-m/v0.1.0
git push -u origin bmw-m/v0.1.0
```
