from rest_framework import serializers
from rest_framework.serializers import ModelSerializer
from .models import Evento, Participante, Participacion, Usuario

# class UsuarioSerializer(ModelSerializer):
#     class Meta:
#         model = Usuario
#         #fields = ['id', 'nombre','correo']
#         #fields = '__all__'
#         exclude = ['groups', 'user_permissions','is_staff', 'is_active', 'is_superuser', 'last_login']
#         extra_kwargs = {
#             'password': {'write_only': True}
#         }

class EventoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Evento
        fields = '__all__'

class ParticipanteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Participante
        fields = '__all__'

class ParticipacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Participacion
        fields = '__all__' 