from django.db import models
from django.conf import settings
from django.contrib.auth import get_user_model

User = get_user_model()

class OffreEmploi(models.Model):
    # Les catégories fixes proposées pour les recherches
    CATEGORIE_CHOICES = (
        ('informatique', 'Informatique & Développement'),
        ('marketing', 'Marketing & Communication'),
        ('comptabilite', 'Comptabilité & Finance'),
        ('ressources_humaines', 'Ressources Humaines'),
        ('design', 'Design & Graphisme'),
        ('commercial', 'Commercial & Vente'),
        ('santé', 'Santé & Médical'),
        ('autre', 'Autre'),
    )

    TYPE_CONTRAT_CHOICES = (
        ('CDI', 'CDI'),
        ('CDD', 'CDD'),
        ('Stage', 'Stage'),
        ('Freelance', 'Freelance / Prestation'),
        ('Temps partiel', 'Temps partiel'),
    )

    REGION_CHOICES = (
        ('Douala', 'Douala (Littoral)'),
        ('Yaounde', 'Yaoundé (Centre)'),
        ('Bafoussam', 'Bafoussam (Ouest)'),
        ('Garoua', 'Garoua (Nord)'),
        ('Bamenda', 'Bamenda (Nord-Ouest)'),
        ('Maroua', 'Maroua (Extrême-Nord)'),
        ('Buea', 'Buea (Sud-Ouest)'),
        ('Ngaoundere', 'Ngaoundéré (Adamaoua)'),
        ('Ebolowa', 'Ebolowa (Sud)'),
        ('Bertoua', 'Bertoua (Est)'),
        ('A distance', 'À distance / Télétravail'),
    )

    recruteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='offres')
    titre = models.CharField(max_length=200, verbose_name="Titre du poste / Métier")
    
    # La catégorie devient un champ standard avec des choix fixes
    categorie = models.CharField(max_length=50, choices=CATEGORIE_CHOICES, default='informatique', verbose_name="Catégorie")
    
    entreprise = models.CharField(max_length=100)
    type_contrat = models.CharField(max_length=20, choices=TYPE_CONTRAT_CHOICES, default='CDI')
    lieu = models.CharField(max_length=50, choices=REGION_CHOICES, default='Douala')
    
    description = models.TextField()
    date_publication = models.DateTimeField(auto_now_add=True)
    est_active = models.BooleanField(default=True)
    salaire = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        verbose_name = "Offre d'emploi"
        verbose_name_plural = "Offres d'emploi"

    def __str__(self):
        return f"{self.titre} - {self.entreprise}"


class Candidature(models.Model):
    offre = models.ForeignKey('OffreEmploi', on_delete=models.CASCADE, related_name='candidatures')
    candidat = models.ForeignKey(User, on_delete=models.CASCADE, related_name='candidatures')
    lettre_motivation = models.TextField(blank=True, null=True)
    cv = models.FileField(upload_to='cvs/', blank=True, null=True)
    date_postulation = models.DateTimeField(auto_now_add=True)

    def _str_(self):
        return f"{self.candidat.username} -> {self.offre.titre}"

    class Meta:
        unique_together = ('offre', 'candidat')

    def __str__(self):
        return f"{self.candidat.username} -> {self.offre.titre}"