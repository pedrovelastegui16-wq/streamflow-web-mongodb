use("streamflow_nosql");

db.usuarios.drop();
db.disqueras.drop();
db.artistas.drop();
db.albumes.drop();
db.canciones.drop();
db.generos.drop();
db.suscripciones.drop();
db.playlists.drop();
db.likes_cancion.drop();
db.usuarios_artistas.drop();
db.recomendaciones.drop();
db.pagos.drop();
db.reproducciones.drop();
db.regalias.drop();
db.notificaciones.drop();

db.createCollection("usuarios", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["usuarioId", "nombre", "email", "tipoUsuario", "estado"],
      properties: {
        usuarioId: { bsonType: "int" },
        nombre: { bsonType: "string" },
        email: { bsonType: "string" },
        tipoUsuario: { enum: ["Usuario", "Creador", "Administrador"] },
        estado: { enum: ["Activo", "Inactivo", "Suspendido"] }
      }
    }
  }
});

db.createCollection("canciones", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["cancionId", "titulo", "duracion", "estado", "albumId"],
      properties: {
        cancionId: { bsonType: "int" },
        titulo: { bsonType: "string" },
        duracion: { bsonType: "int", minimum: 1 },
        estado: { enum: ["Activa", "Inactiva"] },
        generos: { bsonType: "array" }
      }
    }
  }
});

db.createCollection("suscripciones");
db.createCollection("disqueras");
db.createCollection("artistas");
db.createCollection("albumes");
db.createCollection("generos");
db.createCollection("playlists");
db.createCollection("likes_cancion");
db.createCollection("usuarios_artistas");
db.createCollection("recomendaciones");
db.createCollection("pagos");
db.createCollection("reproducciones");
db.createCollection("regalias");
db.createCollection("notificaciones");

db.usuarios.insertMany([
  {
    usuarioId: 1,
    nombre: "Ana Torres",
    email: "ana.torres@streamflow.test",
    tipoUsuario: "Usuario",
    pais: "Ecuador",
    fechaRegistro: ISODate("2025-04-01T09:15:00Z"),
    estado: "Activo"
  },
  {
    usuarioId: 2,
    nombre: "Luis Medina",
    email: "luis.medina@streamflow.test",
    tipoUsuario: "Creador",
    pais: "Colombia",
    fechaRegistro: ISODate("2025-04-03T14:20:00Z"),
    estado: "Activo"
  },
  {
    usuarioId: 3,
    nombre: "Camila Perez",
    email: "camila.perez@streamflow.test",
    tipoUsuario: "Administrador",
    pais: "Ecuador",
    fechaRegistro: ISODate("2025-04-05T11:00:00Z"),
    estado: "Activo"
  }
]);

db.disqueras.insertMany([
  { disqueraId: 1, nombre: "Andes Music", pais: "Ecuador" },
  { disqueraId: 2, nombre: "Latam Beats", pais: "Colombia" }
]);

db.artistas.insertMany([
  { artistaId: 1, nombre: "Nova Andina", pais: "Ecuador", disqueraId: 1, estado: "Activo" },
  { artistaId: 2, nombre: "Sol Urbano", pais: "Colombia", disqueraId: 2, estado: "Activo" }
]);

db.albumes.insertMany([
  { albumId: 1, nombre: "Altura", fechaLanzamiento: ISODate("2025-01-15T00:00:00Z"), artistaId: 1, estado: "Activo" },
  { albumId: 2, nombre: "Ciudad Luz", fechaLanzamiento: ISODate("2025-02-20T00:00:00Z"), artistaId: 2, estado: "Activo" }
]);

db.generos.insertMany([
  { generoId: 1, nombre: "Pop" },
  { generoId: 2, nombre: "Indie" },
  { generoId: 3, nombre: "Urbano" }
]);

db.canciones.insertMany([
  { cancionId: 1, titulo: "Cielo de Quito", duracion: 214, estado: "Activa", albumId: 1, fechaLanzamiento: ISODate("2025-01-15T00:00:00Z"), generos: [1, 2] },
  { cancionId: 2, titulo: "Ruta Norte", duracion: 198, estado: "Activa", albumId: 1, fechaLanzamiento: ISODate("2025-01-16T00:00:00Z"), generos: [2] },
  { cancionId: 3, titulo: "Neon Sur", duracion: 205, estado: "Activa", albumId: 2, fechaLanzamiento: ISODate("2025-02-20T00:00:00Z"), generos: [1, 3] },
  { cancionId: 4, titulo: "Metro Azul", duracion: 231, estado: "Activa", albumId: 2, fechaLanzamiento: ISODate("2025-02-21T00:00:00Z"), generos: [3] }
]);

