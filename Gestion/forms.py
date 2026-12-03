# gestion/forms.py

from django import forms
from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from .models import (
    Etudiant, Filiere, Inscription, Note, Absence,
    Paiement, Enseignant, Cours, EmploiTemps, Examen
)


# ============================================================
# 1. FORMULAIRE ÉTUDIANT
# ============================================================
class EtudiantForm(forms.ModelForm):
    """Formulaire de création / modification d'un étudiant."""

    class Meta:
        model = Etudiant
        fields = [
            "matricule", "nom", "prenom", "filiere",
            "niveau", "moyenne", "statut", "email", "telephone",
        ]
        widgets = {
            "matricule": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "ETU-2024-001",
            }),
            "nom": forms.TextInput(attrs={"class": "form-control"}),
            "prenom": forms.TextInput(attrs={"class": "form-control"}),
            "filiere": forms.Select(attrs={"class": "form-select"}),
            "niveau": forms.Select(attrs={"class": "form-select"}),
            "moyenne": forms.NumberInput(attrs={
                "class": "form-control",
                "step": "0.01",
                "min": "0",
                "max": "20",
                "placeholder": "16.50",
            }),
            "statut": forms.Select(attrs={"class": "form-select"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "telephone": forms.TextInput(attrs={"class": "form-control"}),
        }
        labels = {
            "matricule": "Matricule *",
            "nom": "Nom *",
            "prenom": "Prénom *",
            "filiere": "Filière",
            "niveau": "Niveau",
            "moyenne": "Moyenne /20",
            "statut": "Statut",
            "email": "Email",
            "telephone": "Téléphone",
        }
        help_texts = {
            "matricule": "Format : ETU-XXXX-XXX (unique)",
            "moyenne": "Entre 0 et 20",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filière optionnelle
        self.fields["filiere"].empty_label = "— Aucune filière —"
        # Champs optionnels
        self.fields["email"].required = False
        self.fields["telephone"].required = False
        self.fields["moyenne"].required = False
        self.fields["filiere"].required = False

    # ---------- VALIDATIONS ----------

    def clean_matricule(self):
        """Matricule unique (insensible à la casse) et format validé."""
        matricule = self.cleaned_data.get("matricule", "").strip().upper()

        if not matricule:
            raise ValidationError("Le matricule est obligatoire.")

        # Format ETU-XXXX-XXX
        validator = RegexValidator(
            regex=r"^ETU-\d{4}-\d{3,}$",
            message="Format attendu : ETU-2024-001",
        )
        validator(matricule)

        # Unicité (exclure l'instance courante en cas de modification)
        qs = Etudiant.objects.filter(matricule=matricule)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError("Ce matricule existe déjà.")

        return matricule

    def clean_nom(self):
        nom = self.cleaned_data.get("nom", "").strip()
        if len(nom) < 2:
            raise ValidationError("Le nom doit contenir au moins 2 caractères.")
        return nom.title()

    def clean_prenom(self):
        prenom = self.cleaned_data.get("prenom", "").strip()
        if len(prenom) < 2:
            raise ValidationError("Le prénom doit contenir au moins 2 caractères.")
        return prenom.title()

    def clean_moyenne(self):
        moyenne = self.cleaned_data.get("moyenne")
        if moyenne is not None and (moyenne < 0 or moyenne > 20):
            raise ValidationError("La moyenne doit être entre 0 et 20.")
        return moyenne

    def clean_telephone(self):
        tel = self.cleaned_data.get("telephone", "").strip()
        if tel:
            validator = RegexValidator(
                regex=r"^\+?[\d\s\-\(\)]{8,20}$",
                message="Numéro de téléphone invalide.",
            )
            validator(tel)
        return tel

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        # Vérification email unique (facultatif, ajustez selon votre règle)
        if email:
            qs = Etudiant.objects.filter(email=email)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                self.add_error("email", "Cet email est déjà utilisé.")
        return cleaned_data


# ============================================================
# 2. FORMULAIRE FILIÈRE
# ============================================================
class FiliereForm(forms.ModelForm):
    class Meta:
        model = Filiere
        fields = ["code", "nom", "responsable", "nb_etudiants"]
        widgets = {
            "code": forms.TextInput(attrs={"class": "form-control"}),
            "nom": forms.TextInput(attrs={"class": "form-control"}),
            "responsable": forms.TextInput(attrs={"class": "form-control"}),
            "nb_etudiants": forms.NumberInput(attrs={"class": "form-control"}),
        }

    def clean_code(self):
        code = self.cleaned_data.get("code", "").strip().upper()
        qs = Filiere.objects.filter(code=code)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError("Ce code de filière existe déjà.")
        return code


# ============================================================
# 3. FORMULAIRE INSCRIPTION
# ============================================================
class InscriptionForm(forms.ModelForm):
    class Meta:
        model = Inscription
        fields = ["etudiant", "filiere", "annee", "statut"]
        widgets = {
            "etudiant": forms.Select(attrs={"class": "form-select"}),
            "filiere": forms.Select(attrs={"class": "form-select"}),
            "annee": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "2024-2025",
            }),
            "statut": forms.Select(attrs={"class": "form-select"}),
        }

    def clean_annee(self):
        annee = self.cleaned_data.get("annee", "").strip()
        validator = RegexValidator(
            regex=r"^\d{4}-\d{4}$",
            message="Format attendu : 2024-2025",
        )
        validator(annee)
        return annee


# ============================================================
# 4. FORMULAIRE NOTE
# ============================================================
class NoteForm(forms.ModelForm):
    note = forms.DecimalField(
        max_digits=4,
        decimal_places=2,
        min_value=0,
        max_value=20,
        widget=forms.NumberInput(attrs={
            "class": "form-control",
            "step": "0.01",
            "min": "0",
            "max": "20",
        }),
    )

    class Meta:
        model = Note
        fields = ["etudiant", "matiere", "note", "semestre"]
        widgets = {
            "etudiant": forms.Select(attrs={"class": "form-select"}),
            "matiere": forms.TextInput(attrs={"class": "form-control"}),
            "semestre": forms.Select(attrs={"class": "form-select"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        etudiant = cleaned_data.get("etudiant")
        matiere = cleaned_data.get("matiere")
        semestre = cleaned_data.get("semestre")

        # Empêcher les doublons (même étudiant + matière + semestre)
        if etudiant and matiere and semestre:
            qs = Note.objects.filter(
                etudiant=etudiant, matiere=matiere, semestre=semestre
            )
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise ValidationError(
                    f"Une note existe déjà pour {etudiant.nom_complet} "
                    f"en {matiere} ({semestre})."
                )
        return cleaned_data


# ============================================================
# 5. FORMULAIRE ABSENCE
# ============================================================
class AbsenceForm(forms.ModelForm):
    class Meta:
        model = Absence
        fields = ["etudiant", "date", "matiere", "motif"]
        widgets = {
            "etudiant": forms.Select(attrs={"class": "form-select"}),
            "date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "matiere": forms.TextInput(attrs={"class": "form-control"}),
            "motif": forms.Select(attrs={"class": "form-select"}),
        }

    def clean_date(self):
        date = self.cleaned_data.get("date")
        from django.utils import timezone
        if date and date > timezone.now().date():
            raise ValidationError("La date ne peut pas être dans le futur.")
        return date


# ============================================================
# 6. FORMULAIRE PAIEMENT
# ============================================================
class PaiementForm(forms.ModelForm):
    montant = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=0.01,
        widget=forms.NumberInput(attrs={
            "class": "form-control",
            "step": "0.01",
            "min": "0",
        }),
    )

    class Meta:
        model = Paiement
        fields = ["etudiant", "montant", "type", "date", "statut"]
        widgets = {
            "etudiant": forms.Select(attrs={"class": "form-select"}),
            "type": forms.Select(attrs={"class": "form-select"}),
            "date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "statut": forms.Select(attrs={"class": "form-select"}),
        }

    def clean_montant(self):
        montant = self.cleaned_data.get("montant")
        if montant and montant <= 0:
            raise ValidationError("Le montant doit être supérieur à 0.")
        return montant


# ============================================================
# 7. FORMULAIRE ENSEIGNANT
# ============================================================
class EnseignantForm(forms.ModelForm):
    class Meta:
        model = Enseignant
        fields = ["nom", "matiere", "email", "telephone"]
        widgets = {
            "nom": forms.TextInput(attrs={"class": "form-control"}),
            "matiere": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "telephone": forms.TextInput(attrs={"class": "form-control"}),
        }

    def clean_email(self):
        email = self.cleaned_data.get("email")
        qs = Enseignant.objects.filter(email=email)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError("Cet email est déjà utilisé.")
        return email


# ============================================================
# 8. FORMULAIRE COURS
# ============================================================
class CoursForm(forms.ModelForm):
    class Meta:
        model = Cours
        fields = ["code", "matiere", "filiere", "enseignant", "credits"]
        widgets = {
            "code": forms.TextInput(attrs={"class": "form-control"}),
            "matiere": forms.TextInput(attrs={"class": "form-control"}),
            "filiere": forms.Select(attrs={"class": "form-select"}),
            "enseignant": forms.Select(attrs={"class": "form-select"}),
            "credits": forms.NumberInput(attrs={
                "class": "form-control",
                "min": "1",
                "max": "30",
            }),
        }

    def clean_credits(self):
        credits = self.cleaned_data.get("credits")
        if credits and (credits < 1 or credits > 30):
            raise ValidationError("Les crédits doivent être entre 1 et 30.")
        return credits


# ============================================================
# 9. FORMULAIRE EMPLOI DU TEMPS
# ============================================================
class EmploiTempsForm(forms.ModelForm):
    class Meta:
        model = EmploiTemps
        fields = ["jour", "heure_debut", "heure_fin", "matiere", "salle"]
        widgets = {
            "jour": forms.Select(attrs={"class": "form-select"}),
            "heure_debut": forms.TimeInput(attrs={"class": "form-control", "type": "time"}),
            "heure_fin": forms.TimeInput(attrs={"class": "form-control", "type": "time"}),
            "matiere": forms.TextInput(attrs={"class": "form-control"}),
            "salle": forms.TextInput(attrs={"class": "form-control"}),
        }

    def clean(self):
        cleaned_data = super().clean()
        debut = cleaned_data.get("heure_debut")
        fin = cleaned_data.get("heure_fin")
        if debut and fin and debut >= fin:
            raise ValidationError("L'heure de fin doit être après l'heure de début.")
        return cleaned_data


# ============================================================
# 10. FORMULAIRE EXAMEN
# ============================================================
class ExamenForm(forms.ModelForm):
    class Meta:
        model = Examen
        fields = ["matiere", "date", "duree", "salle"]
        widgets = {
            "matiere": forms.TextInput(attrs={"class": "form-control"}),
            "date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "duree": forms.TextInput(attrs={"class": "form-control", "placeholder": "2h"}),
            "salle": forms.TextInput(attrs={"class": "form-control"}),
        }

    def clean_date(self):
        date = self.cleaned_data.get("date")
        from django.utils import timezone
        if date and date < timezone.now().date():
            raise ValidationError("La date de l'examen ne peut pas être passée.")
        return date


# ============================================================
# 11. FORMULAIRE DE RECHERCHE / FILTRE
# ============================================================
class EtudiantSearchForm(forms.Form):
    """Formulaire de recherche et filtrage des étudiants."""

    q = forms.CharField(
        required=False,
        label="Rechercher",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Nom, prénom ou matricule...",
        }),
    )
    filiere = forms.ModelChoiceField(
        queryset=Filiere.objects.all(),
        required=False,
        empty_label="Toutes les filières",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    niveau = forms.ChoiceField(
        choices=[("", "Tous les niveaux")] + Etudiant.Niveau.choices,
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    statut = forms.ChoiceField(
        choices=[("", "Tous les statuts")] + Etudiant.Statut.choices,
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )