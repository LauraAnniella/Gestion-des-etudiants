# gestion/models.py

from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator


# ============================================================
# 1. FILIÈRE
# ============================================================
class Filiere(models.Model):
    """Filière / département d'enseignement."""

    code = models.CharField(
        _("code"),
        max_length=20,
        unique=True,
        validators=[RegexValidator(
            regex=r"^[A-Z0-9\-]+$",
            message="Le code doit être en majuscules (A-Z, 0-9, -).",
        )],
    )
    nom = models.CharField(_("nom"), max_length=100)
    responsable = models.CharField(_("responsable"), max_length=100, blank=True)
    nb_etudiants = models.PositiveIntegerField(_("nombre d'étudiants"), default=0)
    description = models.TextField(_("description"), blank=True)
    date_creation = models.DateTimeField(_("date de création"), auto_now_add=True)

    class Meta:
        verbose_name = _("Filière")
        verbose_name_plural = _("Filières")
        ordering = ["nom"]

    def __str__(self):
        return f"{self.code} — {self.nom}"

    def get_absolute_url(self):
        return reverse("filiere-detail", kwargs={"pk": self.pk})

    @property
    def effectif_reel(self):
        """Nombre réel d'étudiants liés (calculé)."""
        return self.etudiants.count()


# ============================================================
# 2. ENSEIGNANT
# ============================================================
class Enseignant(models.Model):
    """Enseignant / professeur."""

    nom = models.CharField(_("nom"), max_length=100)
    matiere = models.CharField(_("matière principale"), max_length=100, blank=True)
    email = models.EmailField(_("email"), unique=True)
    telephone = models.CharField(_("téléphone"), max_length=20, blank=True)
    date_embauche = models.DateField(_("date d'embauche"), default=timezone.now)

    class Meta:
        verbose_name = _("Enseignant")
        verbose_name_plural = _("Enseignants")
        ordering = ["nom"]

    def __str__(self):
        return self.nom


# ============================================================
# 3. ÉTUDIANT
# ============================================================
class Etudiant(models.Model):
    """Étudiant inscrit dans une filière."""

    class Niveau(models.TextChoices):
        L1 = "L1", _("Licence 1")
        L2 = "L2", _("Licence 2")
        L3 = "L3", _("Licence 3")
        M1 = "M1", _("Master 1")
        M2 = "M2", _("Master 2")

    class Statut(models.TextChoices):
        ACTIF = "actif", _("Actif")
        BOURSIER = "boursier", _("Boursier")
        DIFFICULTE = "difficulte", _("En difficulté")
        ATTENTE = "attente", _("En attente")

    matricule = models.CharField(
        _("matricule"),
        max_length=50,
        unique=True,
        validators=[RegexValidator(
            regex=r"^ETU-\d{4}-\d{3,}$",
            message="Format attendu : ETU-2024-001",
        )],
    )
    nom = models.CharField(_("nom"), max_length=50)
    prenom = models.CharField(_("prénom"), max_length=50)
    filiere = models.ForeignKey(
        Filiere,
        verbose_name=_("filière"),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="etudiants",
    )
    niveau = models.CharField(
        _("niveau"),
        max_length=2,
        choices=Niveau.choices,
        default=Niveau.L1,
    )
    moyenne = models.DecimalField(
        _("moyenne"),
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(20)],
        help_text=_("Moyenne sur 20"),
    )
    statut = models.CharField(
        _("statut"),
        max_length=20,
        choices=Statut.choices,
        default=Statut.ACTIF,
    )
    date_inscription = models.DateField(_("date d'inscription"), auto_now_add=True)
    email = models.EmailField(_("email"), blank=True)
    telephone = models.CharField(_("téléphone"), max_length=20, blank=True)

    class Meta:
        verbose_name = _("Étudiant")
        verbose_name_plural = _("Étudiants")
        ordering = ["nom", "prenom"]
        indexes = [
            models.Index(fields=["matricule"]),
            models.Index(fields=["nom", "prenom"]),
        ]

    def __str__(self):
        return f"{self.matricule} — {self.nom} {self.prenom}"

    def get_absolute_url(self):
        return reverse("etudiant-detail", kwargs={"pk": self.pk})

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"

    @property
    def est_admis(self):
        return self.moyenne is not None and self.moyenne >= 10

    def save(self, *args, **kwargs):
        self.matricule = self.matricule.upper()
        self.nom = self.nom.capitalize()
        self.prenom = self.prenom.capitalize()
        super().save(*args, **kwargs)


