from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import OffreEmploi, Candidature
from .forms import OffreEmploiForm
from django.db.models import Count


@login_required
def mes_offres(request):
    """ Affiche uniquement les offres publiées par le recruteur connecté """
    if getattr(request.user, 'role', '') != 'recruteur':
        return redirect('accueil')
    
    offres = OffreEmploi.objects.filter(recruteur=request.user).order_by('-id')
    return render(request, 'jobs/mes_offres.html', {'offres': offres})


@login_required
def supprimer_offre(request, offre_id):
    """ Permet au recruteur de supprimer l'une de ses offres """
    if getattr(request.user, 'role', '') != 'recruteur':
        return redirect('accueil')

    offre = get_object_or_404(OffreEmploi, id=offre_id, recruteur=request.user)
    offre.delete()
    messages.success(request, "L'offre d'emploi a été supprimée avec succès !")
    return redirect('mes_offres')


@login_required
def creer_offre(request):
    """ Permet aux recruteurs de publier une nouvelle offre """
    if getattr(request.user, 'role', '') != 'recruteur':
        return redirect('accueil')

    if request.method == 'POST':
        form = OffreEmploiForm(request.POST)
        if form.is_valid():
            offre = form.save(commit=False)
            offre.recruteur = request.user
            offre.save()
            messages.success(request, "L'offre d'emploi a été publiée avec succès !")
            return redirect('accueil')
    else:
        form = OffreEmploiForm()

    return render(request, 'jobs/creer_offre.html', {'form': form})


def page_accueil(request):
    """ Vue dynamique pour la page d'accueil NovaJob """
    
    # 1. CAS DU RECRUTEUR (Uniquement ses propres offres)
    if request.user.is_authenticated and getattr(request.user, 'role', '') == 'recruteur':
        mes_offres = OffreEmploi.objects.filter(recruteur=request.user).annotate(
            nb_candidatures=Count('candidatures')
        ).order_by('-id')

        return render(request, 'accueil_recruteur.html', {
            'mes_offres': mes_offres,
            'total_offres': mes_offres.count(),
        })

    # Compter dynamiquement les offres par catégorie pour les autres
    counts = OffreEmploi.objects.values('categorie').annotate(total=Count('id'))
    cat_counts = {item['categorie']: item['total'] for item in counts}
    total_offres = OffreEmploi.objects.count()

    # 2. CAS DU CANDIDAT
    if request.user.is_authenticated and getattr(request.user, 'role', '') == 'candidat':
        offres_recentes = OffreEmploi.objects.all().order_by('-id')
        
        return render(request, 'jobs/accueil_candidat.html', {
            'offres': offres_recentes,
            'cat_counts': cat_counts,
            'total_offres': total_offres,
        })

    # 3. CAS VISITEUR
    offres_recentes = OffreEmploi.objects.all().order_by('-id')[:6]
    return render(request, 'accueil.html', {
        'offres': offres_recentes,
        'cat_counts': cat_counts,
        'total_offres': total_offres,
    })


def liste_offres(request):
    """ Affiche la liste filtrable des offres d'emploi avec support du mode sombre """
    try:
        offres = OffreEmploi.objects.filter(est_active=True).order_by('-id')
    except Exception:
        offres = OffreEmploi.objects.all().order_by('-id')

    q = request.GET.get('q', '').strip()
    cat = request.GET.get('categorie', '').strip()
    contrat = request.GET.get('contrat', '').strip()
    region = request.GET.get('region', '').strip()

    if q:
        offres = offres.filter(titre__icontains=q)
    if cat:
        offres = offres.filter(categorie=cat)
    if contrat:
        offres = offres.filter(type_contrat=contrat)
    if region:
        offres = offres.filter(lieu=region)

    categories_choices = getattr(OffreEmploi, 'CATEGORIE_CHOICES', [])
    contrat_choices = getattr(OffreEmploi, 'TYPE_CONTRAT_CHOICES', [])
    region_choices = getattr(OffreEmploi, 'REGION_CHOICES', [])

    categorie_nom = ""
    for code, nom in categories_choices:
        if code == cat:
            categorie_nom = nom
            break

    context = {
        'offres': offres,
        'categories': categories_choices,
        'types_contrat': contrat_choices,
        'regions': region_choices,
        'cat_selectionnee': cat,
        'categorie_nom': categorie_nom,
        'query_q': q,
        'contrat_selectionne': contrat,
        'region_selectionnee': region,
        'total_offres': offres.count(),
    }
    return render(request, 'jobs/offres.html', context)


