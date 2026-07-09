from django.contrib.auth.models import AbstractUser
from django.db import models


class Utilisateur(AbstractUser):
    """
    Utilisateur personnalisé avec un rôle : candidat ou recruteur.
    On garde tous les champs standards de Django (username, email, password...)
    et on ajoute le rôle + quelques infos communes.
    """

    class Role(models.TextChoices):
        CANDIDAT = 'candidat', 'Candidat'
        RECRUTEUR = 'recruteur', 'Recruteur'

    role = models.CharField(max_length=10, choices=Role.choices)
    telephone = models.CharField(max_length=20, blank=True)

    # Champ utile uniquement pour les recruteurs
    nom_entreprise = models.CharField(max_length=150, blank=True)

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def est_candidat(self):
        return self.role == self.Role.CANDIDAT

    @property
    def est_recruteur(self):
        return self.role == self.Role.RECRUTEUR


class ProfilCandidat(models.Model):
    """
    Informations complémentaires spécifiques à un candidat.
    Relation 1-to-1 avec Utilisateur (créée uniquement si role = candidat).
    """

    utilisateur = models.OneToOneField(
        Utilisateur, on_delete=models.CASCADE, related_name='profil_candidat'
    )
    titre_professionnel = models.CharField(
        max_length=150, blank=True,
        help_text="Ex : Développeur web junior"
    )
    ville = models.CharField(max_length=100, blank=True)
    biographie = models.TextField(blank=True, help_text="Courte présentation")
    competences = models.TextField(
        blank=True, help_text="Séparez les compétences par des virgules"
    )
    experiences = models.TextField(blank=True, help_text="Expériences professionnelles")
    formation = models.TextField(blank=True, help_text="Diplômes et formations")
    cv = models.FileField(upload_to='cv/profils/', blank=True, null=True)

    def __str__(self):
        return f"Profil de {self.utilisateur}"
