import re
from django import forms
from .models import OffreEmploi

class OffreEmploiForm(forms.ModelForm):
    class Meta:
        model = OffreEmploi
        fields = ['titre', 'entreprise', 'categorie', 'lieu', 'type_contrat', 'salaire', 'description']
        
        widgets = {
            'titre': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 outline-none',
                'placeholder': 'Ex: Développeur Python Django'
            }),
            'entreprise': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 outline-none',
                'placeholder': 'Ex: NovaJob Inc'
            }),
            'categorie': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 outline-none'
            }),
            'lieu': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 outline-none',
                'placeholder': 'Ex: Douala, Yaoundé, Télétravail...'
            }),
            'type_contrat': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 outline-none'
            }),
            'salaire': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 outline-none',
                'placeholder': 'Ex: 350000 FCFA'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 outline-none',
                'rows': 5,
                'placeholder': 'Décrivez le poste, les responsabilités...'
            }),
        }

    # --- Validation 1 : Titre du poste (Uniquement des lettres et espaces/tirets) ---
    def clean_titre(self):
        titre = self.cleaned_data.get('titre')
        if titre and any(char.isdigit() for char in titre):
            raise forms.ValidationError("Le titre du poste ne doit pas contenir de chiffres.")
        return titre

    # --- Validation 2 : Nom de l'entreprise (Uniquement des lettres et espaces/tirets) ---
    def clean_entreprise(self):
        entreprise = self.cleaned_data.get('entreprise')
        if entreprise and any(char.isdigit() for char in entreprise):
            raise forms.ValidationError("Le nom de l'entreprise ne doit pas contenir de chiffres.")
        return entreprise

    # --- Validation 3 : Salaire (Obligation d'avoir au moins un chiffre) ---
    def clean_salaire(self):
        salaire = self.cleaned_data.get('salaire')
        if salaire:
            if not re.search(r'\d', salaire):
                raise forms.ValidationError("Le salaire doit contenir au moins un chiffre (ex: 350 000 FCFA).")
        return salaire