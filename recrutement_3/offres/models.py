from django.conf import settings
from django.db import models
from django.urls import reverse

SECTEURS_ACTIVITE = [
    ('', 'Selectionnez un secteur'),
    ('informatique', 'Informatique(Numerique)'),
    ('telecommunications', 'Telecommunications'),
    ('banque_finance', 'Banque(Finance)'),
    ('assurance', 'Assurance'),
    ('commerce_vente', 'Commerce(Vente)'),
    ('marketing_communication', 'Marketing(Communication)'),
    ('btp_construction', 'BTP(Construction)'),
    ('agriculture_agroalimentaire', 'Agriculture(Agroalimentaire)'),
    ('sante', 'Sante'),
    ('education_formation', 'Education(Formation)'),
    ('transport_logistique', 'Transport(Logistique)'),
    ('energie', 'Energie'),
    ('industrie', 'Industrie(Production)'),
    ('tourisme_hotellerie', 'Tourisme(Hotellerie)'),
    ('juridique', 'Juridique'),
    ('ressources_humaines', 'Ressources Humaines'),
    ('administration_publique', 'Administration publique'),
    ('ong_developpement', 'ONG(Developpement)'),
    ('art_culture', 'Art(Culture)'),
    ('media_audiovisuel', 'Media(Audiovisuel)'),
    ('immobilier', 'Immobilier'),
    ('artisanat', 'Artisanat'),
    ('environnement', 'Environnement'),
    ('securite', 'Securite'),
    ('autre', 'Autre'),
]

VILLES_BENIN = [
    ('', 'Selectionnez une ville'),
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


class Offre(models.Model):
    """Offre d'emploi publiee par un recruteur."""

    class TypeContrat(models.TextChoices):
        CDI = 'CDI', 'CDI'
        CDD = 'CDD', 'CDD'
        STAGE = 'STAGE', 'Stage'
        FREELANCE = 'FREELANCE', 'Freelance'
        ALTERNANCE = 'ALTERNANCE', 'Alternance'

    class Statut(models.TextChoices):
        ACTIVE = 'active', 'Active'
        CLOTUREE = 'cloturee', 'Cloturee'

    recruteur = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='offres'
    )
    titre = models.CharField(max_length=200)
    description = models.TextField()
    competences_requises = models.TextField(
        blank=True, help_text="Separez les competences par des virgules"
    )
    ville = models.CharField(
        max_length=100,
        choices=VILLES_BENIN,
        verbose_name="Ville"
    )
    secteur = models.CharField(
        max_length=100,
        choices=SECTEURS_ACTIVITE,
        blank=True,
        verbose_name="Secteur d'activite"
    )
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
    """Candidature d'un candidat a une offre."""

    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', 'En attente'
        VUE = 'vue', 'Vue'
        ACCEPTEE = 'acceptee', 'Acceptee'
        REFUSEE = 'refusee', 'Refusee'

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
        unique_together = ['offre', 'candidat']

    def __str__(self):
        return f"{self.candidat} -> {self.offre}"
