# Fontes, licenças e localidades

Consulta de geocoding executada em 13/11/2026. Coordenadas e timezone retornaram da API, filtrada por país BR; IDs são GeoNames/Open-Meteo.

| ID | Localidade | Latitude | Longitude | Fuso | ID geocoding |
|---|---|---:|---:|---|---:|
| br-sp-sao-paulo | São Paulo/SP | -23.5475 | -46.63611 | America/Sao_Paulo | 3448439 |
| br-pe-recife | Recife/PE | -8.05389 | -34.88111 | America/Recife | 3390760 |
| br-am-manaus | Manaus/AM | -3.10194 | -60.025 | America/Manaus | 3663517 |

Fonte de coordenadas: [Open-Meteo Geocoding API](https://open-meteo.com/en/docs/geocoding-api), endpoint `https://geocoding-api.open-meteo.com/v1/search`, com consulta por nome, `countryCode=BR`, `count=1`, `language=pt`. Coordenadas representam o ponto de geocoding da localidade, não uma estação meteorológica.

Histórico climático: [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api), `https://archive-api.open-meteo.com/v1/archive`. A documentação informa produtos de reanálise/modelos com diferentes grades e períodos. Nunca rotular esses dados como observação direta em estação. O payload pode incluir metadados de modelo; se não vierem, `model` permanece `unspecified` até a camada de parsing determinar origem.

Termos consultados em 02/12/2026: [Open-Meteo Terms](https://open-meteo.com/en/terms). A página oficial confirma que o serviço gratuito é para uso não comercial e que os dados da API são licenciados em CC BY 4.0; também publica limites de chamadas e reserva o direito de atualizar os termos. Conferir a página novamente antes de qualquer redistribuição ou uso fora do estudo local. O responsável decidiu manter o código sem licença por enquanto. A licença dos dados se aplica separadamente. INMET fica fora da Fase 1.

O backfill histórico de 30 dias foi executado para as três localidades em F2-06. Os payloads, manifestos e relatórios detalhados ficam em diretórios locais ignorados pelo Git; o resumo rastreável está em [evidência F5-05](evidence-f5-05.md). As fixtures versionadas em `data/fixtures` são sintéticas e não representam medições.
