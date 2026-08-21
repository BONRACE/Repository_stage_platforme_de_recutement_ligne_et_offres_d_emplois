import json
import logging
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from .forms import OffreForm, CandidatureForm, RechercheOffreForm
from .models import Offre, Candidature

logger = logging.getLogger(__name__)


def accueil(request):
    Utilisateur = get_user_model()
    dernieres_offres = Offre.objects.filter(statut=Offre.Statut.ACTIVE)[:6]
    contexte = {
        'dernieres_offres': dernieres_offres,
        'nb_offres_actives': Offre.objects.filter(statut=Offre.Statut.ACTIVE).count(),
        'nb_hommes': Utilisateur.objects.filter(sexe=Utilisateur.Sexe.HOMME).count(),
        'nb_femmes': Utilisateur.objects.filter(sexe=Utilisateur.Sexe.FEMME).count(),
        'nb_candidatures': Candidature.objects.count(),
    }
    return render(request, 'offres/accueil.html', contexte)


def statistiques(request):
    """Page de statistiques des offres d'emploi : répartition par type de
    contrat, secteur d'activité, ville, et suivi des candidatures reçues."""
    from django.db.models import Count

    nb_offres_actives = Offre.objects.filter(statut=Offre.Statut.ACTIVE).count()
    nb_offres_cloturees = Offre.objects.filter(statut=Offre.Statut.CLOTUREE).count()
    nb_offres_total = nb_offres_actives + nb_offres_cloturees

    total_candidatures = Candidature.objects.count()
    nb_en_attente = Candidature.objects.filter(statut=Candidature.Statut.EN_ATTENTE).count()
    nb_vues = Candidature.objects.filter(statut=Candidature.Statut.VUE).count()
    nb_acceptees = Candidature.objects.filter(statut=Candidature.Statut.ACCEPTEE).count()
    nb_refusees = Candidature.objects.filter(statut=Candidature.Statut.REFUSEE).count()
    nb_non_acceptees = total_candidatures - nb_acceptees

    # Répartition des offres par type de contrat (CDI, CDD, Stage, ...)
    par_type_contrat = (
        Offre.objects.values('type_contrat')
        .annotate(total=Count('id'))
        .order_by('-total')
    )
    labels_contrat = [dict(Offre.TypeContrat.choices).get(l['type_contrat'], l['type_contrat']) for l in par_type_contrat]
    data_contrat = [l['total'] for l in par_type_contrat]

    # Répartition des offres par secteur d'activité (top 8, le reste groupé en "Autres")
    from .models import SECTEURS_ACTIVITE
    secteurs_dict = dict(SECTEURS_ACTIVITE)
    par_secteur_qs = list(
        Offre.objects.exclude(secteur='')
        .values('secteur')
        .annotate(total=Count('id'))
        .order_by('-total')
    )
    top_secteurs = par_secteur_qs[:8]
    autres_total = sum(l['total'] for l in par_secteur_qs[8:])
    labels_secteur = [secteurs_dict.get(l['secteur'], l['secteur']) for l in top_secteurs]
    data_secteur = [l['total'] for l in top_secteurs]
    if autres_total:
        labels_secteur.append('Autres')
        data_secteur.append(autres_total)

    # Répartition des offres par ville (top 6)
    par_ville = (
        Offre.objects.values('ville')
        .annotate(total=Count('id'))
        .order_by('-total')[:6]
    )
    labels_ville = [l['ville'] for l in par_ville]
    data_ville = [l['total'] for l in par_ville]

    # Classement des offres les plus demandées (top 5 par nombre de candidatures)
    offres_classees = sorted(
        Offre.objects.all(), key=lambda o: o.nb_candidatures, reverse=True
    )[:5]

    context = {
        'nb_offres_actives': nb_offres_actives,
        'nb_offres_cloturees': nb_offres_cloturees,
        'nb_offres_total': nb_offres_total,
        'total_candidatures': total_candidatures,
        'nb_acceptees': nb_acceptees,
        'nb_non_acceptees': nb_non_acceptees,
        'offres_classees': offres_classees,
        # Données prêtes pour Chart.js (sérialisées en JSON)
        'donnees_contrat_json': json.dumps({
            'labels': labels_contrat,
            'data': data_contrat,
        }),
        'donnees_secteur_json': json.dumps({
            'labels': labels_secteur,
            'data': data_secteur,
        }),
        'donnees_ville_json': json.dumps({
            'labels': labels_ville,
            'data': data_ville,
        }),
        'donnees_statuts_json': json.dumps({
            'labels': ['En attente', 'Vue', 'Acceptée', 'Refusée'],
            'data': [nb_en_attente, nb_vues, nb_acceptees, nb_refusees],
        }),
    }
    return render(request, 'offres/statistiques.html', context)


