from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models

validateur_nom_utilisateur = RegexValidator(
    regex=r'^[a-zA-Z0-9_]+$',
    message="Le nom d'utilisateur ne peut contenir que des lettres, chiffres et underscore\
 (_) — pas d'espace ni de caractère spécial (@, ., -, etc.).",
)

VILLES_BENIN = [
    ('', 'Sélectionnez votre ville'),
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
    ('Pobè', 'Pobè'),
    ('Kétou', 'Kétou'),
    ('Savè', 'Savè'),
    ('Nikki', 'Nikki'),
    ('Tchaourou', 'Tchaourou'),
    ('Malanville', 'Malanville'),
    ('Comè', 'Comè'),
    ('Aplahoué', 'Aplahoué'),
    ('Dogbo', 'Dogbo'),
    ('Dassa-Zoumè', 'Dassa-Zoumè'),
    ('Bassila', 'Bassila'),
    ('Banikoara', 'Banikoara'),
    ('Sakété', 'Sakété'),
    ('Grand-Popo', 'Grand-Popo'),
    ('Athiémé', 'Athiémé'),
    ('Covè', 'Covè'),
    ('Ifangni', 'Ifangni'),
    ('Sèmè-Podji', 'Sèmè-Podji'),
    ('Allada', 'Allada'),
    ('Kpomassè', 'Kpomassè'),
    ('Toffo', 'Toffo'),
    ('Zogbodomey', 'Zogbodomey'),
    ('Za-Kpota', 'Za-Kpota'),
    ('Adjarra', 'Adjarra'),
    ('Avrankou', 'Avrankou'),
    ('Bopa', 'Bopa'),
    ('Houéyogbé', 'Houéyogbé'),
    ('Klouékanmè', 'Klouékanmè'),
]


class Utilisateur(AbstractUser):
    """
    Utilisateur personnalisé avec un rôle : candidat ou recruteur.
    On garde tous les champs standards de Django (username, email, password...)
    et on ajoute le rôle + quelques infos communes.
    """
    class Role(models.TextChoices):
        CANDIDAT = 'candidat', 'Candidat'
        RECRUTEUR = 'recruteur', 'Recruteur'

    class Sexe(models.TextChoices):
        HOMME = 'homme', 'Homme'
        FEMME = 'femme', 'Femme'

    username = models.CharField(
        max_length=150,
        unique=True,
        help_text="150 caractères maximum. Lettres, chiffres et underscore (_) uniquement.",
        validators=[validateur_nom_utilisateur],
        error_messages={'unique': "Ce nom d'utilisateur est déjà pris."},
    )
    # Un même email ne doit pouvoir créer qu'UN SEUL compte, quel que soit le rôle
    # (candidat ou recruteur). L'unicité est imposée au niveau base de données.
    email = models.EmailField(
        'adresse email',
        unique=True,
        blank=False,
        error_messages={'unique': "Un compte existe déjà avec cette adresse email."},
    )
    role = models.CharField(max_length=10, choices=Role.choices)
    sexe = models.CharField(max_length=10, choices=Sexe.choices)
    telephone = models.CharField(max_length=20, blank=True)
    nom_entreprise = models.CharField(max_length=150, blank=True)

    def save(self, *args, **kwargs):
        # Normalisation : évite que "Test@Mail.com" et "test@mail.com"
        # soient traités comme deux emails différents.
        if self.email:
            self.email = self.email.strip().lower()
        super().save(*args, **kwargs)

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
    ville = models.CharField(
        max_length=100,
        choices=VILLES_BENIN,
        blank=True,
        verbose_name="Ville"
    )
    biographie = models.TextField(blank=True, help_text="Courte présentation")
    competences = models.TextField(
        blank=True, help_text="Séparez les compétences par des virgules"
    )
    experiences = models.TextField(blank=True, help_text="Expériences professionnelles")
    formation = models.TextField(blank=True, help_text="Diplômes et formations")
    cv = models.FileField(upload_to='cv/profils/', blank=True, null=True)

    def __str__(self):
        return f"Profil de {self.utilisateur}"
