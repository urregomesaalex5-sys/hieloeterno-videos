# Cap. 16 · Rescatar datos de un celular dañado — verificación

| Código | Afirmación | Estado | Respaldo |
|---|---|---|---|
| R1 | Los datos viven en un chip de memoria flash (eMMC/UFS) soldado a la placa. | HECHO | Desert Data Recovery (UFS chip-off); cap. 6 de la serie. |
| R2 | En memorias sin cifrar (y algunos teléfonos viejos), el chip-off (desoldar y leer el chip) ha funcionado históricamente. | HECHO con matiz | Desert Data Recovery ("unencrypted flash … is the type chip-off has historically worked on"; la era FDE variaba). Se dice "celulares viejos". |
| R3 | Los Android actuales usan cifrado por archivos (FBE); las llaves las maneja el hardware seguro del procesador (TEE) y algunas dependen de la clave de bloqueo. Un volcado del chip da solo datos cifrados. | HECHO | Desert Data Recovery; Quarkslab "Android data encryption in depth"; Recon 2023 "Dissecting the Modern Android Data Encryption Scheme". |
| R4 | Lo que funciona es evaluar y reparar la placa original para que vuelva a arrancar y desbloquearla con la clave. | HECHO | Desert Data Recovery (board-level evaluation); Rossmann Group "How do I recover data from a dead Samsung phone". |
| R5 | En Android se puede usar un mouse por adaptador OTG si la pantalla no responde. | HECHO (general) | Soporte USB OTG de Android; depende del teléfono. Se dice "puedes". |
| R6 | Una microSD se puede leer en otro aparato si no estaba cifrada como almacenamiento interno. | HECHO con matiz | Se dice en general; nota en el comentario si hace falta. |
| R7 | (v2) El cifrado existe para que quien robe el chip no lea los datos; restablecer de fábrica destruye las llaves y los datos quedan irrecuperables. | HECHO | Quarkslab; Desert Data Recovery (un reset ya destruye las llaves). |
| R8 | (v2) No calentar ni congelar el celular en casa; dejarlo a un técnico. | Consejo prudente | Desert Data Recovery (evaluación de la placa antes de tocar nada). |
| R9 | (v2) Reto: tras un borrado de fábrica en un celular cifrado, el chip-off no recupera las fotos (respuesta: no). | HECHO | R3 + R7. |
