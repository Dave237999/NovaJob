from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import PasswordChangeForm
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import redirect, render
from .forms import CandidatInscriptionForm, RecruteurInscriptionForm, ProfilCandidatForm, ProfilRecruteurForm, CodeVerificationForm
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
import random
from jobs.models import OffreEmploi, Candidature


User = get_user_model()

def detail_candidat(request, user_id):
    """Affiche les informations d'un candidat"""
    candidat = get_object_or_404(User, id=user_id)

    return render(
        request,
        "users/detail_candidat.html",
        {
            "candidat": candidat,
        },
    )

def detail_recruteur(request, user_id):
    """Affiche les informations publiques d'un recruteur"""
    recruteur = get_object_or_404(User, id=user_id, role="recruteur")

    # Si vous avez une relation avec ses offres publiées :
    offres = recruteur.offres.all()  # Adaptez selon le related_name de votre ForeignKey s'il existe

    return render(
        request,
        "users/detail_recruteur.html",
        {
            "recruteur": recruteur,
            "offres": offres,
        },
    )


# Vue Unifiée de Gestion du Profil (Candidat, Recruteur, Administrateur)
@login_required
def modifier_profil(request):
    """Gestion centralisée du profil pour tous les utilisateurs (Informations, Photo, CV et Mot de passe)"""
    user = request.user
    
    # Sélectionner le formulaire de profil selon le rôle ou le statut de l'utilisateur
    if user.is_superuser or user.is_staff:
        # Les administrateurs utilisent le formulaire recruteur ou un formulaire standard adapté
        FormProfilClass = ProfilRecruteurForm
        template_name = "users/profil_recruteur.html"
    elif getattr(user, "role", "") == "candidat":
        FormProfilClass = ProfilCandidatForm
        template_name = "users/profil_candidat.html"
    else:
        FormProfilClass = ProfilRecruteurForm
        template_name = "users/profil_recruteur.html"

    form_profil = FormProfilClass(instance=user)
    form_password = PasswordChangeForm(user=user)

    if request.method == "POST":
        # 1. Traitement de la modification du Mot de Passe
        if "changer_password" in request.POST:
            form_password = PasswordChangeForm(
                user=user, data=request.POST
            )
            if form_password.is_valid():
                updated_user = form_password.save()
                update_session_auth_hash(request, updated_user)
                messages.success(
                    request, "Votre mot de passe a été modifié avec succès !"
                )
                return redirect("modifier_profil")
            else:
                messages.error(
                    request, "Veuillez corriger les erreurs du mot de passe."
                )

        # 2. Traitement de la modification du Profil
        elif "modifier_profil" in request.POST:
            form_profil = FormProfilClass(
                request.POST, request.FILES, instance=user
            )
            if form_profil.is_valid():
                form_profil.save()
                messages.success(
                    request, "Votre profil a été mis à jour avec succès !"
                )
                return redirect("modifier_profil")

    return render(
        request,
        template_name,
        {
            "form_profil": form_profil,
            "form_password": form_password,
        },
    )


