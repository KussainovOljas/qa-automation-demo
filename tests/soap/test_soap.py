"""SOAP-тесты на публичном сервисе-калькуляторе (httpx + XML).

Что показывают:
- SOAP это XML внутри HTTP POST: Envelope -> Body, действие задаётся заголовком SOAPAction;
- успешный ответ содержит <...Result>, ошибка приходит как <soap:Fault>;
- ответ разбирается через XML-парсер, а не поиском подстроки.
"""
import xml.etree.ElementTree as ET

import allure
import httpx
import pytest

URL = "http://www.dneonline.com/calculator.asmx"
NS = {"soap": "http://schemas.xmlsoap.org/soap/envelope/", "t": "http://tempuri.org/"}

ENVELOPE = (
    '<?xml version="1.0" encoding="utf-8"?>'
    '<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/" '
    'xmlns:tem="http://tempuri.org/"><soap:Body>'
    "<tem:{op}><tem:intA>{a}</tem:intA><tem:intB>{b}</tem:intB></tem:{op}>"
    "</soap:Body></soap:Envelope>"
)


def call(op: str, a: int, b: int, attempts: int = 3) -> httpx.Response:
    """POST SOAP-запроса с повторами: публичный сервис иногда отвечает медленно.

    Если сервис так и не ответил (таймаут/обрыв соединения), тест пропускается,
    а не падает: это недоступность внешнего сайта, а не дефект проверяемого кода.
    Ответы с ошибками (HTTP 500 + Fault) повторами не маскируются.
    """
    last_error = None
    for _ in range(attempts):
        try:
            return httpx.post(
                URL,
                content=ENVELOPE.format(op=op, a=a, b=b),
                headers={
                    "Content-Type": "text/xml; charset=utf-8",
                    "SOAPAction": f'"http://tempuri.org/{op}"',
                },
                timeout=httpx.Timeout(30, connect=15),
            )
        except (httpx.TimeoutException, httpx.TransportError) as exc:
            last_error = exc
    pytest.skip(f"SOAP-сервис недоступен после {attempts} попыток: {last_error!r}")


@allure.feature("SOAP")
@pytest.mark.parametrize(
    "op, a, b, expected",
    [("Add", 2, 3, 5), ("Subtract", 10, 4, 6), ("Multiply", 6, 7, 42), ("Divide", 8, 2, 4)],
)
def test_calculator_operations(op, a, b, expected):
    response = call(op, a, b)

    assert response.status_code == 200
    result = ET.fromstring(response.text).find(f".//t:{op}Result", NS)
    assert result is not None
    assert int(result.text) == expected


@allure.feature("SOAP")
def test_divide_by_zero_returns_fault():
    response = call("Divide", 5, 0)

    # SOAP 1.1: ошибка приходит как HTTP 500 с телом <soap:Fault>
    assert response.status_code == 500
    fault = ET.fromstring(response.text).find(".//soap:Fault", NS)
    assert fault is not None
    assert fault.find("faultcode").text == "soap:Server"
