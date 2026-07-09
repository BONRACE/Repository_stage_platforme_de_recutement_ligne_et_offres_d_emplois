from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Utilisateur, ProfilCandidat


class UtilisateurAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'nom_entreprise', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_active')
    fieldsets = UserAdmin.fieldsets + (
        ('Informations recrutement', {'fields': ('role', 'telephone', 'nom_entreprise')}),
    )


admin.site.register(Utilisateur, UtilisateurAdmin)
admin.site.register(ProfilCandidat)
