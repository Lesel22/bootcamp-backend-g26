from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework import status
from .permissions import EsAdmin, EsPersonal, EsUsuario, EsAdminOrPersonal
from .models import Usuario, Categoria, Prestamo, Libro
from .serializers import UsuarioSerializer, CategoriaSerializer, PrestamoSerializer, LibroSerializer
from rest_framework.views import APIView
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView, RetrieveAPIView
from rest_framework.exceptions import ValidationError

@api_view(['POST'])
def registro(request):
    print(request.data)
    serializador= UsuarioSerializer(data=request.data)
    if serializador.is_valid():
        print(serializador.validated_data)
        nombre = serializador.validated_data.get('nombre')
        correo = serializador.validated_data.get('correo')
        #apellido = serializador.validated_data.get('apellido')
        password = serializador.validated_data.get('password')
        tipoUsuario = serializador.validated_data.get('tipoUsuario')
        
        #nuevoUsuario = Usuario(nombre=nombre, correo=correo, apellido=apellido)
        nuevoUsuario = Usuario(nombre=nombre, correo=correo, tipoUsuario=tipoUsuario)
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
    
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def usuario(request):
    print(request.auth)
    print(request.user)
    usuarioActual = request.user
    serializador = UsuarioSerializer(instance = usuarioActual)


    return Response(data={
        'content': serializador.data
    })

class GestionCategorias(APIView):
    permission_classes = [IsAuthenticatedOrReadOnly, EsAdmin]
    def get(self, request):
        categorias = Categoria.objects.all()
        resultado=CategoriaSerializer(instance=categorias, many=True)
        return Response(data={
            'message': 'Los categorias son',
            'content': resultado.data
        })
    def post(self, request):
        serializador = CategoriaSerializer(data=request.data)
        if serializador.is_valid():
            nuevaCategoria = Categoria(**serializador.validated_data)
            nuevaCategoria.save()

            resultado = CategoriaSerializer(instance=nuevaCategoria)
            return Response(data={
                'message': 'Categoria creada exitosamente',
                'content': resultado.data
            }, status=status.HTTP_201_CREATED)
        else:
            return Response(data={
                'message': 'Error al crear categoria',
                'content': serializador.error
            }, status=status.HTTP_400_BAD_REQUEST)
        
class GestionCategoria(APIView):
    def get(self,request,id):
        categoriaEncontrada = Categoria.objects.filter(id=id).first()
        if not categoriaEncontrada:
            return Response(data={
                'message':'Categoria no Encontrada'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = CategoriaSerializer(instance=categoriaEncontrada)

        return Response(data={
            'message': 'Categoria Encontrada',
            'content': serializer.data
        })
    def put(self,request,id):
        categoriaEncontrada = Categoria.objects.filter(id=id).first()
        if not categoriaEncontrada:
            return Response(data={
                'message':'Categoria no Encontrada'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializador = CategoriaSerializer(data=request.data)

        if serializador.is_valid():
            categoriaEncontrada.nombre = serializador.validated_data.get('nombre')
            categoriaEncontrada.save()
            resultado = CategoriaSerializer(instance=categoriaEncontrada)
            return Response(data={
                'message': 'Categoria actualizada exitosamente',
                'content': resultado.data
            })
        else:
            return Response(data={
                'message': 'Error al actualizar categoria',
                'content': serializador.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
    def delete(self,request,id):
        categoriaEncontrada = Categoria.objects.filter(id=id).first()
        if not categoriaEncontrada:
            return Response(data={
                'message':'Categoria no Encontrada'
            }, status=status.HTTP_404_NOT_FOUND)
        
        Categoria.objects.filter(id=id).delete()

        return Response(data={
            'message': 'Categoria eliminada exitosamente'
        })
    
class GestionCategoriasGenerica(ListCreateAPIView):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, EsAdmin]

class GestionCategoriaGenerica(RetrieveUpdateDestroyAPIView):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, EsAdmin]

    def destroy(self, request,pk): #Alteracion manual de la api delete(destroy)
        categoriaEncontrada = Categoria.objects.filter(id=pk).first()
        if not categoriaEncontrada:
            return Response(data={
                'message':'Categoria no Encontrada'
            }, status=status.HTTP_404_NOT_FOUND)
        
        Categoria.objects.filter(id=pk).delete()

        return Response(data={
            'message': 'Categoria eliminada exitosamente'
        })
    
class GestionPrestamosGenerico(ListCreateAPIView):
    queryset = Prestamo.objects.all()
    serializer_class = PrestamoSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, EsAdminOrPersonal]

    def perform_create(self, serializer):
        usuario_destino = serializer.validated_data.get('usuarioId')

        # Validar que solo se preste a usuarios tipo "Usuario"
        if usuario_destino.tipoUsuario != '2':
            raise ValidationError("No se puede realizar un préstamo a un Admin o Personal.")

        serializer.save()


    # def perform_create(self, request): #Alteracion manual de la api delete(destroy)
    #   serializer = self.get_serializer(data=request.data)  
    #   if serializer.is_valid():
    #         print(serializer.validated_data)
    #         usuario = serializer.validated_data.get('usuarioId')
    #         print(usuario)
    #         print(type(usuario))
    #         print(usuario.tipoUsuario)
    #         print(type(usuario.tipoUsuario))
    #         # if usuario.tipoUsuario != "2":
    #         #     print("inside")
    #         #     return Response(data={
    #         #         'message':'Usuario no es de tipo Usuario'
    #         #     }, status=status.HTTP_404_NOT_FOUND)

    #         # nuevoPrestamo = Prestamo(**serializer.validated_data)
    #         # nuevoPrestamo.save()
    #         #serializer.save()

    #         # resultado = CategoriaSerializer(instance=nuevoPrestamo)
    #         return Response(data={
    #             'message': 'Prestamo creado exitosamente',
    #             'content': "resultado.data"
    #         })
    #     else:
    #         return Response(data={
    #             'message': 'Error al crear prestamo',
    #             'content': "serializer.error"
    #         }, status=status.HTTP_400_BAD_REQUEST)

class GestionPrestamoGenerico(RetrieveAPIView):
    queryset = Prestamo.objects.all()
    serializer_class = PrestamoSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, EsUsuario]

    def retrieve(self, request,pk): #Alteracion manual de la api delete(destroy)
 
        prestamoEncontrado = Prestamo.objects.filter(id=pk).first()

        if not prestamoEncontrado:
            return Response(data={
                'message':'Prestamo no Encontrada'
            }, status=status.HTTP_404_NOT_FOUND)
        
        usuario = request.user.id
        print(usuario)
        print(prestamoEncontrado.usuarioId.id)
        if request.user.tipoUsuario == '2' and prestamoEncontrado.usuarioId.id != usuario:
        #if prestamoEncontrado.usuarioId.id != usuario:
            return Response(data={
                'message':'El prestamo no pertenece a tu usuario'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = PrestamoSerializer(instance=prestamoEncontrado)

        return Response(data={
            'message': 'Prestamo Encontrada',
            'content': serializer.data
        })

class GestionLibrosGenerico(ListCreateAPIView):
    queryset = Libro.objects.all()
    serializer_class = LibroSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, EsAdmin]
