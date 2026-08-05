from django import forms
from .models import Offre, Candidature


class BootstrapFormMixin:
    """Ajoute automatiquement la classe Bootstrap 'form-control' a tous les champs."""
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
                attrs={'rows': 6, 'placeholder': "Expliquez pourquoi vous etes le candidat ideal..."}
            ),
        }


VILLES_BENIN = [
    ('', 'Toutes les villes'),
    ('Cotonou', 'Cotonou'),
    ('Porto-Novo', 'Porto-Novo'),
    ('Parakou', 'Parakou'),
    ('Djougou', 'Djougou'),
    ('Bohicon', 'Bohicon'),
    ('Abomey', 'Abomey'),
    ('Kandi', 'Kandi'),
    ('Ouidah', 'Ouidah'),
    ('Natitingou', 'Natitingou'),
    ('Lokossa', 'Lokossa'),
    ('Pobe', 'Pobe'),
    ('Ketou', 'Ketou'),
    ('Save', 'Save'),
    ('Nikki', 'Nikki'),
    ('Tchaourou', 'Tchaourou'),
    ('Malanville', 'Malanville'),
    ('Come', 'Come'),
    ('Aplahoue', 'Aplahoue'),
    ('Dogbo', 'Dogbo'),
    ('Dassa-Zoume', 'Dassa-Zoume'),
    ('Bassila', 'Bassila'),
    ('Banikoara', 'Banikoara'),
    ('Sakete', 'Sakete'),
    ('Grand-Popo', 'Grand-Popo'),
    ('Athieme', 'Athieme'),
    ('Cove', 'Cove'),
    ('Ifangni', 'Ifangni'),
    ('Seme-Podji', 'Seme-Podji'),
    ('Allada', 'Allada'),
    ('Kpomasse', 'Kpomasse'),
    ('Toffo', 'Toffo'),
    ('Zogbodomey', 'Zogbodomey'),
    ('Za-Kpota', 'Za-Kpota'),
    ('Adjarra', 'Adjarra'),
    ('Avrankou', 'Avrankou'),
    ('Bopa', 'Bopa'),
    ('Houeyogbe', 'Houeyogbe'),
    ('Klouekanme', 'Klouekanme'),
]


class RechercheOffreForm(BootstrapFormMixin, forms.Form):
    q = forms.CharField(
        label="Mot-cle", required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Titre, competence...'})
    )
    ville = forms.ChoiceField(
        required=False,
        choices=VILLES_BENIN
    )
    secteur = forms.ChoiceField(
        required=False,
        choices=[('', 'Tous les secteurs')]
    )
    type_contrat = forms.ChoiceField(
        required=False,
        choices=[('', 'Tous les contrats')] + list(Offre.TypeContrat.choices)
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import SECTEURS_ACTIVITE
        self.fields['secteur'].choices = SECTEURS_ACTIVITE