# ---------------------------------------------------------------------
# CÔTÉ CANDIDAT
# ---------------------------------------------------------------------

def liste_offres(request):
    offres = Offre.objects.filter(statut=Offre.Statut.ACTIVE)
    form = RechercheOffreForm(request.GET or None)

    if form.is_valid():
        q = form.cleaned_data.get('q')
        ville = form.cleaned_data.get('ville')
        type_contrat = form.cleaned_data.get('type_contrat')

        if q:
            offres = offres.filter(
                Q(titre__icontains=q) | Q(description__icontains=q) |
                Q(competences_requises__icontains=q)
            )
        if ville:
            offres = offres.filter(ville__icontains=ville)
        if type_contrat:
            offres = offres.filter(type_contrat=type_contrat)

    return render(request, 'offres/liste_offres.html', {'offres': offres, 'form': form})


def detail_offre(request, pk):
    offre = get_object_or_404(Offre, pk=pk)
    offre.nb_vues += 1
    offre.save(update_fields=['nb_vues'])

    deja_postule = False
    if request.user.is_authenticated and request.user.est_candidat:
        deja_postule = Candidature.objects.filter(offre=offre, candidat=request.user).exists()

    return render(request, 'offres/detail_offre.html', {'offre': offre, 'deja_postule': deja_postule})


@login_required
def postuler(request, pk):
    offre = get_object_or_404(Offre, pk=pk)

    if not request.user.est_candidat:
        messages.error(request, "Seuls les candidats peuvent postuler à une offre.")
        return redirect('detail_offre', pk=pk)

    if Candidature.objects.filter(offre=offre, candidat=request.user).exists():
        messages.warning(request, "Vous avez déjà postulé à cette offre.")
        return redirect('detail_offre', pk=pk)

    profil = getattr(request.user, 'profil_candidat', None)

    if request.method == 'POST':
        form = CandidatureForm(request.POST, request.FILES)
        if form.is_valid():
            candidature = form.save(commit=False)
            cv_uploade = form.cleaned_data.get('cv')

            if cv_uploade:
                # Le candidat a fourni un CV pour cette candidature précise
                candidature.cv = cv_uploade
                # Si son profil n'a pas encore de CV, on l'enregistre aussi là-bas
                if profil and not profil.cv:
                    profil.cv = cv_uploade
                    profil.save(update_fields=['cv'])
            elif profil and profil.cv:
                # Aucun fichier fourni ici : on reprend automatiquement le CV du profil
                candidature.cv = profil.cv
            else:
                # Ni fichier fourni, ni CV dans le profil
                messages.error(request, "Merci de joindre un CV : vous n'en avez aucun enregistré dans votre profil.")
                return render(request, 'offres/postuler.html', {'form': form, 'offre': offre})

            candidature.offre = offre
            candidature.candidat = request.user
            candidature.save()
            messages.success(request, "Votre candidature a bien été envoyée !")
            return redirect('mes_candidatures')
    else:
        form = CandidatureForm()

    return render(request, 'offres/postuler.html', {'form': form, 'offre': offre})


