# StreamFlow Web

Aplicativo web desarrollado con Django para una plataforma musical tipo streaming. La fuente principal y unica de datos de negocio es MongoDB.

## Stack

- Python 3
- Django 5.2
- MongoDB
- PyMongo
- python-decouple

## Estructura principal

```text
core/
  forms.py                 Formularios Django sin dependencia de ORM SQL
  mongo.py                 Conexion, colecciones e indices MongoDB
  mongo_repository.py      Repositorio de negocio sobre MongoDB
  utils.py                 Suscripciones, planes y notificaciones MongoDB
  views.py                 Vistas web
  management/commands/     Procesos programados MongoDB
mongo/
  streamflow_mongodb_playground.js
templates/
static/
streamflow_web/
```

Los archivos `Script_Creacion.sql`, `Procedure1.sql` y la carpeta `sql/` quedan solo como respaldo historico del modelo relacional original. No son necesarios para ejecutar la aplicacion.

## Instalacion

1. Crear y activar un entorno virtual.

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

2. Instalar dependencias.

```powershell
pip install -r requirements.txt
```

3. Crear el archivo `.env` a partir de `.env.example`.

```env
SECRET_KEY=change-me
DEBUG=True
MONGO_URI=mongodb://localhost:27017/
MONGO_DB_NAME=streamflow
```

4. Verificar el proyecto.

```powershell
python manage.py check
```

5. Ejecutar el servidor.

```powershell
python manage.py runserver
```

La aplicacion queda disponible en `http://127.0.0.1:8000/`.

## MongoDB

La conexion se configura en `core/mongo.py` con:

- `MONGO_URI`
- `MONGO_DB_NAME`

Las colecciones usadas por el sistema son:

- `usuarios`
- `suscripciones`
- `playlists`
- `playlist_canciones`
- `likes_canciones`
- `usuarios_artistas`
- `recomendaciones`
- `notificaciones`
- `disqueras`
- `artistas`
- `albumes`
- `canciones`
- `generos`
- `canciones_generos`
- `pagos`
- `reproducciones`
- `regalias`
- `counters`

## Comandos programados

Todos trabajan directamente sobre MongoDB:

```powershell
python manage.py generar_recomendaciones_automaticas
python manage.py actualizar_popularidad
python manage.py calcular_regalias_programadas
```

El comando `migrar_sqlserver_a_mongodb` fue retirado del flujo operativo. Si se ejecuta, muestra un error explicando que la migracion desde SQL Server ya no forma parte del proyecto.

## Estado de la migracion

- La configuracion Django ya no define SQL Server ni modo dual.
- Las dependencias `mssql-django` y `pyodbc` fueron retiradas.
- Los formularios principales ya no heredan de `forms.ModelForm`.
- Las utilidades compartidas guardan y leen suscripciones/notificaciones desde MongoDB.
- Los comandos programados calculan popularidad, recomendaciones y regalias desde colecciones MongoDB.

## Notas de desarrollo

Django conserva una base SQLite tecnica como `default` porque el framework requiere una base configurada. La sesion de usuario usa cookies firmadas y la informacion de negocio no se guarda en SQLite.
