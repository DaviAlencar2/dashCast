# Dependências de navegador

Arquivos servidos localmente para que a demonstração não dependa de uma CDN.

| Arquivo | Versão | Origem |
| --- | --- | --- |
| `htmx-2.0.11.min.js` | HTMX 2.0.11 | https://cdn.jsdelivr.net/npm/htmx.org@2.0.11/dist/htmx.min.js |
| `htmx-ext-sse-2.2.4.js` | Extensão SSE 2.2.4 | https://cdn.jsdelivr.net/npm/htmx-ext-sse@2.2.4 |

As licenças dos pacotes acompanham as cópias em `LICENSE-htmx` e
`LICENSE-htmx-ext-sse`. O núcleo é carregado antes da extensão, conforme a
[documentação SSE do HTMX](https://htmx.org/extensions/sse/).