db.suscripciones.insertOne({
  suscripcionId: 1,
  usuarioId: 1,
  tipoPlan: "Mensual",
  estado: "Activa",
  fechaInicio: ISODate("2025-04-01T00:00:00Z"),
  fechaFin: ISODate("2025-05-01T00:00:00Z"),
  fechaCreacion: ISODate("2025-04-01T09:20:00Z")
});

db.playlists.insertOne({
  playlistId: 1,
  nombre: "Favoritas para estudiar",
  usuarioId: 1,
  fechaCreacion: ISODate("2025-04-02T10:00:00Z"),
  privacidad: "Privada",
  estado: "Activa",
  canciones: [
    { cancionId: 1, fechaAgregada: ISODate("2025-04-02T10:05:00Z"), orden: 1 },
    { cancionId: 3, fechaAgregada: ISODate("2025-04-02T10:07:00Z"), orden: 2 }
  ]
});

db.likes_cancion.insertMany([
  { usuarioId: 1, cancionId: 1, fechaLike: ISODate("2025-04-10T18:35:00Z") },
  { usuarioId: 1, cancionId: 3, fechaLike: ISODate("2025-04-11T19:15:00Z") },
  { usuarioId: 2, cancionId: 3, fechaLike: ISODate("2025-04-12T20:05:00Z") }
]);

db.usuarios_artistas.insertMany([
  { usuarioId: 1, artistaId: 1, fechaSeguimiento: ISODate("2025-04-03T12:00:00Z") },
  { usuarioId: 1, artistaId: 2, fechaSeguimiento: ISODate("2025-04-04T12:30:00Z") },
  { usuarioId: 2, artistaId: 2, fechaSeguimiento: ISODate("2025-04-05T13:00:00Z") }
]);

db.recomendaciones.insertMany([
  {
    recomendacionId: 1,
    usuarioId: 1,
    cancionId: 2,
    fechaGeneracion: ISODate("2025-04-13T08:00:00Z"),
    motivo: "Recomendacion basada en generos indie escuchados"
  },
  {
    recomendacionId: 2,
    usuarioId: 1,
    cancionId: 4,
    fechaGeneracion: ISODate("2025-04-13T08:05:00Z"),
    motivo: "Recomendacion basada en artistas seguidos"
  }
]);

db.pagos.insertOne({
  pagoId: 1,
  suscripcionId: 1,
  monto: NumberDecimal("9.99"),
  fechaPago: ISODate("2025-04-01T09:25:00Z"),
  metodoPago: "Tarjeta",
  estadoPago: "Aprobado"
});

db.reproducciones.insertMany([
  { reproduccionId: 1, usuarioId: 1, cancionId: 1, fechaHora: ISODate("2025-04-10T18:30:00Z"), duracionEscuchada: 214, paisReproduccion: "Ecuador", dispositivo: "Web" },
  { reproduccionId: 2, usuarioId: 1, cancionId: 3, fechaHora: ISODate("2025-04-11T19:10:00Z"), duracionEscuchada: 180, paisReproduccion: "Ecuador", dispositivo: "Movil" },
  { reproduccionId: 3, usuarioId: 2, cancionId: 3, fechaHora: ISODate("2025-04-12T20:00:00Z"), duracionEscuchada: 205, paisReproduccion: "Colombia", dispositivo: "Web" }
]);

db.regalias.insertOne({
  regaliaId: 1,
  artistaId: 1,
  cancionId: 1,
  periodoInicio: ISODate("2025-04-01T00:00:00Z"),
  periodoFin: ISODate("2025-04-30T00:00:00Z"),
  totalReproducciones: 1,
  montoPorReproduccion: NumberDecimal("0.0050"),
  montoTotal: NumberDecimal("0.01"),
  estadoPago: "Pendiente"
});

db.notificaciones.insertOne({
  notificacionId: 1,
  usuarioId: 1,
  titulo: "Pago aprobado",
  mensaje: "Tu suscripcion mensual se activo correctamente.",
  tipo: "pago",
  leida: false,
  fechaCreacion: ISODate("2025-04-01T09:30:00Z"),
  referenciaTipo: "Suscripcion",
  referenciaId: 1
});

/* Indices */
db.usuarios.createIndex({ email: 1 }, { unique: true, name: "UX_usuarios_email" });
db.usuarios.createIndex({ pais: 1, estado: 1 }, { name: "IX_usuarios_pais_estado" });
db.canciones.createIndex({ titulo: "text" }, { name: "TXT_canciones_titulo" });
db.canciones.createIndex({ albumId: 1, estado: 1 }, { name: "IX_canciones_album_estado" });
db.playlists.createIndex({ usuarioId: 1, estado: 1 }, { name: "IX_playlists_usuario_estado" });
db.likes_cancion.createIndex({ usuarioId: 1, cancionId: 1 }, { unique: true, name: "UX_likes_usuario_cancion" });
db.usuarios_artistas.createIndex({ usuarioId: 1, artistaId: 1 }, { unique: true, name: "UX_usuarios_artistas_usuario_artista" });
db.recomendaciones.createIndex({ usuarioId: 1, fechaGeneracion: -1 }, { name: "IX_recomendaciones_usuario_fecha" });
db.reproducciones.createIndex({ usuarioId: 1, fechaHora: -1 }, { name: "IX_reproducciones_usuario_fecha" });
db.reproducciones.createIndex({ cancionId: 1 }, { name: "IX_reproducciones_cancion" });
db.regalias.createIndex({ artistaId: 1, periodoInicio: 1, periodoFin: 1 }, { name: "IX_regalias_artista_periodo" });

