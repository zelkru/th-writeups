# Respaldo Olvidado

**Category:** Web  
**Points:** 200  
**Difficulty:** medium  
**Date solved:** 2026-12-07  
**Connection:** http://chals.tropicalhunters.com:9014  

## Challenge statement

The Coopecerro Verde coffee cooperative runs a document repository for its members. For security, the server only serves Markdown and PDF files. Someone from Sales left a backup where it should not be. Find it and read it.

## Status

Solved. Full technical write-up below.

## Reconnaissance

The site is the public page of a fictional coffee cooperative. The server header
confirms a hand-written Python HTTP server, not a common framework:

```
Server: coopecerroverde-docs Python/3.12.15
```

Only `GET` is implemented; any other method (`HEAD`, `OPTIONS`, `TRACE`) returns the
generic 501 response of `http.server`, confirming a `BaseHTTPRequestHandler` subclass.

Two routes matter:

- `/static/<file>` serves `style.css` and `app.js`, with no extension restriction.
- `/ftp/<file>` serves the document repository, with the extension restriction described
  in the challenge statement.

Requesting `/ftp/` returns an index of exactly five files:

```
acta_asamblea_2025.md
aviso_legal.md
cupones_2025.md
manual_secado_guardiola.pdf
precios_cosecha_2025.md
```

`aviso_legal.md` confirms the stated rule: the server only serves documents in Markdown
(`.md`) and PDF (`.pdf`) format. `acta_asamblea_2025.md`, the minutes of a members'
meeting, gives the key hint: a Sales employee left a backup of last year's coupon file
on the server, containing the master coupon, and it was never deleted.

## Characterizing the filter

Requesting a disallowed extension returns 403; requesting an allowed extension with a
name that does not exist returns 404. This contrast is a clean oracle: it reveals
whether the extension passed the filter before the filesystem is touched.

```
GET /ftp/x.txt   -> 403 Access denied.
GET /ftp/x.md    -> 404 not found.
```

The following bypass attempts all failed, each falling back to 403, confirming the
check is strict:

| Technique | Example | Result |
|---|---|---|
| Uppercase extension | `x.MD`, `x.PDF` | 403 (case sensitive) |
| Double extension | `cupones_2025.md.bak` | 403 (only the final suffix matters) |
| Slash / traversal | `../etc/passwd.md`, `..%2f..%2f` | 403 (any `/` is rejected) |
| Double URL-encoded `../` | `%252e%252e%252f` | passes the filter, but is not decoded a second time, so it resolves to a literal, nonexistent filename (404) |
| Raw null byte | `x.md%00.txt` | 404 (not truncated) |

The conclusion: the filter requires that the decoded path literally end in `.md` or
`.pdf`, and rejects any `/` in the name. Brute-forcing file names (`cupones_2024.md`,
`respaldo_*`, `backup_*`, `ventas_*`, thousands of combinations in Spanish and English
from SecLists wordlists) also produced nothing: the real file was not in any generic
list.

## The vulnerability: double-encoded null byte

The extension check runs on the path after it has been decoded once by the HTTP
library. Opening the file, however, truncates the name at the first null byte, a
classic behavior of code that mixes Python strings with low-level filesystem calls.

The key is to chain two decoding steps:

1. `%2500` in the URL decodes once to `%00` (since `%25` becomes `%`). At that point the
   extension check sees the string `cupones_2024.md.bak%00.md`, which ends in `.md` and
   passes the filter.
2. When the file is opened on disk, that `%00` is interpreted as an actual null byte, and
   the operating system truncates the name there: the file that is actually opened is
   `cupones_2024.md.bak`.

Winning request:

```bash
curl -i --path-as-is \
  "http://chals.tropicalhunters.com:9014/ftp/cupones_2024.md.bak%2500.md"
```

```
HTTP/1.0 200 OK
Content-Type: text/plain; charset=utf-8
Content-Length: 281

# Cupones del comisariato 2024 (RESPALDO - NO PUBLICAR)

Generados por Ventas para la feria de la cosecha.

- CAFE-TARRAZU-15  (15 % en abono organico)
- DOTA-SECADOR-10  (10 % en repuestos)
- LEON-CORTES-20   (20 % en sacos de yute)
- MAESTRO: TH{cupon_maestro_de_la_cosecha_34}
```

The same request without the trick, `/ftp/cupones_2024.md.bak` (a real `.bak`
extension), returns 403, confirming that the bypass is specifically this double-decode
of the null byte, not a general relaxation of the filter.

## Flag

```
TH{cupon_maestro_de_la_cosecha_34}
```

## Root cause and mitigation

The server decides whether to serve a file (extension check) and how to open it
(filename resolution on disk) using two steps with different decoding and truncation
logic. That mismatch, a filename-interpretation TOCTOU related to classic null-byte
bypasses in PHP and C, lets a string pass the filter under one name and reach the disk
under another. None of this would have mattered if the Sales team had not left the
backup in the same publicly served directory in the first place.

Mitigations: decode the path exactly once, validate the extension on that final
result, and use that same string, unmodified, to resolve the file on disk; explicitly
reject any null byte in the decoded name before any other validation; resolve paths
with `os.path.realpath` and confirm the result stays inside the allowed directory as
defense in depth; and, as an operational rule, never leave backup or temporary files
inside a publicly served directory, regardless of extension.
