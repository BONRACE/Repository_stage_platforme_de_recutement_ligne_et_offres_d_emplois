from django.conf import settings
from django.db import models
from django.urls import reverse


class Offre(models.Model):
    """Offre d'emploi publiée par un recruteur."""

    class TypeContrat(models.TextChoices):
        CDI = 'CDI', 'CDI'
        CDD = 'CDD', 'CDD'
        STAGE = 'STAGE', 'Stage'
        FREELANCE = 'FREELANCE', 'Freelance'
        ALTERNANCE = 'ALTERNANCE', 'Alternance'

    class Statut(models.TextChoices):
        ACTIVE = 'active', 'Active'
        CLOTUREE = 'cloturee', 'Clôturée'

    recruteur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='offres'
    )
    titre = models.CharField(max_length=200)
    description = models.TextField()
    competences_requises = models.TextField(
        blank=True, help_text="Séparez les compétences par des virgules"
    )
    ville = models.CharField(max_length=100)
    secteur = models.CharField(max_length=100, blank=True)
    type_contrat = models.CharField(
        max_length=15, choices=TypeContrat.choices, default=TypeContrat.CDI
    )
    salaire = models.CharField(max_length=100, blank=True, help_text="Ex : 300 000 - 400 000 FCFA")
    statut = models.CharField(max_length=10, choices=Statut.choices, default=Statut.ACTIVE)
    nb_vues = models.PositiveIntegerField(default=0)
    date_publication = models.DateTimeField(auto_now_add=True)
    date_maj = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_publication']

    def __str__(self):
        return f"{self.titre} - {self.ville}"

    def get_absolute_url(self):
        return reverse('detail_offre', kwargs={'pk': self.pk})

    @property
    def est_active(self):
        return self.statut == self.Statut.ACTIVE

    @property
    def nb_candidatures(self):
        return self.candidatures.count()


class Candidature(models.Model):
    """Candidature d'un candidat à une offre."""

    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', 'En attente'
        VUE = 'vue', 'Vue'
        ACCEPTEE = 'acceptee', 'Acceptée'
        REFUSEE = 'refusee', 'Refusée'

    offre = models.ForeignKey(Offre, on_delete=models.CASCADE, related_name='candidatures')
    candidat = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='candidatures'
    )
    cv = models.FileField(upload_to='cv/candidatures/')
    lettre_motivation = models.TextField(blank=True)
    statut = models.CharField(max_length=15, choices=Statut.choices, default=Statut.EN_ATTENTE)
    date_candidature = models.DateTimeField(auto_now_add=True)
    date_maj_statut = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_candidature']
        unique_together = ['offre', 'candidat']  # un candidat ne postule qu'une fois par offre

    def __str__(self):
        return f"{self.candidat} -> {self.offre}"
