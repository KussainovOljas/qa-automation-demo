# qa-automation-demo

[![tests](https://github.com/KussainovOljas/qa-automation-demo/actions/workflows/tests.yml/badge.svg)](https://github.com/KussainovOljas/qa-automation-demo/actions/workflows/tests.yml)
![python](https://img.shields.io/badge/python-3.12-blue)

API and UI test automation demo: pytest, httpx, Playwright, Allure, GitHub Actions.

**[Живой Allure-отчёт](https://kussainovoljas.github.io/qa-automation-demo/)** обновляется после каждого полного прогона.

Учебный проект по автоматизации тестирования на Python. Тесты работают только против публичных учебных сервисов.

## Что здесь проверяется

| Слой | Цель | Что показывает |
|---|---|---|
| API | [restful-booker](https://restful-booker.herokuapp.com) | CRUD, авторизация по токену, контракт ответов (pydantic), негативные сценарии, граничные значения |
| API | jsonplaceholder | простые проверки: коды, поля, `parametrize` |
| UI | [saucedemo.com](https://www.saucedemo.com) | Page Object, вход и ошибки входа, корзина, оформление заказа, валидация формы |
| UI | playwright.dev | локаторы по роли, автоожидания |
| SOAP | публичный калькулятор | XML через httpx, разбор `Fault` |

Отчёты: Allure (шаги, фичи, вложения). CI: GitHub Actions.

## Быстрый старт

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest tests/api -m smoke
```

Полный прогон (нужен браузер Playwright):

```bash
playwright install chromium
pytest --alluredir=allure-results
allure serve allure-results   # нужен Allure CLI
```

Наборы тестов:

| Команда | Что запускает |
|---|---|
| `pytest -m smoke` | быстрые проверки основных сценариев |
| `pytest -m regression` | расширенный набор (контракт, авторизация, негативные) |
| `pytest tests/api` | только API, браузер не нужен |
| `pytest tests/ui` | только UI |

## Структура

```
src/
  api_client.py              # BookingClient: все запросы к API в одном месте
  models.py                  # pydantic-схемы ответов (строгие типы)
  pages/                     # Page Object: login, inventory, cart, checkout
conftest.py                  # фикстуры: client (с токеном), created_booking (с очисткой)
tests/
  api/
    test_booking_crud.py     # CRUD бронирований
    test_booking_schema.py   # контракт ответов
    test_booking_auth.py     # вход, отказы без токена и с поддельным токеном
    test_booking_negative.py # невалидный ввод, граничные значения
    test_posts.py            # простые проверки: jsonplaceholder
  ui/
    conftest.py              # фикстуры страниц, base_url
    test_saucedemo.py        # магазин: вход, корзина, оформление
    test_playwright_ui.py    # простые проверки playwright.dev
  soap/test_soap.py          # SOAP: httpx + XML
.github/workflows/tests.yml  # smoke, полный прогон, публикация отчёта
```

## Принятые решения

- **Отдельный слой клиента.** Тесты не вызывают `httpx` напрямую: адреса, заголовки, таймауты и логирование живут в `BookingClient`. Смена окружения или заголовка правится в одном месте.
- **Чистка данных через фикстуру.** `created_booking` создаёт запись и удаляет её после теста через `yield`, даже если тест упал. Тесты не зависят друг от друга и не засоряют сервис.
- **Контракт через pydantic.** Строгие типы и запрет лишних полей: если сервер вернёт число строкой или потеряет поле, тест укажет, какое именно.
- **Известные дефекты сервиса отмечены `xfail(strict=True)`.** restful-booker отвечает 500 на невалидный ввод и 200 на неверный логин. Тест не прячет это и не краснеет зря: он сообщит, когда сервис исправят.
- **Без `sleep`.** В UI используются автоожидания Playwright (`expect`), в API ожидания не нужны.
- **Smoke отдельно от полного прогона.** На pull request идёт быстрый smoke по API. Полный прогон идёт на `main`, раз в сутки и вручную. Так обратная связь по изменению быстрая, а нестабильные публичные сайты не блокируют каждый коммит.

## CI

GitHub Actions (`.github/workflows/tests.yml`):

1. **smoke:** на каждый push и pull request.
2. **full:** на `main`, по расписанию (03:00 UTC) и вручную. При падении UI-тестов сохраняется Playwright trace.
3. **report:** собирает Allure-отчёт и публикует его на GitHub Pages, даже если часть тестов упала.

## Ограничения

Тесты зависят от публичных сайтов, поэтому при их недоступности могут падать не из-за ошибки в тестах. Данные для входа в saucedemo.com публичные: они опубликованы на странице самого сайта для учебных целей.
