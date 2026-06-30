# Fase 6 - Implementacion MongoDB

Esta carpeta contiene los anexos tecnicos para la Fase 6 del proyecto StreamFlow.

## Archivos incluidos

- `01_exportar_json_desde_sqlserver.sql`: script SQL Server para generar archivos JSON o resultados JSON desde la base relacional `Spotify`.
- `streamflow_mongodb_playground.js`: script para MongoDB Playground / mongosh con creacion de base, colecciones, validaciones, inserts, CRUD, indices y consultas avanzadas.
- `json/*.json`: datos iniciales formateados para evidenciar la migracion hacia MongoDB.
- `informe_evidencias_fase6.md`: guia de evidencias, conclusiones y anexos para completar el documento Word.

## Orden recomendado de ejecucion

1. Ejecutar `01_exportar_json_desde_sqlserver.sql` en SQL Server Management Studio o Azure Data Studio.
2. Guardar los resultados JSON generados o comparar con los archivos de `json/`.
3. Abrir `streamflow_mongodb_playground.js` en MongoDB for VS Code o ejecutarlo con `mongosh`.
4. Capturar evidencias de:
   - creacion de la base `streamflow_nosql`;
   - colecciones creadas;
   - documentos insertados;
   - operaciones CRUD;
   - consultas `find`;
   - consultas con `$lookup`;
   - indices y consulta con `explain`.

## Base de datos MongoDB

Nombre propuesto: `streamflow_nosql`.

Colecciones principales:

- `usuarios`
- `disqueras`
- `artistas`
- `albumes`
- `canciones`
- `generos`
- `suscripciones`
- `playlists`
- `pagos`
- `reproducciones`
- `regalias`
- `notificaciones`

