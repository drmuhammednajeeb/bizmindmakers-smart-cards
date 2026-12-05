from django.shortcuts import render


def home_page(request):
    return render(request, "cards/home.html")


def workspace_page(request, tenant_slug):
    return render(request, "cards/workspace.html", {"tenant_slug": tenant_slug})


def public_card_page(request, slug):
    return render(request, "cards/public_card.html", {"card_slug": slug})
