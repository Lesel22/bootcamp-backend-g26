from django.shortcuts import render
from .models import Notas

# Create your views here.
def mostrarNotas(request):
    notas = Notas.objects.all()
    print(notas)
    return render(request=request, template_name='mostrar_notas.html', context={'notas':notas})