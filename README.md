# Hassle Resource Packs

Публичные ресурс-паки для **Hassle Workshop** (`kind: "resource_pack"`).

## Структура репозитория

- В ветке `master` каждый ресурс-пак хранится в отдельной поддиректории (`workshop-style/`, ...).
- Для отправки версии на ревью в Hassle Workshop выделяется отдельная ветка, в корне которой лежат `plugin.json` и `assets/`:

```bash
git subtree split --prefix=workshop-style -b workshop-style/v1.0.0
git push -u origin workshop-style/v1.0.0
```

## Список паков

- `workshop-style/` (`sokolovds.workshop-style`) — **Workshop UI Pack**
- `heartbreak/` (`sokolovds.heartbreak`) — **HEARTBREAK UI Pack**
