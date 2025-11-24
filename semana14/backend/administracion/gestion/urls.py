from django.urls import path
from .views import (GestionEventos,
                    GestionEventos2,
                    GestionEvento,
                    GestionEvento2,
                    GestionParticipante,
                    GestionParticipantes,
                    GestionParticipacion,
                    crearParticipacion,
                    GestionParticipaciones2,
                    #GestionParticipaciones,
                    obtenerParticipaciones,
                    registro,
                    # crearRutaFirmadaArchivo,
                    # GestionImagenes,
                    # GestionImagen,
                    # crearRutaFirmadaImagen
                    )  
from rest_framework_simplejwt.views import TokenObtainPairView

urlpatterns = [ 
    path('registro', registro),
    path('login', TokenObtainPairView.as_view()),
    path('eventos', GestionEventos.as_view()),
    path('eventos2', GestionEventos2.as_view()),
    path('evento/<pk>', GestionEvento.as_view()),
    path('evento2/<pk>', GestionEvento2.as_view()),
    path('participantes', GestionParticipantes.as_view()),
    path('participante/<pk>', GestionParticipante.as_view()),
    path('participaciones', crearParticipacion),
    path('participaciones2', GestionParticipaciones2.as_view()),
    #path('participacion/<pk>', GestionParticipacion.as_view()),
    path('evento/<id>/participantes', obtenerParticipaciones),
    # path('crear-url-firmada', crearRutaFirmadaArchivo), 
    # path('imagenes', GestionImagenes.as_view()),
    # path('imagen/<evento>', GestionImagen.as_view()),
    # path('crear-imagen', crearRutaFirmadaImagen), 
]