@login_required
def mes_candidatures(request):
    if not request.user.est_candidat:
        messages.error(request, "Cette page est réservée aux candidats.")
        return redirect('accueil')

    candidatures = Candidature.objects.filter(candidat=request.user).select_related('offre')
    return render(request, 'offres/mes_candidatures.html', {'candidatures': candidatures})


# ---------------------------------------------------------------------
# CÔTÉ RECRUTEUR
#----------------------------------------------------------------------

def _verifier_recruteur(request):
    if not request.user.est_recruteur:
        raise PermissionDenied("Cette page est réservée aux recruteurs.")


@login_required
def tableau_bord_recruteur(request):
    _verifier_recruteur(request)
    offres = Offre.objects.filter(recruteur=request.user)
    nb_candidatures_total = Candidature.objects.filter(offre__recruteur=request.user).count()
    return render(request, 'offres/tableau_bord_recruteur.html', {
        'offres': offres,
        'nb_candidatures_total': nb_candidatures_total,
    })


@login_required
def candidatures_recruteur(request):
    """Vue globale : toutes les candidatures reçues sur toutes les offres du recruteur,
    avec boutons Accepter / Refuser directement dans la liste."""
    _verifier_recruteur(request)
    candidatures = (
        Candidature.objects.filter(offre__recruteur=request.user)
        .select_related('candidat', 'offre')
        .order_by('-date_candidature')
    )

    statut_filtre = request.GET.get('statut')
    if statut_filtre in dict(Candidature.Statut.choices):
        candidatures = candidatures.filter(statut=statut_filtre)

    return render(request, 'offres/candidatures_recruteur.html', {
        'candidatures': candidatures,
        'statut_filtre': statut_filtre,
        'choix_statuts': Candidature.Statut.choices,
    })


def _envoyer_mail_statut_candidature(candidature):
    """Envoie un email au candidat quand sa candidature est acceptée ou refusée."""
    candidat_nom = candidature.candidat.get_full_name() or candidature.candidat.username
    offre_titre = candidature.offre.titre

    if candidature.statut == Candidature.Statut.ACCEPTEE:
        sujet = f"Votre candidature pour \"{offre_titre}\" a été acceptée !"
        message = (
            f"Bonjour {candidat_nom},\n\n"
            f"Excellente nouvelle : votre candidature pour le poste \"{offre_titre}\" a été acceptée.\n\n"
            f"L'équipe recruteur reviendra vers vous prochainement pour la suite du processus.\n\n"
            f"— L'équipe JobBoard Bénin"
        )
    elif candidature.statut == Candidature.Statut.REFUSEE:
        sujet = f"Réponse à votre candidature pour \"{offre_titre}\""
        message = (
            f"Bonjour {candidat_nom},\n\n"
            f"Nous vous remercions pour l'intérêt porté au poste \"{offre_titre}\".\n"
            f"Après examen, nous avons le regret de vous informer que votre candidature n'a pas été retenue cette fois-ci.\n\n"
            f"Nous vous encourageons à consulter nos autres offres.\n\n"
            f"— L'équipe JobBoard Bénin"
        )
    else:
        return  # pas de mail pour les autres statuts (en_attente, vue, etc.)

    try:
        send_mail(
            subject=sujet,
            message=message,
            from_email=None,  # utilise DEFAULT_FROM_EMAIL défini dans settings.py
            recipient_list=[candidature.candidat.email],
            fail_silently=False,
        )
        return True
    except Exception as erreur:
        # On logue l'erreur réelle (SMTP mal configuré, etc.) au lieu de la
        # cacher silencieusement : ça permet de diagnostiquer le problème
        # au lieu de croire que l'email est parti alors que non.
        logger.error(
            "Échec d'envoi de l'email de statut pour la candidature #%s (%s) : %s",
            candidature.pk, candidature.candidat.email, erreur,
        )
        return False


