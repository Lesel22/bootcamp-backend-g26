from rest_framework import serializers
from rest_framework.serializers import ModelSerializer
from .models import Evento, Participante, Participacion, Usuario, Imagen

class UsuarioSerializer(ModelSerializer):
    class Meta:
        model = Usuario
        exclude = ['groups', 'user_permissions','is_staff', 'is_active', 'is_superuser', 'last_login']
        extra_kwargs = {
            'password': {'write_only': True}
        }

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

class ImagenSerializer(serializers.ModelSerializer):
    class Meta:
        model = Imagen
        fields = '__all__' 
    
class RutaFirmadaSerializer(serializers.Serializer):
    key = serializers.CharField(required=True)
    contentType = serializers.CharField(required=True)
