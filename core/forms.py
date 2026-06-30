from django import forms


BOOTSTRAP_CLASS = "form-control"


def style_fields(form):
    for field in form.fields.values():
        existing = field.widget.attrs.get("class", "")
        field.widget.attrs["class"] = f"{existing} {BOOTSTRAP_CLASS}".strip()
    return form


class LoginForm(forms.Form):
    email = forms.EmailField(label="Correo electronico")
    password = forms.CharField(label="Contrasena", widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style_fields(self)


class RegistroForm(forms.Form):
    nombre = forms.CharField(label="Nombre", max_length=100)
    email = forms.EmailField(label="Correo electronico")
    contrasena = forms.CharField(label="Contrasena", widget=forms.PasswordInput)
    confirmar_contrasena = forms.CharField(label="Confirmar contrasena", widget=forms.PasswordInput)
    tipousuario = forms.ChoiceField(
        label="Tipo de usuario",
        choices=(("Usuario", "Usuario"), ("Creador", "Creador")),
    )
    pais = forms.CharField(label="Pais", max_length=80, required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style_fields(self)

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("contrasena") != cleaned_data.get("confirmar_contrasena"):
            self.add_error("confirmar_contrasena", "Las contrasenas no coinciden.")
        return cleaned_data


class PlaylistForm(forms.Form):
    nombre = forms.CharField(label="Nombre", max_length=100)
    privacidad = forms.ChoiceField(
        label="Privacidad",
        choices=(("Privada", "Privada"), ("Publica", "Publica")),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style_fields(self)


class AdminUserForm(forms.Form):
    nombre = forms.CharField(label="Nombre", max_length=100)
    email = forms.EmailField(label="Correo electronico")
    contrasena = forms.CharField(label="Contrasena", required=False, widget=forms.PasswordInput)
    tipousuario = forms.ChoiceField(
        label="Tipo de usuario",
        choices=(("Usuario", "Usuario"), ("Creador", "Creador"), ("Administrador", "Administrador")),
    )
    pais = forms.CharField(label="Pais", max_length=80, required=False)
    estado = forms.ChoiceField(
        label="Estado",
        choices=(("Activo", "Activo"), ("Inactivo", "Inactivo"), ("Suspendido", "Suspendido")),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style_fields(self)

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()


class SuscripcionForm(forms.Form):
    tipoplan = forms.ChoiceField(
        label="Plan",
        choices=(("Mensual", "Mensual"), ("Trimestral", "Trimestral"), ("Anual", "Anual")),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style_fields(self)


class PagoSimuladoForm(forms.Form):
    metodopago = forms.ChoiceField(
        label="Metodo de pago",
        choices=(("Tarjeta", "Tarjeta"), ("PayPal", "PayPal"), ("Transferencia", "Transferencia")),
    )
    estadopago = forms.ChoiceField(
        label="Resultado simulado",
        choices=(("Aprobado", "Aprobado"), ("Fallido", "Fallido"), ("Pendiente", "Pendiente")),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style_fields(self)


class CambiarCancionPlaylistForm(forms.Form):
    playlistnueva = forms.ChoiceField(label="Mover a playlist")
    orden = forms.IntegerField(label="Nuevo orden", min_value=1, initial=1)

    def __init__(self, *args, **kwargs):
        playlist_choices = kwargs.pop("playlist_choices", None)
        playlist_queryset = kwargs.pop("playlist_queryset", None)
        super().__init__(*args, **kwargs)
        if playlist_choices is None and playlist_queryset is not None:
            playlist_choices = [(item.playlistid, item.nombre) for item in playlist_queryset]
        self.fields["playlistnueva"].choices = playlist_choices or []
        style_fields(self)


class CalculoRegaliasForm(forms.Form):
    procedimiento = forms.ChoiceField(
        label="Motor de calculo",
        choices=(("mongodb", "MongoDB")),
        initial="mongodb",
    )
    periodoinicio = forms.DateField(label="Periodo inicio", widget=forms.DateInput(attrs={"type": "date"}))
    periodofin = forms.DateField(label="Periodo fin", widget=forms.DateInput(attrs={"type": "date"}))
    montoporreproduccion = forms.DecimalField(
        label="Monto por reproduccion",
        max_digits=10,
        decimal_places=4,
        min_value=0.0001,
        initial=0.0100,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style_fields(self)


class ReportePeriodoForm(forms.Form):
    fechainicio = forms.DateField(label="Desde", required=False, widget=forms.DateInput(attrs={"type": "date"}))
    fechafin = forms.DateField(label="Hasta", required=False, widget=forms.DateInput(attrs={"type": "date"}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style_fields(self)


class MongoArtistForm(forms.Form):
    nombre = forms.CharField(label="Nombre", max_length=100)
    pais = forms.CharField(label="Pais", max_length=80, required=False)
    disqueraid = forms.ChoiceField(label="Disquera", required=False)
    estado = forms.ChoiceField(label="Estado", choices=(("Activo", "Activo"), ("Inactivo", "Inactivo")))

    def __init__(self, *args, **kwargs):
        disquera_choices = kwargs.pop("disquera_choices", [])
        super().__init__(*args, **kwargs)
        self.fields["disqueraid"].choices = [("", "Sin disquera"), *disquera_choices]
        style_fields(self)


class MongoAlbumForm(forms.Form):
    nombre = forms.CharField(label="Nombre", max_length=150)
    fechalanzamiento = forms.DateField(
        label="Fecha de lanzamiento",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    estado = forms.ChoiceField(label="Estado", choices=(("Activo", "Activo"), ("Inactivo", "Inactivo")))
    artistaid = forms.ChoiceField(label="Artista", required=False)

    def __init__(self, *args, **kwargs):
        artist_choices = kwargs.pop("artist_choices", [])
        super().__init__(*args, **kwargs)
        self.fields["artistaid"].choices = [("", "Selecciona un artista"), *artist_choices]
        style_fields(self)


class MongoSongForm(forms.Form):
    titulo = forms.CharField(label="Titulo", max_length=150)
    duracion = forms.IntegerField(label="Duracion", min_value=1)
    albumid = forms.ChoiceField(label="Album")
    fechalanzamiento = forms.DateField(
        label="Fecha de lanzamiento",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    estado = forms.ChoiceField(label="Estado", choices=(("Activa", "Activa"), ("Inactiva", "Inactiva")))

    def __init__(self, *args, **kwargs):
        album_choices = kwargs.pop("album_choices", [])
        super().__init__(*args, **kwargs)
        self.fields["albumid"].choices = album_choices
        style_fields(self)


# Backwards-compatible names kept for imports while the project is Mongo-only.
ArtistaForm = MongoArtistForm
AlbumForm = MongoAlbumForm
CancionForm = MongoSongForm
