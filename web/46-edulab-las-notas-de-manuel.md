# EduLab - Las Notas de Manuel

**Category:** Web  
**Points:** 100  
**Difficulty:** easy  
**Date solved:** 2026-12-01  
**Connection:** http://chals.tropicalhunters.com:9015  

## Challenge statement

EduLab is AeroCampus's virtual campus. In the My Grades module, each student should only see their own grades, but the page looks up grades by numeric student id. Find another student's id (Manuel) and read the private remark on his Operational Security exam.

## Status

Solved. Full technical write-up below.

## Analysis

The My Grades page on AeroCampus fetches `/api/grades/{id}` with the student id taken
directly from the logged-in session's JWT, but the endpoint itself never checks that the
requested id matches the caller: any authenticated student can request any other
student's numeric id. This is a textbook IDOR (Insecure Direct Object Reference), since
ids are small sequential integers (`1001` for Ana, `1002` for Manuel, `1003` for Luis).

## Exploitation

Log in as the provided student account and simply request a neighboring id:

```bash
curl -s -b cookies.txt "http://chals.tropicalhunters.com:9015/api/grades/1002"
```

The response includes Manuel's private note on his Operational Security exam, which
contains the flag.

## Flag

```
TH{idor_n0tas_privadas_de_manuel}
```
