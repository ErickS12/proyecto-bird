# 09 · Página web (Gradio)

**Responsable:** B · **Estado:** por empezar · **Fechas:** 5–6 dic

## Qué hace
Une todo en una página: subes o grabas un canto y ves el resultado.

## Qué queremos lograr
- `gr.Audio` para subir o grabar.
- Resultado: especie y % del kNN, y la bandera "kNN y clasificador coinciden / no coinciden" (la fusión no va en la página).
- `gr.Gallery` con las fotos (módulo 08) y sus créditos.
- Lista de cantos de evidencia para escuchar, con autor.
- Si no es un ave: "se parece a: perro".
- Botones "se parece / no se parece" (módulo 07), si da tiempo.

**Listo cuando:** corre en local con `python app.py` y funciona con un audio grabado en el celular.

## Cómo
- `app.py` solo llama a las funciones de `src/`; nada de lógica nueva aquí.
- Cargar los índices y el modelo **una vez** al iniciar, no en cada consulta.
- Demo: Gradio corriendo local en la laptop + video grabado de respaldo. Hugging Face queda fuera.

## Decisiones
- Gradio porque ya trae componentes de audio y galería.

## Limitaciones
- Grabar desde el navegador del celular pide permiso del micrófono y depende del navegador.
- **Plan B:** si falla la laptop, el video grabado.

## Pendientes
- [ ] Grabar el video de respaldo.