# ============================================================
# 4. INSCRIPTION
# ============================================================
class Inscription(models.Model):
    """Inscription d'un étudiant à une filière pour une année."""

    class Statut(models.TextChoices):
        VALIDE = "valide", _("Validée")
        ATTENTE = "attente", _("En attente")
        REFUSE = "refuse", _("Refusée")

    etudiant = models.ForeignKey(
        Etudiant,
        verbose_name=_("étudiant"),
        on_delete=models.CASCADE,
        related_name="inscriptions",
    )
    filiere = models.ForeignKey(
        Filiere,
        verbose_name=_("filière"),
        on_delete=models.PROTECT,
        related_name="inscriptions",
    )
    annee = models.CharField(
        _("année académique"),
        max_length=9,
        validators=[RegexValidator(
            regex=r"^\d{4}-\d{4}$",
            message="Format attendu : 2024-2025",
        )],
    )
    statut = models.CharField(
        _("statut"),
        max_length=20,
        choices=Statut.choices,
        default=Statut.ATTENTE,
    )
    date_inscription = models.DateTimeField(_("date d'inscription"), auto_now_add=True)

    class Meta:
        verbose_name = _("Inscription")
        verbose_name_plural = _("Inscriptions")
        ordering = ["-date_inscription"]
        unique_together = ("etudiant", "filiere", "annee")

    def __str__(self):
        return f"{self.etudiant.nom_complet} — {self.filiere.nom} ({self.annee})"

    def get_absolute_url(self):
        return reverse("inscription-detail", kwargs={"pk": self.pk})


# ============================================================
# 5. COURS / MATIÈRE
# ============================================================
class Cours(models.Model):
    """Cours / matière enseigné(e) dans une filière."""

    code = models.CharField(_("code"), max_length=20, unique=True)
    matiere = models.CharField(_("matière"), max_length=100)
    filiere = models.ForeignKey(
        Filiere,
        verbose_name=_("filière"),
        on_delete=models.CASCADE,
        related_name="cours",
    )
    enseignant = models.ForeignKey(
        Enseignant,
        verbose_name=_("enseignant"),
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="cours",
    )
    credits = models.PositiveIntegerField(
        _("crédits"),
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(30)],
    )
    description = models.TextField(_("description"), blank=True)

    class Meta:
        verbose_name = _("Cours")
        verbose_name_plural = _("Cours")
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} — {self.matiere}"


# ============================================================
# 6. NOTE
# ============================================================
class Note(models.Model):
    """Note d'un étudiant dans une matière."""

    class Semestre(models.TextChoices):
        S1 = "S1", _("Semestre 1")
        S2 = "S2", _("Semestre 2")

    etudiant = models.ForeignKey(
        Etudiant,
        verbose_name=_("étudiant"),
        on_delete=models.CASCADE,
        related_name="notes",
    )
    matiere = models.CharField(_("matière"), max_length=100)
    note = models.DecimalField(
        _("note"),
        max_digits=4,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(20)],
    )
    semestre = models.CharField(
        _("semestre"),
        max_length=2,
        choices=Semestre.choices,
        default=Semestre.S1,
    )
    date_evaluation = models.DateField(_("date d'évaluation"), default=timezone.now)

    class Meta:
        verbose_name = _("Note")
        verbose_name_plural = _("Notes")
        ordering = ["etudiant", "matiere"]
        unique_together = ("etudiant", "matiere", "semestre")

    def __str__(self):
        return f"{self.etudiant.nom_complet} — {self.matiere} : {self.note}/20"

    @property
    def est_validee(self):
        return self.note >= 10


