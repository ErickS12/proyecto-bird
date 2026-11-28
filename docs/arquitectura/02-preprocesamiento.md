# 02 · Preprocesamiento

**Responsable:** A · **Estado:** por empezar · **Fechas:** 27–29 nov

## Qué hace
Corta cada audio en **ventanas de 3 s** y descarta las que no tienen sonido. Se usa igual para la colección y para el audio del usuario.

## Qué queremos lograr
- Una función `ventanas(audio, sr)` que reciba cualquier audio de 3 s o más y regrese solo las ventanas con sonido.
- Si el audio dura menos de 3 s o todas las ventanas son silencio, avisar: "vuelve a grabar".

**Listo cuando:** `datos/ventanas.csv` existe para toda la colección y la función da el mismo resultado con un audio de xeno-canto y con uno de celular.

## Entradas y salidas
- **Entra:** archivo de audio (mp3, wav o m4a).
- **Sale:** lista de ventanas + `datos/ventanas.csv` (`id_ventana, id_grabacion, inicio_s, rms, especie, particion`).

## Cómo
1. Cargar con `librosa.load` y **remuestrear a 48 kHz**, que es lo que espera BirdNET.
2. Cortar en ventanas de 3 s (sin traslape para empezar).
3. Calcular la energía con `librosa.feature.rms` y quedarse con las ventanas que pasen un umbral.

## Decisiones
- 3 s porque es lo que usan BirdNET y Merlin.
- El umbral de RMS se elige viendo unos cuantos audios, no con el conjunto de prueba.

## Limitaciones
- RMS mide **volumen**, no "canto": el viento, un coche o una voz fuerte también pasan el filtro. Esos casos los atrapa el rechazo del módulo 06.
- Un canto que cae justo en el corte entre dos ventanas queda partido.
- Un umbral fijo puede tirar cantos muy bajitos o lejanos.

## Pendientes
- [ ] Elegir el umbral de RMS.
- [ ] Decidir si probamos ventanas con traslape de 1.5 s (solo si sobra tiempo).
