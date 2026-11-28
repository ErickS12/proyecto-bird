# 09 · Página web (Gradio)

**Responsable:** B · **Estado:** por empezar · **Fechas:** 5–6 dic

## Qué hace
Une todo en una página: subes o grabas un canto y ves el resultado.

## Qué queremos lograr
- `gr.Audio` para subir o grabar.
- Resultado: especie, % de confianza, "kNN y clasificador coinciden / no coinciden".
- `gr.Gallery` con las fotos (módulo 08) y sus créditos.
- Lista de cantos de evidencia para escuchar, con autor.
- Si no es un ave: "se parece a: perro".
- Botones "se parece / no se parece" (módulo 07), si da tiempo.

**Listo cuando:** corre en local con `python app.py` y funciona con un audio grabado en el celular.

## Cómo
- `app.py` solo llama a las funciones de `src/`; nada de lógica nueva aquí.
- Cargar los índices y el modelo **una vez** al iniciar, no en cada consulta.
- Publicar en Hugging Face Spaces (gratis).

## Decisiones
- Gradio porque ya trae componentes de audio y galería.

## Limitaciones
- En el plan gratis de Hugging Face no hay GPU y TensorFlow pesa; la primera consulta puede tardar.
- Grabar desde el navegador del celular pide permiso del micrófono y depende del navegador.
- **Plan B:** demo local + video grabado. Hugging Face es lo segundo que se recorta.

## Pendientes
- [ ] Probar que BirdNET corre dentro del Space.
- [ ] Grabar el video de respaldo.
