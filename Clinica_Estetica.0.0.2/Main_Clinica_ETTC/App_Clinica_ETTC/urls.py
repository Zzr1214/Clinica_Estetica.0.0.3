from . import views
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from django.contrib.auth.views import LoginView

urlpatterns = [
    # Rutas Base
    path('', views.inicio, name="inicio"),
    path('nosotros/', views.nosotros, name="nosotros"),
    
    # Rutas de Autenticación
    path('login/', LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', views.exit, name='exit'), 
    
    # ------------------- Rutas para la gestión de productos -------------------
    # NOTA: Estas vistas usan <int:id> en la URL, que es consistente con tus funciones.
    path('productos/', views.productos, name="productos"),
    # Alias histórico: algunos templates usan 'producto_list'
    path('productos/', views.productos, name="producto_list"),
    path('productos/crear/', views.crear, name="producto_create"),
    path('productos/editar/<int:id>/', views.editar, name="producto_edit"), 
    path('productos/eliminar/<int:id>/', views.eliminar, name="producto_delete"),

    # ------------------- Rutas para la gestión de clientes -------------------
    # NOTA: Estas vistas usan <int:pk> en la URL.
    path('clientes/inicio/', views.cliente_index, name="cliente_index"),
    path('clientes/', views.cliente_list, name="cliente_list"),
    path('clientes/crear/', views.cliente_create, name="cliente_create"), 
    path('clientes/editar/<int:pk>/', views.cliente_edit, name="cliente_edit"), 
    path('clientes/eliminar/<int:pk>/', views.cliente_delete, name="cliente_delete"),
    
    # ------------------- Rutas para la AGENDA (VentaServicio CRUD) -------------------
    
    # 1. CREAR CITA (Actúa como la "creación" de la Agenda)
    path('servicios/registro/', views.servicio_registro_view, name='servicio_registro'),
    # Página ligera para agendar (solo cliente, colaborador, fecha)
    path('agenda/crear/', views.agenda_create, name='agenda_create'),
    # CRUD colaboradores (solo admin)
    path('colaboradores/', views.colaborador_list, name='colaborador_list'),
    path('colaboradores/crear/', views.colaborador_create, name='colaborador_create'),
    path('colaboradores/editar/<int:pk>/', views.colaborador_edit, name='colaborador_edit'),
    path('colaboradores/eliminar/<int:pk>/', views.colaborador_delete, name='colaborador_delete'),
    
    # 2. LISTAR CITA (Agenda principal)
    path('agenda/', views.agenda_list, name="agenda_list"), 
    # Página de detalle donde se seleccionan productos/servicios y se calcula total
    path('agenda/detalles/<int:pk>/', views.agenda_detalles, name='agenda_detalles'),
    
    # 3. EDITAR CITA (Para ver el detalle y advertencia de edición)
    path('agenda/editar/<int:pk>/', views.agenda_edit, name="agenda_edit"),
    
    # 4. ELIMINAR/CANCELAR CITA
    path('agenda/eliminar/<int:pk>/', views.agenda_delete, name="agenda_delete"),
    
    # 5. CONFIRMACIÓN (Resultado de la creación)
    path('servicios/confirmacion/<int:pk>/', views.venta_confirmacion, name='venta_confirmacion'),
] 

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)