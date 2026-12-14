# Cap. 14 · La tarjeta madre — verificación (regla de exactitud)

| Código | Afirmación | Estado | Respaldo |
|---|---|---|---|
| M1 | La tarjeta madre conecta procesador, RAM, almacenamiento y demás; el chipset hace de intermediario entre el CPU y el resto (USB, SATA, PCIe). | HECHO | CGDirector "What Are Motherboards Made Of"; Tom's Hardware "Modern motherboard features explained". |
| M2 | La placa es fibra de vidrio con capas de cobre grabadas (pistas); hay placas de varias capas (ej. 6 capas). | HECHO | CGDirector (fibra de vidrio + cobre, ejemplo de 6 capas). |
| M3 | Los VRM regulan la energía del CPU y la RAM, bajando los 12 V de la fuente; el núcleo del CPU trabaja a cerca de 1 V (aprox. 1–1,4 V). | HECHO | CGDirector (VRM); voltaje de núcleo de CPUs de escritorio actuales ~1–1,4 V. Se dice "cerca de un voltio". |
| M4 | La pila CMOS (CR2032) alimenta el reloj (RTC) y, en muchas placas, la memoria de los ajustes; las placas nuevas pasan a NVRAM. | HECHO | CGDirector ("newer boards are moving toward NVRAM"). Por eso se dice "en muchos PC". |
| M5 | El chip de la BIOS/UEFI es el firmware que arranca primero, revisa el hardware (POST) y entrega el arranque al sistema. | HECHO | CGDirector; conocimiento general (POST). |
| M6 | (v2) Las pistas de cobre más finas son más delgadas que un pelo (~0,1 mm o menos frente a ~0,07 mm de un pelo; las finas de placas actuales rondan 0,1 mm o menos). | HECHO con matiz | Se dice "algunos más delgados que un pelo". |
| M7 | (v2) Los VRM usan bobinas (chokes/inductores), transistores MOSFET y condensadores para bajar y alisar el voltaje. | HECHO | Tom's Hardware (VRM); callback a caps. 5 y 8. |
| M8 | (v2) Si el POST encuentra un fallo, la placa avisa con pitidos (códigos de bip); un bip corto suele significar que todo pasó. | HECHO | Conocimiento general de BIOS/POST; varía por fabricante ("suele"). |
| M9 | (v2) Reto: sin pila y desconectado, lo primero que se pierde es la hora (RTC); en placas con NVRAM los ajustes pueden quedar. | HECHO | CGDirector (pila CMOS → RTC). |
