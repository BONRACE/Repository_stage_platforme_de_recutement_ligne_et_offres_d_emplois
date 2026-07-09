from django import forms
from .models import Offre, Candidature


class BootstrapFormMixin:
    """Ajoute automatiquement la classe Bootstrap 'form-control' à tous les champs."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            existing = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (existing + ' form-control').strip()


class OffreForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Offre
        fields = [
            'titre', 'description', 'competences_requises', 'ville',
            'secteur', 'type_contrat', 'salaire', 'statut'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 6}),
            'competences_requises': forms.Textarea(attrs={'rows': 2}),
        }


class CandidatureForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Candidature
        fields = ['cv', 'lettre_motivation']
        widgets = {
            'lettre_motivation': forms.Textarea(
                attrs={'rows': 6, 'placeholder': "Expliquez pourquoi vous êtes le candidat idéal..."}
            ),
        }


class RechercheOffreForm(BootstrapFormMixin, forms.Form):
    q = forms.CharField(label="Mot-clé", required=False,
                         widget=forms.TextInput(attrs={'placeholder': 'Titre, compétence...'}))
    ville = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Ville'}))
    type_contrat = forms.ChoiceField(
        required=False,
        choices=[('', 'Tous les contrats')] + list(Offre.TypeContrat.choices)
    )
