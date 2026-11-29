# 04 · Recuperación kNN y votación

**Responsable:** A · **Estado:** por empezar · **Fechas:** 30 nov – 2 dic · **Experimentos:** E1, E2

## Qué hace
Busca en la colección las **k ventanas más parecidas** al canto del usuario (similitud coseno) y **vota** por especie. Es la parte de RI y la que da la evidencia escuchable.

## Qué queremos lograr
- `buscar(q, k)` → vecinos con su similitud.
- `votar(vecinos)` → puntuación por especie entre 0 y 1.
- Un % de confianza fácil de explicar: "4 de los 5 más parecidos son mosquero cardenal → 80%".

**Listo cuando:** dada una grabación de prueba, devuelve especie, % y las grabaciones de evidencia con su autor.

## Entradas y salidas
- **Entra:** vectores de las ventanas del usuario + colección (`partición = coleccion`).
- **Sale:** vecinos (`id_ventana`, similitud) y votos por especie.

## Cómo
1. `NearestNeighbors(metric="cosine")` de sklearn sobre la colección.
2. Para cada ventana del usuario, sus k vecinos.
3. Juntar los votos de todas las ventanas con sonido y normalizar a 0–1.
4. Para la evidencia, mostrar las **grabaciones** más parecidas (no 5 ventanas de la misma grabación).

## Decisiones
- k se elige en validación (probar 3, 5, 10).
- Agregar una especie nueva es solo agregar sus vectores, sin reentrenar.

## Limitaciones
- **Desbalance:** una especie con muchas más grabaciones gana más votos. Si pasa, usar votos ponderados por similitud o limitar grabaciones por especie.
- Depende de que haya cantos muy parecidos en la colección; con pocas grabaciones falla más.
- Grabaciones del mismo autor y lugar se parecen entre sí por el micrófono y el ambiente, no solo por el ave.

## Pendientes
- [ ] Elegir k.
- [ ] Decidir votación simple o ponderada por similitud.
