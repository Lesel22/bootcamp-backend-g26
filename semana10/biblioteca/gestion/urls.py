from django.urls import path
from .views import (registro, 
                    usuario, 
                    GestionCategorias, 
                    GestionCategoria, 
                    GestionCategoriasGenerica,
                    GestionCategoriaGenerica,
                    GestionPrestamosGenerico,
                    GestionPrestamoGenerico,
                    GestionLibrosGenerico)
from rest_framework_simplejwt.views import TokenObtainPairView

urlpatterns = [
    path('registro/', registro),
    path('login/', TokenObtainPairView.as_view()),
    path('perfil', usuario),
    path('categorias', GestionCategorias.as_view()),
    path('categoria/<id>', GestionCategoria.as_view()),
    path('categoria-generic', GestionCategoriasGenerica.as_view()),
    path('categoria-generic/<pk>', GestionCategoriaGenerica.as_view()),
    path('prestamos-generic', GestionPrestamosGenerico.as_view()),
    path('prestamo-generic/<pk>', GestionPrestamoGenerico.as_view()),
    path('libros-generic', GestionLibrosGenerico.as_view())
]