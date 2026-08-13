import re
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

User = get_user_model()

class ProfilCandidatForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email', 'telephone', 'bio', 'photo']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
                'placeholder': 'Votre prénom'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
                'placeholder': 'Votre nom'
            }),
            'username': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
                'placeholder': 'Votre pseudo'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
                'placeholder': 'votre@email.com'
            }),
            'telephone': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
                'placeholder': '6xxxxxxxx'
            }),
            'bio': forms.Textarea(attrs={
                'rows': 4,
                'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
                'placeholder': 'Racontez brièvement votre parcours...'
            }),
            'photo': forms.FileInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none'
            }),
        }


class ProfilRecruteurForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'telephone', 'bio', 'photo']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
                'placeholder': "Nom de l'entreprise ou d'utilisateur"
            }),
            'email': forms.EmailInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
                'placeholder': 'votre@email.com'
            }),
            'telephone': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
                'placeholder': '6xxxxxxxx'
            }),
            'bio': forms.Textarea(attrs={
                'rows': 4,
                'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
                'placeholder': "Présentation de l'entreprise..."
            }),
            'photo': forms.FileInput(attrs={
                'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none'
            }),
        }


class RecruteurInscriptionForm(UserCreationForm):
    nom_entreprise = forms.CharField(
        label="Nom de l'entreprise",
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
            'placeholder': "Nom de l'entreprise"
        })
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
            'placeholder': 'votre@email.com'
        })
    )
    telephone = forms.CharField(
        label="Numéro de téléphone",
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
            'placeholder': '6xxxxxxxx'
        })
    )
    ville = forms.ChoiceField(
        choices=[
            ('', 'Sélectionnez une région'),
            ('Adamaoua', 'Adamaoua'),
            ('Centre', 'Centre'),
            ('Est', 'Est'),
            ('Extrême-Nord', 'Extrême-Nord'),
            ('Littoral', 'Littoral'),
            ('Nord', 'Nord'),
            ('Nord-Ouest', 'Nord-Ouest'),
            ('Ouest', 'Ouest'),
            ('Sud', 'Sud'),
            ('Sud-Ouest', 'Sud-Ouest'),
        ],
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none'
        }),
        label="Ville de résidence"
    )
    password1 = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
            'placeholder': 'Au moins 8 caractères'
        })
    )
    password2 = forms.CharField(
        label="Confirmation du mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
            'placeholder': 'Confirmez le mot de passe'
        })
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('nom_entreprise', 'email', 'telephone', 'ville')

    def clean_nom_entreprise(self):
        nom = self.cleaned_data.get('nom_entreprise')
        pattern = r'^[A-Z][a-zA-Z]{2,}'
        if not re.match(pattern, nom):
            raise ValidationError("Le nom de l'entreprise doit commencer par une lettre majuscule et contenir au moins 3 lettres avant de pouvoir contenir un chiffre.")
        return nom

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email and User.objects.filter(email=email).count() >= 3:
            raise ValidationError("Cette adresse email a déjà été utilisée pour le nombre maximal de 3 comptes.")
        return email

    def clean_telephone(self):
        tel = self.cleaned_data.get('telephone')
        pattern = r'^6\d{8}$'
        if not re.match(pattern, tel):
            raise ValidationError("Le numéro de téléphone doit contenir exactement 9 chiffres et commencer par 6.")
        return tel

    def clean_password1(self):
        password = self.cleaned_data.get('password1')
        if len(password) < 8:
            raise ValidationError("Le mot de passe doit contenir au moins 8 caractères.")
        return password

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', "Les deux mots de passe ne correspondent pas.")
        return cleaned_data


class CandidatInscriptionForm(UserCreationForm):
    username = forms.CharField(
        label="Nom d'utilisateur",
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
            'placeholder': 'Votre nom d\'utilisateur'
        })
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
            'placeholder': 'votre@email.com'
        })
    )
    telephone = forms.CharField(
        label="Numéro de téléphone",
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
            'placeholder': '6xxxxxxxx'
        })
    )
    ville = forms.ChoiceField(
        choices=[
            ('', 'Sélectionnez une région'),
            ('Adamaoua', 'Adamaoua'),
            ('Centre', 'Centre'),
            ('Est', 'Est'),
            ('Extrême-Nord', 'Extrême-Nord'),
            ('Littoral', 'Littoral'),
            ('Nord', 'Nord'),
            ('Nord-Ouest', 'Nord-Ouest'),
            ('Ouest', 'Ouest'),
            ('Sud', 'Sud'),
            ('Sud-Ouest', 'Sud-Ouest'),
        ],
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none'
        }),
        label="Ville de résidence"
    )
    password1 = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
            'placeholder': 'Au moins 8 caractères'
        })
    )
    password2 = forms.CharField(
        label="Confirmation du mot de passe",
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none',
            'placeholder': 'Confirmez le mot de passe'
        })
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'telephone', 'ville')

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email and User.objects.filter(email=email).count() >= 3:
            raise ValidationError("Cette adresse email a déjà été utilisée pour le nombre maximal de 3 comptes.")
        return email

    def clean_telephone(self):
        tel = self.cleaned_data.get('telephone')
        pattern = r'^6\d{8}$'
        if not re.match(pattern, tel):
            raise ValidationError("Le numéro de téléphone doit contenir exactement 9 chiffres et commencer par 6.")
        return tel

    def clean_password1(self):
        password = self.cleaned_data.get('password1')
        if len(password) < 8:
            raise ValidationError("Le mot de passe doit contenir au moins 8 caractères.")
        return password

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', "Les deux mots de passe ne correspondent pas.")
        return cleaned_data


class CodeVerificationForm(forms.Form):
    code = forms.CharField(
        max_length=6,
        min_length=6,
        widget=forms.TextInput(
            attrs={
                "class": "w-full text-center tracking-widest px-4 py-3 rounded-lg bg-slate-950 border border-slate-800 text-slate-100 focus:ring-2 focus:ring-blue-500 outline-none fw-bold fs-3",
                "placeholder": "123456",
                "autocomplete": "off",
                "maxlength": "6",
            }
        ),
        label="Code de vérification",
    )