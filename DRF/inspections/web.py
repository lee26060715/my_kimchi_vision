from django.shortcuts import render


def login_page(request):
    return render(request, "login.html")

def signup_page(request):
    return render(request, "signup.html")

def inspection_page(request):
    return render(request, "inspection.html")

def inspections_page(request):
    return render(request, "inspections.html")

def dashboard_page(request):
    return render(request, "dashboard.html")