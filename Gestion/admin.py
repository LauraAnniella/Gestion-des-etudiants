from django.contrib import admin

# Register your models here.
# gestion/admin.py


from django.utils.html import format_html
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.db.models import Count, Avg
from .models import (
    Etudiant, Filiere, Inscription, Note, Absence,
    Paiement, Enseignant, Cours, EmploiTemps, Examen
)


# ============================================================
# ADMIN SITE — En-tête personnalisé
# ============================================================
admin.site.site_header = "EduManager — Administration"
admin.site.site_title = "EduManager Admin"
admin.site.index_title = "Gestion des étudiants"


# ============================================================
# 1. ADMIN FILIÈRE
# ============================================================
@admin.register(Filiere)
class FiliereAdmin(admin.ModelAdmin):
    list_display = ("code", "nom", "responsable", "nb_etudiants_affiche", "detail_link")
    search_fields = ("code", "nom", "responsable")
    ordering = ("nom",)
    list_per_page = 20

    @admin.display(description=_("Nb étudiants"))
    def nb_etudiants_affiche(self, obj):
        """Compte réel des étudiants liés."""
        count = obj.etudiants.count()
        return format_html(
            '<span style="background:#dbeafe;color:#1e40af;'
            'padding:3px 10px;border-radius:10px;font-weight:bold;">{}</span>',
            count
        )

    @admin.display(description=_("Actions"))
    def detail_link(self, obj):
    # Utilise les métadonnées du modèle → fonctionne quel que soit le nom de l'app
        meta = Etudiant._meta
        url = reverse(
            f"admin:{meta.app_label}_{meta.model_name}_changelist"
        ) + f"?filiere__id__exact={obj.id}"
        return format_html('<a class="button" href="{}">Voir étudiants</a>', url)

# ============================================================
# 2. INLINE : NOTES DANS ÉTUDIANT
# ============================================================
class NoteInline(admin.TabularInline):
    model = Note
    extra = 1
    fields = ("matiere", "note", "semestre")
    classes = ("collapse",)


class AbsenceInline(admin.TabularInline):
    model = Absence
    extra = 0
    fields = ("date", "matiere", "motif")
    classes = ("collapse",)


class PaiementInline(admin.TabularInline):
    model = Paiement
    extra = 0
    fields = ("montant", "type", "date", "statut")
    classes = ("collapse",)


class InscriptionInline(admin.StackedInline):
    model = Inscription
    extra = 0
    fields = ("filiere", "annee", "statut")
    classes = ("collapse",)


# ============================================================
# 3. ADMIN ÉTUDIANT
# ============================================================
@admin.register(Etudiant)
class EtudiantAdmin(admin.ModelAdmin):
    list_display = (
        "matricule", "nom_complet_affiche", "filiere",
        "niveau", "moyenne_affiche", "statut_badge", "date_inscription",
    )
    list_filter = ("filiere", "niveau", "statut", "date_inscription")
    search_fields = ("matricule", "nom", "prenom", "email")
    ordering = ("nom", "prenom")
    list_per_page = 25
    list_select_related = ("filiere",)  # Optimisation requêtes

    inlines = [InscriptionInline, NoteInline, AbsenceInline, PaiementInline]

    fieldsets = (
        (_("Identité"), {
            "fields": ("matricule", "nom", "prenom")
        }),
        (_("Scolarité"), {
            "fields": ("filiere", "niveau", "moyenne", "statut")
        }),
        (_("Contact"), {
            "fields": ("email", "telephone"),
            "classes": ("collapse",)
        }),
        (_("Métadonnées"), {
            "fields": ("date_inscription",),
            "classes": ("collapse",)
        }),
    )
    readonly_fields = ("date_inscription",)

    actions = ["marquer_actif", "marquer_boursier", "marquer_difficulte"]

    # ---------- AFFICHAGE ----------

    @admin.display(description=_("Étudiant"), ordering="nom")
    def nom_complet_affiche(self, obj):
        return f"{obj.prenom} {obj.nom}"

    @admin.display(description=_("Moyenne"), ordering="moyenne")
    def moyenne_affiche(self, obj):
        if obj.moyenne is None:
            return "—"
        color = "#10b981" if obj.moyenne >= 10 else "#ef4444"
        return format_html(
            '<strong style="color:{};">{}/20</strong>',
            color, obj.moyenne
        )

    @admin.display(description=_("Statut"))
    def statut_badge(self, obj):
        colors = {
            "actif": ("#d1fae5", "#065f46"),
            "boursier": ("#dbeafe", "#1e40af"),
            "difficulte": ("#fee2e2", "#991b1b"),
            "attente": ("#fef3c7", "#92400e"),
        }
        bg, fg = colors.get(obj.statut, ("#e2e8f0", "#334155"))
        return format_html(
            '<span style="background:{};color:{};padding:3px 10px;'
            'border-radius:10px;font-weight:600;font-size:12px;">{}</span>',
            bg, fg, obj.get_statut_display()
        )

    # ---------- ACTIONS GROUPÉES ----------

    @admin.action(description=_("Marquer comme Actif"))
    def marquer_actif(self, request, queryset):
        n = queryset.update(statut=Etudiant.Statut.ACTIF)
        self.message_user(request, f"{n} étudiant(s) marqué(s) Actif.")

    @admin.action(description=_("Marquer comme Boursier"))
    def marquer_boursier(self, request, queryset):
        n = queryset.update(statut=Etudiant.Statut.BOURSIER)
        self.message_user(request, f"{n} étudiant(s) marqué(s) Boursier.")

    @admin.action(description=_("Marquer comme En difficulté"))
    def marquer_difficulte(self, request, queryset):
        n = queryset.update(statut=Etudiant.Statut.DIFFICULTE)
        self.message_user(request, f"{n} étudiant(s) marqué(s) En difficulté.")

    # ---------- OPTIMISATION ----------

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("filiere")


