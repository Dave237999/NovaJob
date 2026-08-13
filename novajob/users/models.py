from django.db import models
from django.contrib.auth.models import AbstractUser
import uuid

class User(AbstractUser):
    # L'email ne doit PAS être unique pour autoriser jusqu'à 3 comptes avec la même adresse
    email = models.EmailField(unique=False, blank=False, null=False)
    
    ROLE_CHOICES = (
        ('recruteur', 'Recruteur'),
        ('candidat', 'Candidat'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='candidat')
    
    # Champ pour identifier l'administrateur de l'application NovaJob uniquement
    is_app_admin = models.BooleanField(default=False)
    
    photo = models.ImageField(upload_to='profils/', blank=True, null=True)
    bio = models.TextField(blank=True, null=True, help_text="Présentation de l'entreprise")
    
    # Numéro de téléphone
    telephone = models.CharField(max_length=20, blank=True, null=True)

    def save(self, *args, **kwargs):
        # Si le username n'est pas défini, on en génère un unique basé sur l'email et un identifiant aléatoire
        if not self.username and self.email:
            base_username = self.email.split('@')[0]
            self.username = f"{base_username}_{uuid.uuid4().hex[:6]}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.email} ({self.role})"

class ProfilCandidat(models.Model):
    # Lien unique : 1 utilisateur = 1 profil candidat
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profil_candidat')
    titre_professionnel = models.CharField(max_length=100, help_text="Ex: Développeur Python, Comptable...")
    telephone = models.CharField(max_length=20, blank=True, null=True)
    cv = models.FileField(upload_to='cvs/', blank=True, null=True) # Un simple PDF suffit pour le MVP
    bio = models.TextField(blank=True, null=True, help_text="Racontez brièvement votre parcours")

    def __str__(self):
        return f"Profil de {self.user.username}"