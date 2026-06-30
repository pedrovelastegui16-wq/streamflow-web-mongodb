# Informe de evidencias - Fase 6

## Implementacion del modelo NoSQL

Se creo la base de datos `streamflow_nosql` en MongoDB para representar el dominio de StreamFlow. El modelo conserva las entidades principales de SQL Server: usuarios, suscripciones, playlists, catalogo musical, pagos, reproducciones, regalias y notificaciones.

Evidencia sugerida: captura de MongoDB Compass o MongoDB Playground mostrando la base `streamflow_nosql` y sus colecciones.

## Script SQL de generacion JSON

Se desarrollo el script `mongo/01_exportar_json_desde_sqlserver.sql`, que utiliza `FOR JSON PATH` para exportar la informacion relacional desde SQL Server hacia documentos JSON.

Evidencia sugerida: captura de la ejecucion del script y resultado JSON generado para usuarios, canciones, playlists y reproducciones.

## Archivos JSON formateados

Se agregaron archivos JSON en `mongo/json/` con datos iniciales de usuarios, catalogo y operaciones de usuario. Estos archivos sirven como ejemplo de migracion y carga inicial.

Evidencia sugerida: captura de los archivos abiertos en VS Code con formato JSON valido.

## Creacion de base de datos y colecciones

El archivo `mongo/streamflow_mongodb_playground.js` crea la base `streamflow_nosql`, elimina datos previos de prueba, crea colecciones y agrega validaciones basicas con `$jsonSchema` para `usuarios` y `canciones`.

Evidencia sugerida: captura de las colecciones creadas y documentos insertados.

## Operaciones CRUD

El playground implementa:

- Create: `insertOne` para crear un usuario.
- Read: `find` para consultar usuarios activos.
- Update: `updateOne` para modificar el pais del usuario.
- Delete: `deleteOne` para eliminar el usuario de prueba.

Evidencia sugerida: capturas antes y despues de cada operacion.

## Busquedas avanzadas

Se implementaron busquedas con:

- `find` por estado, duracion, fechas y pais.
- busqueda textual con indice `text` en canciones.
- agregaciones con `$lookup` para consultar reproducciones con usuario y cancion.
- reporte de top canciones agrupado por reproducciones.

Evidencia sugerida: capturas de resultados de las consultas.

## Indices

Se crearon indices para optimizar busquedas frecuentes:

- `UX_usuarios_email`
- `IX_usuarios_pais_estado`
- `TXT_canciones_titulo`
- `IX_canciones_album_estado`
- `IX_playlists_usuario_estado`
- `IX_reproducciones_usuario_fecha`
- `IX_reproducciones_cancion`
- `IX_regalias_artista_periodo`

Evidencia sugerida: captura de `getIndexes()` o de la consulta con `explain("executionStats")`.

## Conclusiones

La migracion a MongoDB permite representar la informacion de StreamFlow con documentos flexibles y consultas agregadas para reportes. Las colecciones separadas mantienen una estructura cercana al modelo relacional original, mientras que los arreglos embebidos en playlists y canciones reducen consultas para casos frecuentes.

MongoDB facilita consultas de lectura sobre catalogo, reproducciones y reportes mediante pipelines de agregacion. Los indices definidos mejoran las busquedas por usuario, cancion, fechas y texto.

## Lecciones aprendidas

- La fase de diseno relacional ayuda a identificar entidades, relaciones y reglas de negocio antes de modelar en NoSQL.
- En MongoDB es importante decidir que datos se embeben y cuales se referencian segun los patrones de consulta.
- Los indices deben definirse a partir de las busquedas reales de la aplicacion, no solo de las claves primarias.

## Anexos

- Anexo 1: `mongo/01_exportar_json_desde_sqlserver.sql`
- Anexo 2: `mongo/json/usuarios.json`
- Anexo 3: `mongo/json/catalogo.json`
- Anexo 4: `mongo/json/operaciones_usuario.json`
- Anexo 5: `mongo/streamflow_mongodb_playground.js`

