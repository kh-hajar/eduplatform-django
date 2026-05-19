from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Formation

# Test : est-ce un administrateur ?
def est_admin(user):
    return user.is_staff

@login_required
def liste_formations(request):
    formations = Formation.objects.all()
    return render(request, 'formations/liste.html', {'formations': formations})

@login_required
@user_passes_test(est_admin)
def ajouter_formation(request):
    if request.method == 'POST':
        titre = request.POST['titre']
        duree = request.POST['duree']
        prix = request.POST['prix']
        Formation.objects.create(titre=titre, duree=duree, prix=prix)
        return redirect('liste_formations')
    return render(request, 'formations/ajouter.html')

@login_required
@user_passes_test(est_admin)
def modifier_formation(request, id):
    formation = get_object_or_404(Formation, id=id)
    if request.method == 'POST':
        formation.titre = request.POST['titre']
        formation.duree = request.POST['duree']
        formation.prix = request.POST['prix']
        formation.save()
        return redirect('liste_formations')
    return render(request, 'formations/modifier.html', {'formation': formation})

@login_required
@user_passes_test(est_admin)
def supprimer_formation(request, id):
    formation = get_object_or_404(Formation, id=id)
    formation.delete()
    return redirect('liste_formations')