# Tableau de bord Administrateur
@user_passes_test(lambda u: u.is_superuser or u.is_staff)
def dashboard_super_admin(request):
    """Tableau de bord de gestion des utilisateurs pour les administrateurs"""
    users = User.objects.all().order_by('-date_joined')
    
    # Gestion de la suppression d'un utilisateur
    if request.method == "POST" and "delete_user_id" in request.POST:
        user_to_delete_id = request.POST.get("delete_user_id")
        user_to_delete = get_object_or_404(User, id=user_to_delete_id)
        
        # Interdiction absolue pour un admin secondaire de supprimer un super-utilisateur
        if user_to_delete.is_superuser and not request.user.is_superuser:
            messages.error(request, "Sécurité : Vous ne pouvez pas supprimer le super-administrateur principal.")
            return redirect("dashboard_super_admin")
        
        # Cas 1 : L'utilisateur connecté est le Super Administrateur
        if request.user.is_superuser:
            if user_to_delete == request.user:
                messages.error(request, "Vous ne pouvez pas supprimer votre propre compte.")
            else:
                user_to_delete.delete()
                messages.success(request, f"L'utilisateur {user_to_delete.username} a été supprimé avec succès.")
        
        # Cas 2 : L'utilisateur connecté est un Administrateur Secondaire
        else:
            if user_to_delete.is_superuser or user_to_delete.is_staff:
                messages.error(request, "Un administrateur secondaire ne peut pas supprimer un autre administrateur.")
            elif user_to_delete == request.user:
                messages.error(request, "Vous ne pouvez pas supprimer votre propre compte.")
            else:
                user_to_delete.delete()
                messages.success(request, f"L'utilisateur {user_to_delete.username} a été supprimé avec succès.")
            
        return redirect("dashboard_super_admin")

    # Gestion de la promotion d'un utilisateur en administrateur secondaire
    if request.method == "POST" and "promote_user_id" in request.POST:
        if not request.user.is_superuser:
            messages.error(request, "Seul le super-administrateur principal peut nommer de nouveaux administrateurs.")
            return redirect("dashboard_super_admin")

        user_to_promote_id = request.POST.get("promote_user_id")
        user_to_promote = get_object_or_404(User, id=user_to_promote_id)
        
        user_to_promote.is_staff = True
        user_to_promote.is_superuser = False
        user_to_promote.save()
        
        # Envoi de l'e-mail de notification de promotion
        if user_to_promote.email:
            sujet = "Promotion : Administrateur Secondaire sur NovaJob"
            message = (
                f"Bonjour {user_to_promote.username},\n\n"
                "Vous venez d'être nommé administrateur secondaire de la plateforme NovaJob "
                "par le groupe NovaJob.\n\n"
                "Vous pouvez dès à présent vous connecter pour accéder à votre espace d'administration.\n\n"
                "L'équipe NovaJob"
            )
            try:
                send_mail(
                    sujet,
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                    [user_to_promote.email],
                    fail_silently=False,
                )
            except Exception as e:
                pass
        
        messages.success(request, f"L'utilisateur {user_to_promote.username} est désormais administrateur secondaire et un e-mail lui a été envoyé.")
        return redirect("dashboard_super_admin")

    # Gestion de la révocation des droits d'administrateur (Réservé au Super Administrateur)
    if request.method == "POST" and "revoke_user_id" in request.POST:
        if not request.user.is_superuser:
            messages.error(request, "Seul le super-administrateur principal peut révoquer des droits d'administration.")
            return redirect("dashboard_super_admin")

        user_to_revoke_id = request.POST.get("revoke_user_id")
        user_to_revoke = get_object_or_404(User, id=user_to_revoke_id)
        
        if user_to_revoke == request.user:
            messages.error(request, "Vous ne pouvez pas révoquer vos propres droits.")
        elif user_to_revoke.is_superuser:
            messages.error(request, "Impossible de révoquer le super-administrateur principal.")
        else:
            user_to_revoke.is_staff = False
            user_to_revoke.is_superuser = False
            user_to_revoke.save()
            
            # Envoi de l'e-mail de notification de révocation
            if user_to_revoke.email:
                sujet = "Révocation de vos droits d'administration - NovaJob"
                message = (
                    f"Bonjour {user_to_revoke.username},\n\n"
                    "Nous vous informons que vos droits d'administrateur secondaire sur la plateforme NovaJob "
                    "ont été révoqués par le super-administrateur.\n\n"
                    "L'équipe NovaJob"
                )
                try:
                    send_mail(
                        sujet,
                        message,
                        settings.DEFAULT_FROM_EMAIL,
                        [user_to_revoke.email],
                        fail_silently=False,
                    )
                except Exception as e:
                    pass

            messages.success(request, f"Les droits d'administrateur de {user_to_revoke.username} ont été révoqués et un e-mail de notification lui a été envoyé.")
            
        return redirect("dashboard_super_admin")

    return render(
        request,
        "users/dashboard_super_admin.html",
        {
            "users": users,
        },
    )


# Nouvelles Vues pour l'Accueil Administrateur (Offres et Candidatures)
@user_passes_test(lambda u: u.is_superuser or u.is_staff)
def accueil_administrateur(request):
    """Page d'accueil admin : liste toutes les offres d'emploi et le nombre de candidats"""
    offres = OffreEmploi.objects.all().order_by('-date_publication')
    return render(
        request,
        "users/accueil_administrateur.html",
        {
            "offres": offres,
        },
    )

@user_passes_test(lambda u: u.is_superuser or u.is_staff)
def detail_offre_admin(request, offre_id):
    """Affiche les détails d'une offre et la liste des candidats ayant postulé"""
    offre = get_object_or_404(OffreEmploi, id=offre_id)
    candidatures = offre.candidatures.select_related('candidat').all()
    return render(
        request,
        "users/detail_offre_admin.html",
        {
            "offre": offre,
            "candidatures": candidatures,
        },
    )


