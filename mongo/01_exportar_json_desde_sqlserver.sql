USE Spotify;
GO

/* usuarios.json */
SELECT
    usuarioId,
    nombre,
    email,
    tipoUsuario,
    pais,
    fechaRegistro,
    estado
FROM usuarios.Usuario
FOR JSON PATH, ROOT('usuarios');
GO

/* suscripciones.json */
SELECT
    suscripcionId,
    usuarioId,
    tipoPlan,
    estado,
    fechaInicio,
    fechaFin,
    fechaCreacion
FROM usuarios.Suscripcion
FOR JSON PATH, ROOT('suscripciones');
GO

/* disqueras.json */
SELECT
    disqueraId,
    nombre,
    pais
FROM catalogo.Disquera
FOR JSON PATH, ROOT('disqueras');
GO

/* artistas.json */
SELECT
    artistaId,
    nombre,
    pais,
    disqueraId,
    estado
FROM catalogo.Artista
FOR JSON PATH, ROOT('artistas');
GO

/* albumes.json */
SELECT
    albumId,
    nombre,
    fechaLanzamiento,
    artistaId,
    estado
FROM catalogo.Album
FOR JSON PATH, ROOT('albumes');
GO

/* canciones.json */
SELECT
    c.cancionId,
    c.titulo,
    c.duracion,
    c.estado,
    c.albumId,
    c.fechaLanzamiento,
    JSON_QUERY((
        SELECT g.generoId, g.nombre
        FROM catalogo.Cancion_Genero cg
        INNER JOIN catalogo.Genero g ON g.generoId = cg.generoId
        WHERE cg.cancionId = c.cancionId
        FOR JSON PATH
    )) AS generos
FROM catalogo.Cancion c
FOR JSON PATH, ROOT('canciones');
GO

/* generos.json */
SELECT
    generoId,
    nombre
FROM catalogo.Genero
FOR JSON PATH, ROOT('generos');
GO

/* playlists.json */
SELECT
    p.playlistId,
    p.nombre,
    p.usuarioId,
    p.fechaCreacion,
    p.privacidad,
    p.estado,
    JSON_QUERY((
        SELECT pc.cancionId, pc.fechaAgregada, pc.orden
        FROM usuarios.Playlist_Cancion pc
        WHERE pc.playlistId = p.playlistId
        ORDER BY pc.orden
        FOR JSON PATH
    )) AS canciones
FROM usuarios.Playlist p
FOR JSON PATH, ROOT('playlists');
GO

/* likes_cancion.json */
SELECT
    usuarioId,
    cancionId,
    fechaLike
FROM usuarios.Like_Cancion
FOR JSON PATH, ROOT('likes_cancion');
GO

/* usuarios_artistas.json */
SELECT
    usuarioId,
    artistaId,
    fechaSeguimiento
FROM usuarios.Usuario_Artista
FOR JSON PATH, ROOT('usuarios_artistas');
GO

/* recomendaciones.json */
SELECT
    recomendacionId,
    usuarioId,
    cancionId,
    fechaGeneracion,
    motivo
FROM usuarios.Recomendacion
FOR JSON PATH, ROOT('recomendaciones');
GO

/* pagos.json */
SELECT
    pagoId,
    suscripcionId,
    monto,
    fechaPago,
    metodoPago,
    estadoPago
FROM transacciones.Pago
FOR JSON PATH, ROOT('pagos');
GO

/* reproducciones.json */
SELECT
    reproduccionId,
    usuarioId,
    cancionId,
    fechaHora,
    duracionEscuchada,
    paisReproduccion,
    dispositivo
FROM transacciones.Reproduccion
FOR JSON PATH, ROOT('reproducciones');
GO

/* regalias.json */
SELECT
    regaliaId,
    artistaId,
    cancionId,
    periodoInicio,
    periodoFin,
    totalReproducciones,
    montoPorReproduccion,
    montoTotal,
    estadoPago
FROM transacciones.Regalia
FOR JSON PATH, ROOT('regalias');
GO

/* notificaciones.json */
SELECT
    notificacionId,
    usuarioId,
    titulo,
    mensaje,
    tipo,
    leida,
    fechaCreacion,
    referenciaTipo,
    referenciaId
FROM usuarios.Notificacion
FOR JSON PATH, ROOT('notificaciones');
GO