# ============================================================
# 7. ABSENCE
# ============================================================
class Absence(models.Model):
    """Absence d'un étudiant."""

    class Motif(models.TextChoices):
        MALADIE = "maladie", _("Maladie")
        NON_JUSTIFIEE = "non_justifiee", _("Non justifiée")
        RETARD = "retard", _("Retard")
        AUTRE = "autre", _("Autre")

    etudiant = models.ForeignKey(
        Etudiant,
        verbose_name=_("étudiant"),
        on_delete=models.CASCADE,
        related_name="absences",
    )
    date = models.DateField(_("date"), default=timezone.now)
    matiere = models.CharField(_("matière"), max_length=100)
    motif = models.CharField(
        _("motif"),
        max_length=20,
        choices=Motif.choices,
        default=Motif.NON_JUSTIFIEE,
    )
    justificatif = models.FileField(
        _("justificatif"),
        upload_to="justificatifs/",
        blank=True,
        null=True,
    )

    class Meta:
        verbose_name = _("Absence")
        verbose_name_plural = _("Absences")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.etudiant.nom_complet} — {self.date} ({self.get_motif_display()})"


# ============================================================
# 8. PAIEMENT
# ============================================================
class Paiement(models.Model):
    """Paiement de frais de scolarité."""

    class Type(models.TextChoices):
        SCOLARITE = "scolarite", _("Scolarité")
        FRAIS_ANNEXES = "frais_annexes", _("Frais annexes")
        INSCRIPTION = "inscription", _("Inscription")

    class Statut(models.TextChoices):
        PAYE = "paye", _("Payé")
        ATTENTE = "attente", _("En attente")
        RETARD = "retard", _("En retard")

    etudiant = models.ForeignKey(
        Etudiant,
        verbose_name=_("étudiant"),
        on_delete=models.CASCADE,
        related_name="paiements",
    )
    montant = models.DecimalField(
        _("montant (€)"),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    type = models.CharField(
        _("type"),
        max_length=20,
        choices=Type.choices,
        default=Type.SCOLARITE,
    )
    date = models.DateField(_("date"), default=timezone.now)
    statut = models.CharField(
        _("statut"),
        max_length=20,
        choices=Statut.choices,
        default=Statut.PAYE,
    )
    reference = models.CharField(_("référence"), max_length=50, blank=True)

    class Meta:
        verbose_name = _("Paiement")
        verbose_name_plural = _("Paiements")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.etudiant.nom_complet} — {self.montant}€ ({self.get_statut_display()})"