# Vue d'inscription dynamique (Candidat / Recruteur)
def inscription(request):
    """Étape 1 : Formulaire d'inscription et envoi du code"""
    role = request.GET.get("role", "candidat")
    FormClass = RecruteurInscriptionForm if role == "recruteur" else CandidatInscriptionForm

    if request.method == "POST":
        form = FormClass(request.POST)
        if form.is_valid():
            # 1. Générer un code à 6 chiffres
            code_verification = str(random.randint(100000, 999999))

            # 2. Sauvegarder les données, le rôle et le code en session
            request.session["inscription_data"] = form.cleaned_data
            request.session["inscription_role"] = role
            request.session["verification_code"] = code_verification

            # 3. Envoyer l'email avec le code
            email_destinataire = form.cleaned_data.get("email")
            sujet = "Votre code de vérification - NovaJob"
            message = f"Bonjour,\n\nVoici votre code de vérification pour finaliser votre inscription sur NovaJob : {code_verification}\n\nCe code est confidentiel."

            try:
                send_mail(
                    sujet,
                    message,
                    None,
                    [email_destinataire],
                    fail_silently=False,
                )
                messages.info(
                    request,
                    f"Un code de vérification a été envoyé à {email_destinataire}.",
                )
                return redirect("verifier_code")
            except Exception as e:
                messages.error(
                    request,
                    "Erreur lors de l'envoi de l'email. Vérifiez votre adresse ou réessayez.",
                )
    else:
        form = FormClass()

    return render(request, "users/inscription.html", {"form": form, "role": role})


def verifier_code(request):
    """Étape 2 : Saisie et validation du code à 6 chiffres"""
    inscription_data = request.session.get("inscription_data")
    role = request.session.get("inscription_role", "candidat")
    code_attendu = request.session.get("verification_code")

    # Si pas de données en session, rediriger vers l'inscription
    if not inscription_data or not code_attendu:
        messages.warning(
            request, "Veuillez d'abord remplir le formulaire d'inscription."
        )
        return redirect("inscription")

    FormClass = RecruteurInscriptionForm if role == "recruteur" else CandidatInscriptionForm

    if request.method == "POST":
        form = CodeVerificationForm(request.POST)
        if form.is_valid():
            code_saisi = form.cleaned_data.get("code")

            if code_saisi == code_attendu:
                # 1. Le code est bon -> Créer réellement l'utilisateur
                user_form = FormClass(inscription_data)
                if user_form.is_valid():
                    user = user_form.save()

                    # 2. Nettoyer la session
                    del request.session["inscription_data"]
                    del request.session["inscription_role"]
                    del request.session["verification_code"]

                    messages.success(
                        request,
                        "Votre compte a été vérifié et créé avec succès ! Vous pouvez vous connecter.",
                    )
                    return redirect("connexion")
            else:
                form.add_error(
                    "code", "Code incorrect. Veuillez réessayer ou vérifier vos emails."
                )
    else:
        form = CodeVerificationForm()

    return render(request, "users/verifier_code.html", {"form": form})


# Vue de connexion par email (gérant jusqu'à 3 comptes partageant le même email)
def connexion(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        if email and password:
            # Récupérer tous les utilisateurs (jusqu'à 3) associés à cet email
            users = User.objects.filter(email=email)
            authenticated_user = None

            # Tester le mot de passe pour chaque compte trouvé
            for user in users:
                if user.check_password(password):
                    authenticated_user = user
                    break

            if authenticated_user is not None:
                login(request, authenticated_user)
                
                # Redirection spécifique si c'est un administrateur (Superuser ou Staff)
                if authenticated_user.is_superuser or authenticated_user.is_staff:
                    messages.success(request, "Bienvenue sur votre tableau de bord administrateur.")
                    return redirect("accueil_administrateur")
                
                # Gestion du message selon la première connexion ou non
                if not authenticated_user.last_login or authenticated_user.last_login.date() == authenticated_user.date_joined.date():
                    messages.success(request, "Bienvenue, vous êtes connecté avec succès.")
                else:
                    name_display = getattr(authenticated_user, 'username', '') or getattr(authenticated_user, 'nom_entreprise', '') or email
                    messages.success(request, f"Ravi de vous revoir, {name_display} !")
                    
                return redirect("accueil")
            else:
                messages.error(request, "Adresse email ou mot de passe incorrect.")
        else:
            messages.error(request, "Veuillez remplir tous les champs.")

    return render(request, "users/connexion.html")


# Vue de déconnexion
def deconnexion(request):
    logout(request)
    messages.info(request, "Vous avez été déconnecté avec succès.")
    return redirect("accueil")