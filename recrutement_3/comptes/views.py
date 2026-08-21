from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, PasswordResetView
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy

from .forms import InscriptionCandidatForm, InscriptionRecruteurForm, ProfilCandidatForm
from .models import Utilisateur, ProfilCandidat


class ConnexionView(LoginView):
    template_name = 'comptes/connexion.html'


class MotDePasseOublieView(PasswordResetView):
    """
    Vue "mot de passe oublié" identique à celle de Django, mais qui ne fait
    pas planter le site (erreur 500 / page d'erreur générique) si l'envoi
    d'email échoue (SMTP mal configuré, hors service, etc.). On informe
    simplement l'utilisateur au lieu de casser la page.
    """
    template_name = 'comptes/mot_de_passe_oublie.html'
    email_template_name = 'comptes/email/reinitialisation_email.txt'
    subject_template_name = 'comptes/email/reinitialisation_sujet.txt'
    success_url = reverse_lazy('mot_de_passe_oublie_envoye')

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except Exception:
            # Note : si l'email correspond à aucun compte, Django ne tente
            # même pas d'envoyer d'email et n'entre jamais dans ce bloc
            # (donc ceci ne révèle pas si l'adresse existe ou non).
            messages.error(
                self.request,
                "Impossible d'envoyer l'email de réinitialisation pour le "
                "moment. Réessayez dans quelques instants ou contactez le "
                "support si le problème persiste."
            )
            return redirect('mot_de_passe_oublie')


def inscription_choix(request):
    """Page qui demande : candidat ou recruteur ?"""
    return render(request, 'comptes/inscription_choix.html')


def inscription_candidat(request):
    if request.method == 'POST':
        form = InscriptionCandidatForm(request.POST)
        if form.is_valid():
            utilisateur = form.save()
            login(request, utilisateur)
            messages.success(request, "Bienvenue ! Votre compte candidat a été créé.")
            return redirect('mon_profil')
    else:
        form = InscriptionCandidatForm()
    return render(request, 'comptes/inscription_candidat.html', {'form': form})


def inscription_recruteur(request):
    if request.method == 'POST':
        form = InscriptionRecruteurForm(request.POST)
        if form.is_valid():
            utilisateur = form.save()
            login(request, utilisateur)
            messages.success(request, "Bienvenue ! Votre compte recruteur a été créé.")
            return redirect('tableau_bord_recruteur')
    else:
        form = InscriptionRecruteurForm()
    return render(request, 'comptes/inscription_recruteur.html', {'form': form})


@login_required
def redirection_apres_connexion(request):
    """Redirige vers le bon tableau de bord selon le rôle."""
    if request.user.est_recruteur:
        return redirect('tableau_bord_recruteur')
    return redirect('liste_offres')


@login_required
def mon_profil(request):
    if not request.user.est_candidat:
        messages.error(request, "Cette page est réservée aux candidats.")
        return redirect('accueil')

    profil, _ = ProfilCandidat.objects.get_or_create(utilisateur=request.user)

    if request.method == 'POST':
        form = ProfilCandidatForm(request.POST, request.FILES, instance=profil)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil mis à jour avec succès.")
            return redirect('mon_profil')
    else:
        form = ProfilCandidatForm(instance=profil)

    return render(request, 'comptes/mon_profil.html', {'form': form, 'profil': profil})