# ============================================================
# 9. EMPLOI DU TEMPS
# ============================================================
class EmploiTemps(models.Model):
    """Créneau d'emploi du temps."""

    class Jour(models.TextChoices):
        LUNDI = "lundi", _("Lundi")
        MARDI = "mardi", _("Mardi")
        MERCREDI = "mercredi", _("Mercredi")
        JEUDI = "jeudi", _("Jeudi")
        VENDREDI = "vendredi", _("Vendredi")
        SAMEDI = "samedi", _("Samedi")

    jour = models.CharField(
        _("jour"),
        max_length=10,
        choices=Jour.choices,
        default=Jour.LUNDI,
    )
    heure_debut = models.TimeField(_("heure de début"))
    heure_fin = models.TimeField(_("heure de fin"))
    matiere = models.CharField(_("matière"), max_length=100)
    salle = models.CharField(_("salle"), max_length=50)
    filiere = models.ForeignKey(
        Filiere,
        verbose_name=_("filière"),
        on_delete=models.CASCADE,
        related_name="emplois",
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = _("Emploi du temps")
        verbose_name_plural = _("Emplois du temps")
        ordering = ["jour", "heure_debut"]

    def __str__(self):
        return f"{self.get_jour_display()} {self.heure_debut}-{self.heure_fin} : {self.matiere}"

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.heure_debut and self.heure_fin and self.heure_debut >= self.heure_fin:
            raise ValidationError(_("L'heure de fin doit être après l'heure de début."))


# ============================================================
# 10. EXAMEN
# ============================================================
class Examen(models.Model):
    """Examen programmé."""

    matiere = models.CharField(_("matière"), max_length=100)
    date = models.DateField(_("date"))
    duree = models.CharField(_("durée"), max_length=20, help_text=_("Ex : 2h, 1h30"))
    salle = models.CharField(_("salle"), max_length=50)
    filiere = models.ForeignKey(
        Filiere,
        verbose_name=_("filière"),
        on_delete=models.CASCADE,
        related_name="examens",
        null=True,
        blank=True,
    )

    class Meta:
        verbose_name = _("Examen")
        verbose_name_plural = _("Examens")
        ordering = ["date"]

    def __str__(self):
        return f"{self.matiere} — {self.date} ({self.salle})"


# ============================================================
# 11. DOCUMENT
# ============================================================
class Document(models.Model):
    """Document lié à un étudiant (bulletin, attestation...)."""

    class Type(models.TextChoices):
        PDF = "pdf", _("PDF")
        WORD = "word", _("Word")
        IMAGE = "image", _("Image")

    nom = models.CharField(_("nom"), max_length=200)
    type = models.CharField(_("type"), max_length=10, choices=Type.choices, default=Type.PDF)
    etudiant = models.ForeignKey(
        Etudiant,
        verbose_name=_("étudiant"),
        on_delete=models.CASCADE,
        related_name="documents",
    )
    fichier = models.FileField(_("fichier"), upload_to="documents/", blank=True, null=True)
    date_ajout = models.DateField(_("date d'ajout"), auto_now_add=True)

    class Meta:
        verbose_name = _("Document")
        verbose_name_plural = _("Documents")
        ordering = ["-date_ajout"]

    def __str__(self):
        return f"{self.nom} ({self.get_type_display()})"


# ============================================================
# 12. RAPPORT
# ============================================================
class Rapport(models.Model):
    """Rapport généré (bilan, statistiques...)."""

    nom = models.CharField(_("nom"), max_length=200)
    periode = models.CharField(_("période"), max_length=50, help_text=_("Ex : 2024, S1 2024"))
    date_creation = models.DateField(_("date de création"), auto_now_add=True)
    fichier = models.FileField(_("fichier"), upload_to="rapports/", blank=True, null=True)

    class Meta:
        verbose_name = _("Rapport")
        verbose_name_plural = _("Rapports")
        ordering = ["-date_creation"]

    def __str__(self):
        return f"{self.nom} ({self.periode})"


# ============================================================
# 13. PARAMÈTRES (singleton)
# ============================================================
class Parametres(models.Model):
    """Paramètres généraux de l'établissement (singleton)."""

    nom_etablissement = models.CharField(_("nom"), max_length=200, default="EduManager")
    annee_academique = models.CharField(_("année académique"), max_length=9, default="2024-2025")
    email_contact = models.EmailField(_("email de contact"), default="contact@edumanager.com")
    telephone = models.CharField(_("téléphone"), max_length=20, blank=True)
    adresse = models.TextField(_("adresse"), blank=True)
    logo = models.ImageField(_("logo"), upload_to="logos/", blank=True, null=True)

    class Meta:
        verbose_name = _("Paramètre")
        verbose_name_plural = _("Paramètres")

    def __str__(self):
        return self.nom_etablissement

    def save(self, *args, **kwargs):
        # Singleton : un seul enregistrement
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj