from django.shortcuts import render,redirect, get_object_or_404
from .models import Etudiant
from .forms import EtudiantForm
from django.contrib import messages

# Create your views here.

def dashboard(request):
    return render(request, 'dashboard.html')


def etudiant(request):
    etudiants = Etudiant.objects.select_related("filiere").all().order_by("nom", "prenom")
    return render(request, "etudiant.html", {"etudiants": etudiants})

def etudiant_detail(request, pk):
    etudiant = Etudiant.objects.get(pk=pk)
    return render(request, 'Gestion/etudiant_detail.html', {'etudiant': etudiant})

def etudiant_update(request, pk):
    etudiant = get_object_or_404(Etudiant, pk=pk)

    if request.method == "POST":
        form = EtudiantForm(request.POST, instance=etudiant)
        if form.is_valid():
            form.save()
            messages.success(request, f"Étudiant « {etudiant.nom_complet} » modifié ✅")
            return redirect("etudiant-list")
    else:
        form = EtudiantForm(instance=etudiant)

    return render(request, "etudiant_create.html", {"form": form, "etudiant": etudiant})

def etudiant_delete(request, pk):
    etudiant = get_object_or_404(Etudiant, pk=pk)

    if request.method == 'POST':
        etudiant.delete()
        messages.success(request, "Étudiant supprimé avec succès !")
        return redirect('etudiant')

    return render(request, 'Gestion/etudiant_confirm_delete.html', {
        'etudiant': etudiant
    })
def etudiant_create(request):
    if request.method == "POST":
        form = EtudiantForm(request.POST)
        if form.is_valid():
            etudiant = form.save()
            messages.success(request, f"Étudiant « {etudiant.nom_complet} » ajouté ✅")
            return redirect("etudiant-list")
    else:
        form = EtudiantForm()
    return render(request, "etudiant_create.html", {"form": form})


def inscription(request):
    return render(request, 'inscription.html')

def filiere(request):
    return render(request, 'filiere.html')

def cours(request):
    return render(request, 'cours.html')

def enseignant(request):
    return render(request, 'enseignant.html')

def note(request):
    return render(request, 'note.html')

def absence(request):
    return render(request, 'absence.html')

def emploi(request):
    return render(request, 'emploi.html')

def examen(request):
    return render(request, 'examen.html')

def paiement(request):
    return render(request, 'paiement.html')

def document(request):
    return render(request, 'document.html')

def rapport(request):
    return render(request, 'rapport.html')

def parametres(request):
    return render(request, 'parametres.html')