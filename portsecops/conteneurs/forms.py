from django import forms
from .models import Conteneur
from .utils_security import contains_sqli, sanitize_str
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Actor



class SignupForm(UserCreationForm):
    ROLE_CHOICES = [
        (Actor.ROLE_EMPLOYER, 'Employer'),
        (Actor.ROLE_USER, 'User'),
    ]
    role = forms.ChoiceField(choices=ROLE_CHOICES, required=True)
    employer_number = forms.CharField(required=False, max_length=50)

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def clean_employer_number(self):
        val = self.cleaned_data.get('employer_number')
        if val:
            v = sanitize_str(val)
            if contains_sqli(v):
                raise forms.ValidationError('Contenu non autorisé dans le numéro employeur.')
            return v
        return val

    def save(self, commit=True):
        user = super().save(commit=commit)
        role = self.cleaned_data.get('role')
        employer_number = self.cleaned_data.get('employer_number')
        actor = Actor.objects.create(user=user, role=role, display_name=user.username)
        if role == Actor.ROLE_EMPLOYER:
            actor.employer_number = employer_number or f"EMP-{user.pk}-{user.username}"
            import secrets
            actor.secret_code = secrets.token_urlsafe(24)
            actor.save(update_fields=['employer_number', 'secret_code'])
        return user


class ConteneurForm(forms.ModelForm):
    class Meta:
        model = Conteneur
        fields = [
            "numero_conteneur",
            "type_conteneur",
            "poids_vide",
            "poids_sature",
            "statut",
            "nom_entreprise",
            "port_depart",
            "port_arrivee",
            "emplacement_terminal",
        ]

    def clean(self):
        cleaned = super().clean()
        # sanitize and check every string field
        for name, value in list(cleaned.items()):
            if isinstance(value, str):
                v = sanitize_str(value)
                if contains_sqli(v):
                    self.add_error(name, "Contenu non autorisé détecté.")
                else:
                    cleaned[name] = v
        return cleaned

