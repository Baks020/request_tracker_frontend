from django.shortcuts import render

def dashboard(request):
    # Example: render a template called "analytics/dashboard.html"
    return render(request, "analytics/dashboard.html", {})
def reports(request):
    return render(request, "analytics/reports.html", {})