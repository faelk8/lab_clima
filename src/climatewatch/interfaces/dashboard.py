"""Dashboard local, sem chamadas de rede, para explorar as tabelas Gold."""

from __future__ import annotations

import argparse
import html
import json
from collections import Counter
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from math import ceil
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from climatewatch.application.query_gold import QueryGold
from climatewatch.domain.thresholds import evaluate_precipitation_threshold
from climatewatch.infrastructure.gold_reader import GoldReader
from climatewatch.interfaces.dashboard_theme import FILTER_SCRIPT, STYLE

LOCATIONS_PATH = Path("config/locations.json")


def render_dashboard(
    rows: list[dict[str, Any]],
    locations: list[dict[str, Any]],
    selected_location: str,
    start: date | None,
    end: date | None,
    threshold_state: str | None = None,
    *,
    periods: dict[str, tuple[date, date]] | None = None,
    notice: str | None = None,
) -> str:
    """Renderiza o painel com os limites de data do catálogo Gold."""
    periods = periods if periods is not None else (
        {selected_location: (start, end)} if start is not None and end is not None else {}
    )
    options = []
    city = ""
    for item in locations:
        location_id = item["location_id"]
        label = html.escape(item["name"])
        selected = " selected" if location_id == selected_location else ""
        bounds = periods.get(location_id)
        attrs = f' data-first="{bounds[0]}" data-last="{bounds[1]}"' if bounds else ""
        if selected:
            city = label
        options.append(
            f'<option value="{html.escape(location_id)}"{attrs}{selected}>{label}</option>'
        )

    bounds = periods.get(selected_location)
    date_attrs = f'min="{bounds[0]}" max="{bounds[1]}" required' if bounds else "disabled"
    period_hint = (
        f"Dados disponíveis de {bounds[0]:%d/%m/%Y} a {bounds[1]:%d/%m/%Y}."
        if bounds else "Nenhuma data disponível para esta cidade."
    )
    feedback = f'<p role="status" class="notice">{html.escape(notice)}</p>' if notice else ""
    rain = [row["precipitation_mm"] for row in rows if row.get("precipitation_mm") is not None]
    temp = [row["temperature_avg_c"] for row in rows if row.get("temperature_avg_c") is not None]
    days_count = len({row["local_date"] for row in rows})
    metrics = (
        ("Dias com dados", str(days_count)),
        ("Maior chuva diária", _format(max(rain, default=None), "mm")),
        ("Maior média diária", _format(max(temp, default=None), "°C")),
    )
    cards = "".join(
        f'<section class="card metric"><h2 class="muted">{label}</h2>'
        f'<strong>{value}</strong></section>'
        for label, value in metrics
    )
    chart = _render_rain_chart(rows)
    map_markup = _render_location_map(locations, selected_location)
    table_rows = "".join(
        "<tr>"
        f"<td>{html.escape(str(row.get('local_date', '')))}</td>"
        f"<td>{_format(row.get('precipitation_mm'), 'mm')}</td>"
        f"<td>{_format(row.get('temperature_avg_c'), '°C')}</td>"
        f"<td>{int(row.get('observed_hours', 0))}/{int(row.get('expected_hours', 0))}</td>"
        "</tr>"
        for row in rows
    )
    details = f"""
<section class="card details" aria-labelledby="details-title">
<h2 id="details-title">Registros diários</h2>
<div class="table-scroll" tabindex="0" role="region" aria-label="Tabela de dados climáticos">
<table><thead><tr><th scope="col">Data local</th><th scope="col">Chuva</th>
<th scope="col">Temperatura média</th><th scope="col">Cobertura</th></tr></thead>
<tbody>{table_rows}</tbody></table></div></section>""" if rows else ""
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ClimateWatch | {city}</title><style>{STYLE}</style></head>
<body><header><div class="wrap hero"><div class="brand">CLIMATEWATCH</div>
<h1>Histórico climático</h1><p>Chuva, temperatura e cobertura em {city}.</p>
</div></header>
<main class="wrap"><section class="card" aria-labelledby="filters-title">
<h2 id="filters-title">Explore seus dados</h2>
<form class="filters" method="get">
<label>Cidade<select name="location">{"".join(options)}</select></label>
<label>Data inicial<input type="date" name="start" value="{start or ''}" {date_attrs}></label>
<label>Data final<input type="date" name="end" value="{end or ''}" {date_attrs}></label>
<button type="submit">Aplicar filtros</button></form>
<p class="hint" id="period-hint" aria-live="polite">{period_hint}</p>{feedback}</section>
<div class="metrics" aria-label="Resumo do período">{cards}</div>
<div class="panels"><section class="card" aria-labelledby="chart-title">
<h2 id="chart-title">Precipitação diária</h2>
<p class="muted">{city} · Milímetros por dia</p>{chart}</section>
<div class="side"><section class="card"><h2>Chuva em 24 horas</h2>
<p>{html.escape(threshold_state or 'Sem janela de 24 h disponível.')}</p>
<p class="muted">Limiar didático de 50 mm. Consulte a cobertura antes de interpretar.</p></section>
<section class="card"><h2>Localidades</h2>
<p class="muted">Mapa esquemático · alternativa offline</p>{map_markup}
<p class="muted">● vermelho: local selecionado</p></section></div></div>
{details}</main>
<footer class="wrap">Dados históricos modelados, agregados pelo dia civil da cidade.
Demonstração educacional sem valor de alerta oficial.
<a href="https://open-meteo.com/en/docs/geocoding-api">Localidades</a> ·
<a href="https://open-meteo.com/en/docs/historical-weather-api">Fonte climática</a></footer>
<script>{FILTER_SCRIPT}</script></body></html>"""


def _render_rain_chart(rows: list[dict[str, Any]]) -> str:
    """Desenha a série em escala diária, inclusive quando há dias sem registros."""
    if not rows:
        return '<p class="empty" role="status">Não há dados Gold para este local e período.</p>'
    days = [date.fromisoformat(str(row["local_date"])) for row in rows]
    values = [float(row["precipitation_mm"]) for row in rows if row["precipitation_mm"] is not None]
    if not values:
        return '<p class="empty" role="status">Precipitação indisponível neste período.</p>'
    first = min(days)
    span = (max(days) - first).days + 1
    step = max(1, ceil(max(values) / 4))
    ceiling = step * 4
    slot = 630 / span
    totals = Counter(days)
    seen: Counter[date] = Counter()
    parts = []
    for tick in range(5):
        y = 195 - tick * 40
        parts.append(
            f'<path class="grid" d="M54 {y}H684"/>'
            f'<text class="axis" x="48" y="{y + 4}" text-anchor="end">'
            f'{step * tick}</text>'
        )
    for offset in sorted({(span - 1) * tick // 4 for tick in range(5)}):
        day = first + timedelta(days=offset)
        x = 54 + (offset + 0.5) * slot
        parts.append(
            f'<text class="axis" x="{x:.2f}" y="220" text-anchor="middle">{day:%d/%m}</text>'
        )
    for day, row in zip(days, rows, strict=True):
        width = slot / totals[day]
        x = 54 + (day - first).days * slot + (seen[day] + 0.5) * width
        seen[day] += 1
        value = row["precipitation_mm"]
        if value is None:
            continue
        height = max(1, float(value) / ceiling * 160)
        bar_width = min(32, width * .8)
        parts.append(
            f'<rect x="{x - bar_width / 2:.3f}" y="{195 - height:.3f}" '
            f'width="{bar_width:.3f}" height="{height:.3f}" rx="1">'
            f'<title>{day:%d/%m/%Y}: {float(value):.1f} mm</title></rect>'
        )
    return ('<div class="chart-scroll" tabindex="0" role="region" aria-label="Área do gráfico">'
            '<svg class="chart" role="img" aria-label="Precipitação diária em milímetros" '
            'viewBox="0 0 720 230">' + "".join(parts) + "</svg></div>")


def _format(value: Any, unit: str) -> str:
    return "—" if value is None else f"{float(value):.1f} {unit}"


def _render_location_map(locations: list[dict[str, Any]], selected: str) -> str:
    """Renderiza pontos relativos às coordenadas do catálogo, sem mapa remoto."""
    if not locations or any(
        "latitude" not in item or "longitude" not in item for item in locations
    ):
        return "<p role=\"status\">Mapa indisponível: coordenadas locais ausentes.</p>"
    latitudes = [float(item["latitude"]) for item in locations]
    longitudes = [float(item["longitude"]) for item in locations]
    min_lat, max_lat = min(latitudes), max(latitudes)
    min_lon, max_lon = min(longitudes), max(longitudes)
    lat_span, lon_span = max(max_lat - min_lat, 0.1), max(max_lon - min_lon, 0.1)
    points = []
    for item in locations:
        x = 24 + (float(item["longitude"]) - min_lon) / lon_span * 192
        y = 30 + (max_lat - float(item["latitude"])) / lat_span * 115
        color = "#d1495b" if item["location_id"] == selected else "#2878b5"
        label = html.escape(item["name"])
        points.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="{color}">'
            f"<title>{label}</title></circle>"
            f"<text x=\"{x + 12:.1f}\" y=\"{y + 4:.1f}\">{label}</text>"
        )
    return ('<svg class="map" role="img" aria-label="Mapa esquemático de localidades verificadas" '
            'viewBox="0 0 310 175">' + "".join(points) + "</svg>")


def create_handler(
    query: QueryGold, locations: list[dict[str, Any]]
) -> type[BaseHTTPRequestHandler]:
    """Cria handler injetável para teste, sem disparar ingestão ou rede externa."""

    class DashboardHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path != "/":
                self.send_error(404)
                return
            params = parse_qs(parsed.query)
            periods = query.available_periods()
            default = next(
                (item["location_id"] for item in locations if item["location_id"] in periods),
                locations[0]["location_id"],
            )
            location = params.get("location", [default])[0]
            if location not in {item["location_id"] for item in locations}:
                self.send_error(400, "Localidade inválida")
                return
            bounds = periods.get(location)
            notice = None
            rows: list[dict[str, Any]] = []
            indicators: list[dict[str, Any]] = []
            start = end = None
            if bounds:
                first, last = bounds
                try:
                    start = date.fromisoformat(params.get("start", [str(first)])[0])
                    end = date.fromisoformat(params.get("end", [str(last)])[0])
                    if start > end:
                        raise ValueError("A data inicial deve preceder ou coincidir com a final.")
                except ValueError as exc:
                    self.send_error(400, str(exc))
                    return
                if end < first or start > last:
                    start, end = bounds
                    notice = "O período solicitado está fora dos dados. Escolha as datas e aplique."
                else:
                    start, end = max(start, first), min(end, last)
                    rows, truncated = query.daily_page(location, start, end)
                    if truncated:
                        notice = (
                            f"O gráfico, os cartões e a tabela exibem os primeiros "
                            f"{len(rows)} registros. Reduza o período para ver todos."
                        )
                    indicators = query.indicators(location, start, end, latest=True)
            if indicators:
                latest = max(indicators, key=lambda row: row["observed_at_utc"])
                result = evaluate_precipitation_threshold(
                    latest.get("precipitation_24h_mm"),
                    latest.get("precipitation_hours_24h", 0),
                    complete_window=bool(latest.get("complete_24h_window")),
                )
                value_text = (
                    "valor ausente"
                    if result.precipitation_mm is None
                    else f"{result.precipitation_mm:.1f} mm"
                )
                state = f"{result.state.value}: {value_text} ({result.coverage_hours}/24 horas)"
            else:
                state = None
            content = render_dashboard(
                rows, locations, location, start, end, state, periods=periods, notice=notice
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)

        def log_message(self, format_string: str, *args: object) -> None:
            return

    return DashboardHandler


def main() -> None:
    parser = argparse.ArgumentParser(description="Painel local de dados climáticos Gold")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=8765, type=int)
    args = parser.parse_args()
    locations_data = json.loads(LOCATIONS_PATH.read_text(encoding="utf-8"))
    locations = [
        {"location_id": item["location_id"], "name": item["name"],
         "latitude": item["latitude"], "longitude": item["longitude"]}
        for item in locations_data["locations"]
    ]
    from pyspark.sql import SparkSession

    spark = (
        SparkSession.builder.master("local[*]")
        .config("spark.sql.catalogImplementation", "hive")
        .config("spark.sql.warehouse.dir", "data/warehouse/f3/warehouse")
        .enableHiveSupport()
        .getOrCreate()
    )
    handler = create_handler(QueryGold(GoldReader(spark)), locations)
    server = ThreadingHTTPServer((args.host, args.port), handler)
    print(f"ClimateWatch disponível em http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        spark.stop()


if __name__ == "__main__":
    main()