/* CRUD */
db.usuarios.insertOne({
  usuarioId: 4,
  nombre: "Mateo Rios",
  email: "mateo.rios@streamflow.test",
  tipoUsuario: "Usuario",
  pais: "Peru",
  fechaRegistro: new Date(),
  estado: "Activo"
});

db.usuarios.find({ estado: "Activo" }, { _id: 0, contrasena: 0 });

db.usuarios.updateOne(
  { usuarioId: 4 },
  { $set: { pais: "Ecuador" } }
);

db.usuarios.deleteOne({ usuarioId: 4 });

/* Busquedas avanzadas con find */
db.canciones.find(
  { estado: "Activa", duracion: { $gte: 200 } },
  { _id: 0, cancionId: 1, titulo: 1, duracion: 1 }
).sort({ duracion: -1 });

db.canciones.find(
  { $text: { $search: "Quito" } },
  { _id: 0, titulo: 1, score: { $meta: "textScore" } }
).sort({ score: { $meta: "textScore" } });

db.recomendaciones.find(
  { usuarioId: 1 },
  { _id: 0, recomendacionId: 1, cancionId: 1, fechaGeneracion: 1, motivo: 1 }
).sort({ fechaGeneracion: -1 });

db.reproducciones.find({
  fechaHora: {
    $gte: ISODate("2025-04-01T00:00:00Z"),
    $lte: ISODate("2025-04-30T23:59:59Z")
  },
  paisReproduccion: "Ecuador"
});

/* Consultas con lookup */
db.reproducciones.aggregate([
  {
    $lookup: {
      from: "usuarios",
      localField: "usuarioId",
      foreignField: "usuarioId",
      as: "usuario"
    }
  },
  { $unwind: "$usuario" },
  {
    $lookup: {
      from: "canciones",
      localField: "cancionId",
      foreignField: "cancionId",
      as: "cancion"
    }
  },
  { $unwind: "$cancion" },
  {
    $project: {
      _id: 0,
      usuario: "$usuario.nombre",
      cancion: "$cancion.titulo",
      fechaHora: 1,
      dispositivo: 1,
      paisReproduccion: 1
    }
  }
]);

db.canciones.aggregate([
  {
    $lookup: {
      from: "albumes",
      localField: "albumId",
      foreignField: "albumId",
      as: "album"
    }
  },
  { $unwind: "$album" },
  {
    $lookup: {
      from: "artistas",
      localField: "album.artistaId",
      foreignField: "artistaId",
      as: "artista"
    }
  },
  { $unwind: "$artista" },
  {
    $project: {
      _id: 0,
      cancion: "$titulo",
      album: "$album.nombre",
      artista: "$artista.nombre",
      duracion: 1
    }
  }
]);

db.recomendaciones.aggregate([
  {
    $lookup: {
      from: "usuarios",
      localField: "usuarioId",
      foreignField: "usuarioId",
      as: "usuario"
    }
  },
  { $unwind: "$usuario" },
  {
    $lookup: {
      from: "canciones",
      localField: "cancionId",
      foreignField: "cancionId",
      as: "cancion"
    }
  },
  { $unwind: "$cancion" },
  {
    $project: {
      _id: 0,
      usuario: "$usuario.nombre",
      recomendacion: "$cancion.titulo",
      motivo: 1,
      fechaGeneracion: 1
    }
  }
]);

/* Reporte: top canciones por reproducciones */
db.reproducciones.aggregate([
  { $group: { _id: "$cancionId", totalReproducciones: { $sum: 1 } } },
  {
    $lookup: {
      from: "canciones",
      localField: "_id",
      foreignField: "cancionId",
      as: "cancion"
    }
  },
  { $unwind: "$cancion" },
  { $sort: { totalReproducciones: -1 } },
  {
    $project: {
      _id: 0,
      cancionId: "$_id",
      titulo: "$cancion.titulo",
      totalReproducciones: 1
    }
  }
]);

/* Busqueda de documentos con indices */
db.reproducciones.find({
  usuarioId: 1,
  fechaHora: { $gte: ISODate("2025-04-01T00:00:00Z") }
}).explain("executionStats");
