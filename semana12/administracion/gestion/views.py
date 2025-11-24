from rest_framework import status
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView, CreateAPIView, DestroyAPIView
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from .models import Evento, Participante, Participacion #Usuario
from .serializers import EventoSerializer, ParticipanteSerializer, ParticipacionSerializer #UsuarioSerializer
#from boto3 import session
from os import environ
from datetime import datetime

# @api_view(['POST'])
# def registro(request):
#     print(request.data)
#     serializador= UsuarioSerializer(data=request.data)
#     if serializador.is_valid():
#         print(serializador.validated_data)
#         nombre = serializador.validated_data.get('nombre')
#         correo = serializador.validated_data.get('correo')
#         apellido = serializador.validated_data.get('apellido')
#         password = serializador.validated_data.get('password')
#         tipoUsuario = serializador.validated_data.get('tipoUsuario')

#         nuevoUsuario = Usuario(nombre=nombre, correo=correo, apellido=apellido, tipoUsuario=tipoUsuario)
#         nuevoUsuario.set_password(password)
#         nuevoUsuario.save()
#         return Response(data={
#             'message':'Usuario registrado exitosamente'
#         }, status=status.HTTP_201_CREATED)
#     else:
#         return Response(data={
#             'message':'Error al crear',
#             'content': serializador.errors
#         }, status=status.HTTP_400_BAD_REQUEST)
    
# @api_view(['GET'])
# @permission_classes([IsAuthenticated])
# def usuario(request):
#     print(request.auth)
#     print(request.user)
#     usuarioActual = request.user
#     serializador = UsuarioSerializer(instance = usuarioActual)


#     return Response(data={
#         'content': serializador.data
#     })

class GestionEventos(ListCreateAPIView):
    queryset = Evento.objects.all()
    serializer_class = EventoSerializer

    def list(self, request):
        fecha = request.query_params.get('fecha', None)
        search = request.query_params.get('search', None)

        params = {}

        if fecha:
            params['fecha__date'] = fecha

        if search:
            params['nombre__icontains'] = search

        eventos = Evento.objects.filter(**params)

        serializer = EventoSerializer(eventos, many=True)

        return Response({
            'message': 'Eventos encontrados',
            'content': serializer.data
        })
    # def list(self, request):
    # fecha = request.query_params.get('fecha')
    # search = request.query_params.get('search')

    # params = {}

    # # Si se envía fecha (YYYY-MM-DD), filtramos por fecha del DateTime
    # if fecha:
    #     params['fecha__date'] = fecha

    # # Si se envía search, lo agregamos al diccionario
    # if search:
    #     params['nombre__icontains'] = search

    # # Aplicamos TODOS los filtros de una sola vez
    # eventos = Evento.objects.filter(**params)

    # serializer = EventoSerializer(eventos, many=True)

    # return Response({
    #     'message': 'Eventos encontrados',
    #     'content': serializer.data
    # })


class GestionEvento(RetrieveUpdateDestroyAPIView):
    queryset = Evento.objects.all()
    serializer_class = EventoSerializer

class GestionParticipantes(ListCreateAPIView):
    queryset = Participante.objects.all()
    serializer_class = ParticipanteSerializer

class GestionParticipante(RetrieveUpdateDestroyAPIView):
    queryset = Participante.objects.all()
    serializer_class = ParticipanteSerializer

@api_view(['POST'])
def crearParticipacion(request):
    serializer = ParticipacionSerializer(data=request.data)
    if serializer.is_valid():
        evento = serializer.validated_data.get('evento')
        participante = serializer.validated_data.get('participante')
        participacionEncontrada = Participacion.objects.filter(evento=evento,participante=participante).first()
        if participacionEncontrada:
            return Response({
            'message':'Participacion ya existe',
        }, status=status.HTTP_405_METHOD_NOT_ALLOWED)

        serializer.save()

        return Response({
            'message':'Creacion exitosa',
            'content' : serializer.data
        })
        
    else:
        return Response({
            'message':'Error crear participacion',
            'content' : serializer.errors
        })

class GestionParticipacion(DestroyAPIView):
    queryset = Participacion.objects.all()
    serializer_class = ParticipacionSerializer


@api_view(['GET'])
def obtenerParticipaciones(request,id):
    eventoEncontrado = Evento.objects.filter(id=id).first()
    if eventoEncontrado:
        participaciones = Participacion.objects.filter(evento=eventoEncontrado.id)
        resultado = ParticipanteSerializer(instance=[p.participante for p in participaciones], many=True)
        print(resultado)
        return Response(data={
                'message': 'Los participantes son',
                'content': resultado.data
            })
    else:
        return Response({
            'message':'Evento no existe'
        })
    
class GestionParticipaciones(APIView):
    #permission_classes = [IsAuthenticatedOrReadOnly, EsAdmin]
    def get(self, request, pk):
        participantes = Participante.objects.filter(id=pk).all()
        resultado=ParticipanteSerializer(instance=participantes, many=True)
        return Response(data={
            'message': 'Los categorias son',
            'content': resultado.data
        })
        
# class GestionParticipante(APIView):
#     #permission_classes = [IsAuthenticatedOrReadOnly, EsAdmin]
#     def post(self, request,pk):
#         serializador = ParticipanteSerializer(data=request.data)
#         if serializador.is_valid():
#             nuevaCategoria = Categoria(**serializador.validated_data)
#             nuevaCategoria.save()

#             resultado = CategoriaSerializer(instance=nuevaCategoria)
#             return Response(data={
#                 'message': 'Categoria creada exitosamente',
#                 'content': resultado.data
#             }, status=status.HTTP_201_CREATED)
#         else:
#             return Response(data={
#                 'message': 'Error al crear categoria',
#                 'content': serializador.error
#             }, status=status.HTTP_400_BAD_REQUEST)