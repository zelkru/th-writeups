# Archivo Equivocado

**Category:** Forensics  
**Points:** 50  
**Difficulty:** very easy  
**Date solved:** 2026-12-06  
**Connection:** Static files only  

## Challenge statement

An employee of PixelWorks left the company last week. Before leaving, he saved a file in the Case 0455 investigation folder and, for some reason, renamed it. Word refuses to open `informe_final.doc`, claiming the document is damaged. Find out what the file really is and read its contents by trusting its actual bytes, not its name.

## Status

Solved. Full technical write-up below.

## Analysis

Checking the file's magic bytes instead of trusting its `.doc` extension shows it
starts with the PNG signature (`89 50 4E 47 0D 0A 1A 0A`), not the OLE/Compound File
signature Word expects. Word's "damaged document" error is simply a mismatch between
the real file type and the name given to it.

## Exploitation

```bash
file informe_final.doc
# informe_final.doc: PNG image data, 800 x 500, 8-bit/color RGB, non-interlaced
cp informe_final.doc informe_final.png
```

Opening the renamed file as an image shows a PixelWorks internal memo with the
credential transcribed in plain text.

## Flag

```
TH{la_extension_no_define_al_archivo_45}
```
