from rest_framework import status
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView, CreateAPIView, DestroyAPIView
from rest_framework.views import APIView
from rest_framework.decorators import api_view
from .models import Evento, Participante, Participacion, Usuario, Imagen
from .serializers import EventoSerializer, ParticipanteSerializer, ParticipacionSerializer, UsuarioSerializer, RutaFirmadaSerializer, ImagenSerializer
from boto3 import session
from os import environ
from datetime import datetime
import json

@api_view(['POST'])
def registro(request):
    print(request.data)
    serializador= UsuarioSerializer(data=request.data)
    if serializador.is_valid():
        print(serializador.validated_data)
        nombre = serializador.validated_data.get('nombre')
        correo = serializador.validated_data.get('correo')
        apellido = serializador.validated_data.get('apellido')
        password = serializador.validated_data.get('password')
        tipoUsuario = serializador.validated_data.get('tipoUsuario')

        nuevoUsuario = Usuario(nombre=nombre, correo=correo, apellido=apellido, tipoUsuario=tipoUsuario)
        nuevoUsuario.set_password(password)
        nuevoUsuario.save()
        return Response(data={
            'message':'Usuario registrado exitosamente'
        }, status=status.HTTP_201_CREATED)
    else:
        return Response(data={
            'message':'Error al crear',
            'content': serializador.errors
        }, status=status.HTTP_400_BAD_REQUEST)

class GestionEventos(ListCreateAPIView):
    queryset = Evento.objects.all()
    serializer_class = EventoSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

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
    
    def create(self, request):
        # 1. Construir el serializer con los datos enviados
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # 3. Guardar el evento (puedes añadir lógica extra aquí)
        serializer.save()

        # 4. Construir respuesta personalizada
        return Response({
            "message": "Evento creado con éxito",
            "content": serializer.data
        }, status=status.HTTP_201_CREATED)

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
        
@api_view(['POST'])
def crearRutaFirmadaArchivo(request):
    serializer = RutaFirmadaSerializer(data=request.data)
    if serializer.is_valid():
        s3 = session.Session(
            aws_access_key_id=environ.get('S3_ACCESS_KEY'),
            aws_secret_access_key=environ.get('S3_SECRET_KEY'),
            region_name=environ.get('S3_REGION')
        ).client('s3')

        url = s3.generate_presigned_url(
            ClientMethod='put_object',
            Params={
                "Bucket" : environ.get('S3_BUCKET'),
                "Key" : serializer.validated_data.get("key"),
                "ContentType" : serializer.validated_data.get("contentType")
            },
            ExpiresIn=600)

        return Response({
            'content': url
        })
    else:
        return Response({
            'message':'Error al generar la url firmada',
            'content' : serializer.errors
        })
    
class GestionImagenes(APIView):
    def post(self, request):
        serializer = ImagenSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(data={
                'message': 'Imagen creado exitosamente',
                'content': serializer.data
            }, status=status.HTTP_200_OK)
        else:
            return Response(data={
                'message': 'Error al crear Imagen',
                'content': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
@api_view(['POST'])
def crearRutaFirmadaImagen(request):
    archivo = request.FILES.get('imagen')
    metadata_raw = request.data.get('data')
    print(metadata_raw)
    data = json.loads(metadata_raw)
    print(data)

    serializer = ImagenSerializer(data=data)
    if serializer.is_valid():
        serializer.save()
        s3 = session.Session(
            aws_access_key_id=environ.get('S3_ACCESS_KEY'),
            aws_secret_access_key=environ.get('S3_SECRET_KEY'),
            region_name=environ.get('S3_REGION')
        ).client('s3')

        # url = s3.generate_presigned_url(
        #     ClientMethod='put_object',
        #     Params={
        #         "Bucket" : environ.get('S3_BUCKET'),
        #         "Key" : archivo.name,
        #         "ContentType" : archivo.content_type
        #     },
        #     ExpiresIn=600)
        s3.upload_fileobj(
                archivo,
                environ.get('S3_BUCKET'),
                f"{str(serializer.validated_data.get('evento').id)}/{archivo.name}",
                #f"{serializer.path if serializer.path is not None else ''}{archivo.name}",
                #archivo.name,
                ExtraArgs={'ContentType': archivo.content_type}
            )

        return Response({
            'message': "Imagen subida con exito",
            'content': serializer.data
        })
    else:
        return Response({
            'message':'Error al subir imagen',
            'content' : serializer.errors
        })
        
class GestionImagen(APIView):
    def get(self, request, evento):
        archivoEncontrado = Imagen.objects.filter(evento=evento).first()
        if not archivoEncontrado:
            Response(data={
                'message': 'Imagen no encontrado'
            }, status=status.HTTP_400_BAD_REQUEST)

        s3 = session.Session(
            aws_access_key_id=environ.get('S3_ACCESS_KEY'),
            aws_secret_access_key=environ.get('S3_SECRET_KEY'),
            region_name=environ.get('S3_REGION')
        ).client('s3')

        url = s3.generate_presigned_url(
                ClientMethod='get_object',
                Params={
                "Bucket" : environ.get('S3_BUCKET'),
                "Key" : f"{str(archivoEncontrado.evento.id)}/{archivoEncontrado.path if archivoEncontrado.path is not None else ''}{archivoEncontrado.key}.{archivoEncontrado.extension}"
                },
                ExpiresIn=3600
        )
        return Response(data={
            'url': url,
            'key': archivoEncontrado.key
        })
    
    def delete(self, request, evento):
        archivoEncontrado = Imagen.objects.filter(evento=evento).first()
        if not archivoEncontrado:
            Response(data={
                'message': 'Imagen no encontrado'
            }, status=status.HTTP_400_BAD_REQUEST)

        archivoEncontrado.delete()

        s3 = session.Session(
            aws_access_key_id=environ.get('S3_ACCESS_KEY'),
            aws_secret_access_key=environ.get('S3_SECRET_KEY'),
            region_name=environ.get('S3_REGION')
        ).client('s3')

        url = s3.delete_object(
            Bucket = environ.get('S3_BUCKET'),
            Key = f"{str(archivoEncontrado.evento.id)}/{archivoEncontrado.path if archivoEncontrado.path is not None else ''}{archivoEncontrado.key}.{archivoEncontrado.extension}"
        )
        return Response(data={
            'message': "Imagen eliminado exitosamente"
        })