@login_required
def voir_candidatures(request, offre_id):
    """ Affiche les candidatures reçues pour une offre spécifique """
    if getattr(request.user, 'role', '') != 'recruteur':
        return redirect('accueil')

    offre = get_object_or_404(OffreEmploi, id=offre_id, recruteur=request.user)

    if hasattr(offre, 'candidatures'):
        candidatures = offre.candidatures.all().order_by('-id')
    else:
        candidatures = offre.candidature_set.all().order_by('-id')

    return render(request, 'jobs/voir_candidatures.html', {
        'offre': offre,
        'candidatures': candidatures,
    })


@login_required
def postuler(request, offre_id):
    """ Permet à un candidat de postuler à une offre d'emploi """
    if getattr(request.user, "role", "") != "candidat":
        messages.error(request, "Seuls les candidats peuvent postuler aux offres.")
        return redirect("accueil")

    offre = get_object_or_404(OffreEmploi, id=offre_id)

    deja_postule = Candidature.objects.filter(
        offre=offre, candidat=request.user
    ).exists()

    if deja_postule:
        messages.warning(request, "Vous avez déjà postulé à cette offre !")
        return redirect("detail_offre", pk=offre_id)

    if request.method == "POST":
        message_motivation = request.POST.get("message", "").strip()
        fichier_cv = request.FILES.get("cv")

        if not message_motivation:
            messages.error(request, "La lettre ou message de motivation est obligatoire.")
            return render(request, "jobs/postuler.html", {"offre": offre, "message": message_motivation})

        if not fichier_cv:
            messages.error(request, "Vous devez joindre votre CV au format PDF.")
            return render(request, "jobs/postuler.html", {"offre": offre, "message": message_motivation})

        if not fichier_cv.name.lower().endswith(".pdf"):
            messages.error(request, "Le fichier CV doit être exclusivement au format PDF.")
            return render(request, "jobs/postuler.html", {"offre": offre, "message": message_motivation})

        Candidature.objects.create(
            offre=offre,
            candidat=request.user,
            lettre_motivation=message_motivation,
            cv=fichier_cv,
        )

        messages.success(request, "Votre candidature a été envoyée avec succès !")
        return redirect("accueil")

    return render(request, "jobs/postuler.html", {"offre": offre})


def detail_offre(request, pk):
    """ Affiche la fiche détaillée d'une offre """
    offre = get_object_or_404(OffreEmploi, pk=pk)

    nom_entreprise = getattr(
        offre,
        "nom_entreprise",
        getattr(
            offre,
            "entreprise",
            getattr(offre.recruteur, "nom_entreprise", None),
        ),
    )
    if not nom_entreprise:
        nom_entreprise = offre.recruteur.get_full_name() or offre.recruteur.username

    date_pub = getattr(
        offre,
        "date_publication",
        getattr(
            offre,
            "date_creation",
            getattr(offre, "created_at", getattr(offre, "date", None)),
        ),
    )

    return render(
        request,
        "jobs/detail_offre.html",
        {
            "offre": offre,
            "nom_entreprise": nom_entreprise,
            "date_pub": date_pub,
        },
    )
@login_required
def publier_offre(request):
    # Logique pour publier une offre ici
    return render(request, 'jobs/publier_offre.html')