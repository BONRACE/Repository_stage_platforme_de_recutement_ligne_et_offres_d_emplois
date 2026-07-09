from django.contrib import admin
from .models import Offre, Candidature


@admin.register(Offre)
class OffreAdmin(admin.ModelAdmin):
    list_display = ('titre', 'recruteur', 'ville', 'type_contrat', 'statut', 'date_publication')
    list_filter = ('statut', 'type_contrat', 'ville')
    search_fields = ('titre', 'description')


@admin.register(Candidature)
class CandidatureAdmin(admin.ModelAdmin):
    list_display = ('candidat', 'offre', 'statut', 'date_candidature')
    list_filter = ('statut',)
