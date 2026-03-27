from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from .models import Socio


class RegistroForm(UserCreationForm):
    email = forms.EmailField(
        required=True, label="Email", help_text="Requerido. Ingresá un email válido."
    )
    first_name = forms.CharField(max_length=150, required=True, label="Nombre")
    last_name = forms.CharField(max_length=150, required=True, label="Apellido")
    documento = forms.CharField(
        max_length=20,
        required=True,
        label="DNI",
        help_text="DNI sin puntos ni espacios",
        validators=[RegexValidator(r"^[\d]+$", "Solo números")],
    )
    telefono = forms.CharField(
        max_length=20,
        required=False,
        label="Teléfono",
        validators=[RegexValidator(r"^[\d\s\-\+]+$", "Número inválido")],
    )
    fecha_nacimiento = forms.DateField(
        required=False,
        label="Fecha de nacimiento",
        widget=forms.DateInput(attrs={"type": "date"}),
        help_text="Formato: DD/MM/AAAA",
    )

    class Meta:
        model = User
        fields = (
            "username",
            "first_name",
            "last_name",
            "email",
            "password1",
            "password2",
            "documento",
            "telefono",
            "fecha_nacimiento",
        )
        labels = {
            "username": "Nombre de usuario",
            "password1": "Contraseña",
            "password2": "Confirmar contraseña",
        }

    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Este email ya está registrado.")
        return email

    def clean_documento(self):
        documento = self.cleaned_data["documento"]
        if Socio.objects.filter(documento=documento).exists():
            raise forms.ValidationError("Este DNI ya está registrado.")
        return documento

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]

        if commit:
            user.save()
            Socio.objects.create(
                user=user,
                documento=self.cleaned_data["documento"],
                telefono=self.cleaned_data.get("telefono", ""),
                fecha_nacimiento=self.cleaned_data.get("fecha_nacimiento"),
                estado="PENDIENTE",
            )

        return user


class SocioUpdateForm(forms.ModelForm):
    fecha_nacimiento = forms.DateField(
        required=False,
        label="Fecha de nacimiento",
        input_formats=["%Y-%m-%d", "%d/%m/%Y"],
        widget=forms.DateInput(
            format="%Y-%m-%d",
            attrs={
                "class": "form-control",
                "type": "date",
                "lang": "es-AR",
            },
        ),
    )

    class Meta:
        model = Socio
        fields = ["telefono", "fecha_nacimiento"]
        labels = {
            "telefono": "Teléfono",
            "fecha_nacimiento": "Fecha de nacimiento",
        }
        widgets = {
            "telefono": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Ingresá tu teléfono"}
            ),
        }
