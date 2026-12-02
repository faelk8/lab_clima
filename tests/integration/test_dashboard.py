"""Smoke HTTP do dashboard com leitor Gold injetado e sem acesso à rede externa."""

from datetime import date
from http.server import ThreadingHTTPServer
from threading import Thread
from unittest.mock import Mock
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

from climatewatch.interfaces.dashboard import (
    _render_location_map,
    create_handler,
    render_dashboard,
)


def test_dashboard_displays_gold_sample_and_units() -> None:
    html = render_dashboard(
        [{"local_date": date(2024, 1, 1), "precipitation_mm": 2.5,
          "temperature_avg_c": 20.0, "observed_hours": 24, "expected_hours": 24}],
        [{"location_id": "sp", "name": "São Paulo"}],
        "sp", date(2024, 1, 1), date(2024, 1, 1),
    )

    assert "São Paulo" in html
    assert "2.5 mm" in html
    assert "20.0 °C" in html
    assert "24/24" in html
    assert "<svg" in html
    assert "vermelho: local selecionado" in html
    assert "alternativa offline" in html
    assert 'href="https://open-meteo.com/en/docs/geocoding-api"' in html


def test_dashboard_http_smoke_and_empty_period_message() -> None:
    query = Mock()
    query.available_periods.return_value = {}
    query.daily_page.return_value = ([], False)
    query.indicators.return_value = []
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0),
        create_handler(query, [{"location_id": "sp", "name": "São Paulo"}]),
    )
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with urlopen(f"http://127.0.0.1:{server.server_port}/?location=sp") as response:
            page = response.read().decode()
        assert "Não há dados Gold" in page
        assert 'name="start" value="" disabled' in page
        query.daily_page.assert_not_called()
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


def test_offline_map_uses_verified_coordinates_and_selected_marker() -> None:
    markup = _render_location_map(
        [
            {"location_id": "sp", "name": "São Paulo", "latitude": -23.5,
             "longitude": -46.6},
            {"location_id": "recife", "name": "Recife", "latitude": -8.0,
             "longitude": -34.9},
        ],
        "sp",
    )

    assert "Mapa esquemático" in markup
    assert "São Paulo" in markup and "Recife" in markup
    assert "#d1495b" in markup
    assert _render_location_map([], "sp") == (
        '<p role="status">Mapa indisponível: coordenadas locais ausentes.</p>'
    )


def test_dashboard_uses_dates_for_selected_city_and_handles_old_links() -> None:
    query = Mock()
    first, last = date(2026, 10, 1), date(2026, 10, 30)
    query.available_periods.return_value = {
        "sp": (first, last),
        "recife": (date(2026, 9, 2), date(2026, 9, 19)),
    }
    query.daily_page.return_value = ([], False)
    query.indicators.return_value = []
    locations = [{"location_id": "sp", "name": "São Paulo"},
                 {"location_id": "recife", "name": "Recife"}]
    with ThreadingHTTPServer(("127.0.0.1", 0), create_handler(query, locations)) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = f"http://127.0.0.1:{server.server_port}/"
        try:
            with urlopen(url) as response:
                page = response.read().decode()
            assert 'value="2026-10-01" min="2026-10-01" max="2026-10-30"' in page
            assert 'data-first="2026-09-02" data-last="2026-09-19"' in page
            query.daily_page.assert_called_once_with("sp", first, last)
            query.indicators.assert_called_once_with("sp", first, last, latest=True)
            query.daily_page.reset_mock()

            with urlopen(url + "?location=sp&start=2024-01-01&end=2024-01-31") as response:
                page = response.read().decode()
            assert "O período solicitado está fora dos dados" in page
            query.daily_page.assert_not_called()

            query.available_periods.reset_mock()
            with pytest.raises(HTTPError, match="404"):
                urlopen(url + "favicon.ico")
            query.available_periods.assert_not_called()

            query.daily_page.return_value = ([], True)
            with urlopen(url + "?location=recife&start=2026-09-01") as response:
                page = response.read().decode()
            assert 'value="2026-09-02" min="2026-09-02" max="2026-09-19"' in page
            assert "Reduza o período para ver todos" in page
            query.daily_page.assert_called_once_with("recife", date(2026, 9, 2), date(2026, 9, 19))
        finally:
            server.shutdown()
            thread.join()
