from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from .models import Etudiant
from formations.models import Formation


# ─────────────────────────────────────────
#  AUTHENTIFICATION
# ─────────────────────────────────────────

def login_view(request):
    """
    GET  /login/  → affiche le formulaire de connexion
    POST /login/  → authentifie l'utilisateur
                    Admin  (is_staff=True)  → redirige vers /formations/
                    Étudiant (is_staff=False) → redirige vers /espace/
    """
    if request.user.is_authenticated:
        return redirect('liste_formations' if request.user.is_staff else 'espace_etudiant')

    erreur = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('liste_formations' if user.is_staff else 'espace_etudiant')
        else:
            erreur = "Identifiants incorrects. Vérifiez votre username et mot de passe."

    return render(request, 'etudiants/login.html', {'erreur': erreur})


def logout_view(request):
    """
    /logout/  → déconnecte l'utilisateur et redirige vers /login/
    """
    logout(request)
    return redirect('login')


# ─────────────────────────────────────────
#  ESPACE ÉTUDIANT
# ─────────────────────────────────────────

@login_required
def espace_etudiant(request):
    """
    GET /espace/  → affiche la liste des formations et le statut d'inscription de l'étudiant
    Redirige les admins vers /formations/
    """
    if request.user.is_staff:
        return redirect('liste_formations')

    # Récupère le profil étudiant s'il existe
    try:
        etudiant = request.user.etudiant
    except Etudiant.DoesNotExist:
        etudiant = None

    formations = Formation.objects.all()
    message = request.session.pop('message', None)

    return render(request, 'etudiants/espace.html', {
        'etudiant': etudiant,
        'formations': formations,
        'message': message,
    })


@login_required
def inscrire(request, formation_id):
    """
    GET /inscrire/<id>/  → inscrit l'étudiant à la formation demandée
    - Si déjà inscrit à une autre formation → change l'inscription (après confirmation JS)
    - Si déjà inscrit à celle-ci → ne fait rien
    - Crée le profil Etudiant si inexistant
    Redirige vers /espace/ après traitement
    """
    if request.user.is_staff:
        return redirect('liste_formations')

    formation = get_object_or_404(Formation, id=formation_id)

    etudiant, created = Etudiant.objects.get_or_create(
        user=request.user,
        defaults={
            'nom':    request.user.last_name  or request.user.username,
            'prenom': request.user.first_name or '',
            'email':  request.user.email      or '',
        }
    )

    if etudiant.formation and etudiant.formation.id == formation_id:
        # Déjà inscrit à cette formation — rien à faire
        request.session['message'] = f"Vous êtes déjà inscrit à « {formation.titre} »."
    else:
        ancienne = etudiant.formation.titre if etudiant.formation else None
        etudiant.formation = formation
        etudiant.save()
        if ancienne:
            request.session['message'] = f"Inscription mise à jour : « {ancienne} » → « {formation.titre} »."

    return redirect('espace_etudiant')


@login_required
def desinscrire(request):
    """
    GET /desinscrire/  → supprime l'inscription de l'étudiant (met formation à NULL)
    Redirige vers /espace/
    """
    if request.user.is_staff:
        return redirect('liste_formations')

    try:
        etudiant = request.user.etudiant
        if etudiant.formation:
            nom_formation = etudiant.formation.titre
            etudiant.formation = None
            etudiant.save()
            request.session['message'] = f"Vous avez été désinscrit de « {nom_formation} »."
    except Etudiant.DoesNotExist:
        pass

    return redirect('espace_etudiant')