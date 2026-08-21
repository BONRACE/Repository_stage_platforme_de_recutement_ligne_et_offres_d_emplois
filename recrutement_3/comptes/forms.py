from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Utilisateur, ProfilCandidat, validateur_nom_utilisateur


class BootstrapFormMixin:
    """Ajoute automatiquement la classe Bootstrap 'form-control' à tous les champs."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            existing = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (existing + ' form-control').strip()


class EmailUniqueMixin:
    """
    Vérifie qu'aucun compte (candidat OU recruteur) n'existe déjà avec cet
    email. Un même email ne peut donc jamais servir à créer deux comptes,
    peu importe le rôle choisi.
    """
    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if Utilisateur.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Un compte existe déjà avec cette adresse email. "
                "Connectez-vous ou utilisez une autre adresse."
            )
        return email


class InscriptionCandidatForm(BootstrapFormMixin, EmailUniqueMixin, UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(label="Prénom", max_length=100, required=True)
    last_name = forms.CharField(label="Nom", max_length=100, required=True)
    sexe = forms.ChoiceField(
        label="Sexe",
        choices=Utilisateur.Sexe.choices,
        required=True,
    )
    telephone = forms.CharField(max_length=10, required=False)
    username = forms.CharField(
        label="Nom d'utilisateur",
        max_length=100,
        validators=[validateur_nom_utilisateur],
        help_text="Lettres",
    )

    class Meta:
        model = Utilisateur
        fields = ['username', 'first_name', 'last_name', 'sexe', 'email', 'telephone', 'password1', 'password2']

    def save(self, commit=True):
        utilisateur = super().save(commit=False)
        utilisateur.role = Utilisateur.Role.CANDIDAT
        utilisateur.sexe = self.cleaned_data['sexe']
        utilisateur.telephone = self.cleaned_data.get('telephone', '')
        if commit:
            utilisateur.save()
            ProfilCandidat.objects.create(utilisateur=utilisateur)
        return utilisateur


class InscriptionRecruteurForm(BootstrapFormMixin, EmailUniqueMixin, UserCreationForm):
    email = forms.EmailField(required=True)
    nom_entreprise = forms.CharField(label="Nom de l'entreprise", max_length=150, required=True)
    sexe = forms.ChoiceField(
        label="Sexe",
        choices=Utilisateur.Sexe.choices,
        required=True,
    )
    telephone = forms.CharField(max_length=10, required=False)
    username = forms.CharField(
        label="Nom d'utilisateur",
        max_length=100,
        validators=[validateur_nom_utilisateur],
        help_text="Lettres",
    )

    class Meta:
        model = Utilisateur
        fields = ['username', 'nom_entreprise', 'sexe', 'email', 'telephone', 'password1', 'password2']

    def save(self, commit=True):
        utilisateur = super().save(commit=False)
        utilisateur.role = Utilisateur.Role.RECRUTEUR
        utilisateur.sexe = self.cleaned_data['sexe']
        utilisateur.nom_entreprise = self.cleaned_data['nom_entreprise']
        utilisateur.telephone = self.cleaned_data.get('telephone', '')
        if commit:
            utilisateur.save()
        return utilisateur

class ProfilCandidatForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ProfilCandidat
        fields = [
            'titre_professionnel', 'ville', 'biographie',
            'competences', 'experiences', 'formation', 'cv'
        ]
        widgets = {
            'biographie': forms.Textarea(attrs={'rows': 3}),
            'competences': forms.Textarea(attrs={'rows': 2}),
            'experiences': forms.Textarea(attrs={'rows': 4}),
            'formation': forms.Textarea(attrs={'rows': 4}),
        }
