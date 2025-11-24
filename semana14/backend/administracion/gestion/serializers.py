from rest_framework import serializers
from rest_framework.serializers import ModelSerializer
from .models import Evento, Participante, Participacion, Usuario
from .utils import generar_url_firmada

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
        #exclude = ['imagen']
        fields = '__all__'

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # Agregar un campo temporal
        data['imagen'] = generar_url_firmada(instance) if instance.imagen else None
        return data

class ParticipanteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Participante
        fields = '__all__'

class ParticipacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Participacion
        fields = '__all__' 

    
class RutaFirmadaSerializer(serializers.Serializer):
    key = serializers.CharField(required=True)
    contentType = serializers.CharField(required=True)
