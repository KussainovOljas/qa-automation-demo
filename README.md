# qa-automation-demo

[![tests](https://github.com/KussainovOljas/qa-automation-demo/actions/workflows/tests.yml/badge.svg)](https://github.com/KussainovOljas/qa-automation-demo/actions/workflows/tests.yml)

Небольшой учебный проект по автоматизации тестирования на Python.

- **API-тесты:** pytest + httpx против публичного `jsonplaceholder.typicode.com` (коды ответов, поля ответа, негативные сценарии, parametrize).
- **UI-тесты:** Playwright (pytest-playwright) против `playwright.dev` (локаторы по роли, автоожидания, изоляция тестов).
- **Отчёты:** Allure (шаги, фичи).
- **CI:** GitHub Actions, запуск на каждый push и pull request, результаты Allure как артефакт.

## Запуск локально

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
pytest --alluredir=allure-results
```

Только API-тесты (без браузера):

```bash
pytest tests/test_api.py
```

Отчёт Allure (нужен установленный Allure CLI):

```bash
allure serve allure-results
```

## Структура

```
tests/
  test_api.py            # API: pytest + httpx
  test_playwright_ui.py  # UI: Playwright
.github/workflows/tests.yml
```

## Заметки

Тесты зависят от публичных сайтов, поэтому при их недоступности могут падать не из-за ошибки в тестах. В рабочих проектах используются собственные тестовые окружения.