@login_required
def changer_statut_candidature(request, pk, statut):
    """Accepter ou refuser une candidature en un clic, depuis n'importe quelle liste."""
    _verifier_recruteur(request)
    candidature = get_object_or_404(Candidature, pk=pk, offre__recruteur=request.user)

    if statut not in dict(Candidature.Statut.choices):
        messages.error(request, "Statut invalide.")
    elif request.method == 'POST':
        candidature.statut = statut
        candidature.save(update_fields=['statut', 'date_maj_statut'])
        email_envoye = _envoyer_mail_statut_candidature(candidature)
        nom_candidat = candidature.candidat.get_full_name() or candidature.candidat.username
        if statut == Candidature.Statut.ACCEPTEE:
            messages.success(request, f"Candidature de {nom_candidat} acceptée.")
        elif statut == Candidature.Statut.REFUSEE:
            messages.info(request, f"Candidature de {nom_candidat} refusée.")
        else:
            messages.success(request, "Statut de la candidature mis à jour.")

        if statut in (Candidature.Statut.ACCEPTEE, Candidature.Statut.REFUSEE) and not email_envoye:
            messages.warning(
                request,
                "Le statut a bien été mis à jour, mais l'email de "
                "notification n'a pas pu être envoyé au candidat "
                "(problème de configuration email)."
            )

    suivant = request.POST.get('next') or request.META.get('HTTP_REFERER') or 'candidatures_recruteur'
    return redirect(suivant)

@login_required
def creer_offre(request):
    _verifier_recruteur(request)

    if request.method == 'POST':
        form = OffreForm(request.POST)
        if form.is_valid():
            offre = form.save(commit=False)
            offre.recruteur = request.user
            offre.save()
            messages.success(request, "Offre publiée avec succès.")
            return redirect('tableau_bord_recruteur')
    else:
        form = OffreForm()

    return render(request, 'offres/form_offre.html', {'form': form, 'mode': 'creation'})


@login_required
def modifier_offre(request, pk):
    _verifier_recruteur(request)
    offre = get_object_or_404(Offre, pk=pk, recruteur=request.user)

    if request.method == 'POST':
        form = OffreForm(request.POST, instance=offre)
        if form.is_valid():
            form.save()
            messages.success(request, "Offre mise à jour.")
            return redirect('tableau_bord_recruteur')
    else:
        form = OffreForm(instance=offre)

    return render(request, 'offres/form_offre.html', {'form': form, 'mode': 'modification', 'offre': offre})


@login_required
def supprimer_offre(request, pk):
    _verifier_recruteur(request)
    offre = get_object_or_404(Offre, pk=pk, recruteur=request.user)

    if request.method == 'POST':
        offre.delete()
        messages.success(request, "Offre supprimée.")
        return redirect('tableau_bord_recruteur')

    return render(request, 'offres/confirmer_suppression.html', {'offre': offre})


@login_required
def candidatures_offre(request, pk):
    _verifier_recruteur(request)
    offre = get_object_or_404(Offre, pk=pk, recruteur=request.user)
    candidatures = offre.candidatures.select_related('candidat')
    return render(request, 'offres/candidatures_offre.html', {'offre': offre, 'candidatures': candidatures})

@login_required
def detail_candidature(request, pk):
    _verifier_recruteur(request)
    candidature = get_object_or_404(Candidature, pk=pk, offre__recruteur=request.user)

    if request.method == 'POST':
        nouveau_statut = request.POST.get('statut')
        if nouveau_statut in dict(Candidature.Statut.choices):
            candidature.statut = nouveau_statut
            candidature.save(update_fields=['statut', 'date_maj_statut'])
            email_envoye = _envoyer_mail_statut_candidature(candidature)
            messages.success(request, "Statut de la candidature mis à jour.")
            if nouveau_statut in (Candidature.Statut.ACCEPTEE, Candidature.Statut.REFUSEE) and not email_envoye:
                messages.warning(
                    request,
                    "Le statut a bien été mis à jour, mais l'email de "
                    "notification n'a pas pu être envoyé au candidat "
                    "(problème de configuration email)."
                )
            return redirect('detail_candidature', pk=pk)

    return render(request, 'offres/detail_candidature.html', {'candidature': candidature})
