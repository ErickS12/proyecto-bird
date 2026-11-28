# 01 · Datos

**Responsable:** A (cantos) · B (fotos y ESC-50) · **Estado:** por empezar · **Fechas:** 27–29 nov

## Qué hace
Reúne todo lo que usan los demás módulos: cantos de las 12 especies, sonidos que no son aves y fotos. Además decide qué grabaciones van a colección, validación y prueba.

## Qué queremos lograr
- Al menos **30 grabaciones por especie**, de preferencia hechas en México.
- Al menos **20 fotos CC por especie**, de México y con grado investigación.
- ESC-50 sin las clases que sí son aves: `chirping_birds`, `crow`, `rooster`, `hen`.
- `metadatos.csv` completo, con autor y licencia de cada archivo (la página los tiene que citar).
- Separación **60 / 20 / 20 por grabación**.

**Listo cuando:** cualquiera de los dos puede correr `src/datos.py` y obtener los mismos archivos y la misma separación (fijar la semilla aleatoria).

## Entradas y salidas
- **Entra:** API de xeno-canto, iNatSounds, API de iNaturalist, ESC-50 (ya lo tenemos de la práctica).
- **Sale:** `datos/audio/`, `datos/fotos/`, `datos/metadatos.csv`, `datos/fotos.csv`.

## Cómo
1. Contar cuántas grabaciones hay por especie (Fase 0) y cerrar la lista.
2. Descargar cantos con calidad A o B en xeno-canto, priorizando `cnt:Mexico`.
3. Descargar fotos con la API de iNaturalist: `place` = México, `quality_grade=research`, licencias CC.
4. Copiar ESC-50 sin las clases de aves.
5. Asignar la partición por grabación, estratificada por especie.

## Decisiones
- Separar **por grabación**, no por ventana: si dos ventanas de la misma grabación quedan una en colección y otra en prueba, el kNN "hace trampa".
- Fijar la semilla para que la separación no cambie entre computadoras.

## Limitaciones
- Algunas especies tienen pocas grabaciones mexicanas; puede que haya que usar grabaciones de EE. UU. o Centroamérica, con otro "dialecto".
- Muchas grabaciones de xeno-canto tienen licencia **NC** (sin uso comercial): bien para clase, no para un producto.
- Las grabaciones de xeno-canto suelen ser más limpias que las de un celular.
- Ojo con el nombre: el mosquero cardenal de México ahora es ***Pyrocephalus obscurus***. *P. rubinus* es la especie de Sudamérica. Buscar con el nombre correcto o se descargan aves equivocadas.

## Pendientes
- [ ] ¿La API de xeno-canto pide llave?
- [ ] Conteo por especie → lista final.
- [ ] Decidir dónde guardamos los audios (no subirlos a GitHub; Drive compartido).