# ============================================================
# 4. ADMIN INSCRIPTION
# ============================================================
@admin.register(Inscription)
class InscriptionAdmin(admin.ModelAdmin):
    list_display = ("id", "etudiant", "filiere", "annee", "statut_badge")
    list_filter = ("filiere", "annee", "statut")
    search_fields = ("etudiant__nom", "etudiant__prenom", "etudiant__matricule")
    autocomplete_fields = ("etudiant", "filiere")
    list_select_related = ("etudiant", "filiere")

    @admin.display(description=_("Statut"))
    def statut_badge(self, obj):
        colors = {
            "valide": ("#d1fae5", "#065f46"),
            "attente": ("#fef3c7", "#92400e"),
            "refuse": ("#fee2e2", "#991b1b"),
        }
        bg, fg = colors.get(obj.statut, ("#e2e8f0", "#334155"))
        return format_html(
            '<span style="background:{};color:{};padding:3px 10px;'
            'border-radius:10px;font-weight:600;">{}</span>',
            bg, fg, obj.get_statut_display()
        )


# ============================================================
# 5. ADMIN NOTE
# ============================================================
@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ("etudiant", "matiere", "note_affiche", "semestre")
    list_filter = ("semestre", "matiere")
    search_fields = ("etudiant__nom", "etudiant__prenom", "matiere")
    autocomplete_fields = ("etudiant",)
    list_select_related = ("etudiant",)

    @admin.display(description=_("Note"), ordering="note")
    def note_affiche(self, obj):
        color = "#10b981" if obj.note >= 10 else "#ef4444"
        return format_html('<strong style="color:{};">{}/20</strong>', color, obj.note)


# ============================================================
# 6. ADMIN ABSENCE
# ============================================================
@admin.register(Absence)
class AbsenceAdmin(admin.ModelAdmin):
    list_display = ("etudiant", "date", "matiere", "motif")
    list_filter = ("motif", "date", "matiere")
    search_fields = ("etudiant__nom", "etudiant__prenom", "matiere")
    autocomplete_fields = ("etudiant",)
    date_hierarchy = "date"
    list_select_related = ("etudiant",)


# ============================================================
# 7. ADMIN PAIEMENT
# ============================================================
@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = ("etudiant", "montant_affiche", "type", "date", "statut_badge")
    list_filter = ("statut", "type", "date")
    search_fields = ("etudiant__nom", "etudiant__prenom", "etudiant__matricule")
    autocomplete_fields = ("etudiant",)
    date_hierarchy = "date"
    list_select_related = ("etudiant",)

    @admin.display(description=_("Montant"), ordering="montant")
    def montant_affiche(self, obj):
        return format_html('<strong>{} €</strong>', f"{obj.montant:,.2f}")

    @admin.display(description=_("Statut"))
    def statut_badge(self, obj):
        colors = {
            "paye": ("#d1fae5", "#065f46"),
            "attente": ("#fef3c7", "#92400e"),
            "retard": ("#fee2e2", "#991b1b"),
        }
        bg, fg = colors.get(obj.statut, ("#e2e8f0", "#334155"))
        return format_html(
            '<span style="background:{};color:{};padding:3px 10px;'
            'border-radius:10px;font-weight:600;">{}</span>',
            bg, fg, obj.get_statut_display()
        )


# ============================================================
# 8. ADMIN ENSEIGNANT
# ============================================================
@admin.register(Enseignant)
class EnseignantAdmin(admin.ModelAdmin):
    list_display = ("id", "nom", "matiere", "email", "nb_cours")   # ← sans "telephone"
    search_fields = ("nom", "matiere", "email")
    ordering = ("nom",)

    @admin.display(description=_("Cours"))
    def nb_cours(self, obj):
        return obj.cours.count()      # ← méthode bien définie

# ============================================================
# 9. ADMIN COURS
# ============================================================
@admin.register(Cours)
class CoursAdmin(admin.ModelAdmin):
    list_display = ("code", "matiere", "filiere", "enseignant", "credits")
    list_filter = ("filiere", "enseignant", "credits")
    search_fields = ("code", "matiere", "enseignant__nom")
    autocomplete_fields = ("filiere", "enseignant")
    list_select_related = ("filiere", "enseignant")


# ============================================================
# 10. ADMIN EMPLOI DU TEMPS
# ============================================================
@admin.register(EmploiTemps)
class EmploiTempsAdmin(admin.ModelAdmin):
    list_display = ("jour", "heure_debut", "heure_fin", "matiere", "salle")
    list_filter = ("jour", "salle")
    search_fields = ("matiere", "salle")
    ordering = ("jour", "heure_debut")


# ============================================================
# 11. ADMIN EXAMEN
# ============================================================
@admin.register(Examen)
class ExamenAdmin(admin.ModelAdmin):
    list_display = ("matiere", "date", "duree", "salle")
    list_filter = ("matiere", "date", "salle")
    search_fields = ("matiere", "salle")
    date_hierarchy = "date"
    ordering = ("date",)


# ============================================================
# 12. DASHBOARD STATS DANS L'ADMIN (optionnel)
# ============================================================
# Pour afficher des stats en haut de l'admin, créez un admin custom :
# from django.contrib.admin import AdminSite
# class CustomAdminSite(AdminSite):
#     def index(self, request, extra_context=None):
#         extra_context = extra_context or {}
#         extra_context["stats"] = {
#             "etudiants": Etudiant.objects.count(),
#             "filieres": Filiere.objects.count(),
#             "notes": Note.objects.count(),
#         }
#         return super().index(request, extra_context)