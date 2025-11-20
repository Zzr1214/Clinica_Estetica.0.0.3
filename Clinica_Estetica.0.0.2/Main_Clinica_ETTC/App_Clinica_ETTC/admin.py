# App_Clinica_ETTC/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Producto, Colaborador
from .models import Producto, Colaborador, Cliente
from .models import VentaServicio, ItemConsumido

# ===============================================
# 1. CONFIGURACIÓN DEL MODELO COLABORADOR (ROLES)
# ===============================================

# Definimos una clase Inline para mostrar el perfil Colaborador 
# directamente en la página de edición del Usuario (User) de Django.
class ColaboradorInline(admin.StackedInline):
    model = Colaborador
    can_delete = False
    verbose_name_plural = 'Perfil de Colaborador'
    fields = ('rol',) # Solo mostramos el campo 'rol' para edición

# Registro independiente de Colaborador (admin completo)
@admin.register(Colaborador)
class ColaboradorAdmin(admin.ModelAdmin):
    """Configuración para el modelo Colaborador."""
    
    # Campos que se muestran en la lista
    list_display = ('user', 'rol', 'get_email', 'get_username')
    
    # Permite filtrar por rol
    list_filter = ('rol',)
    
    # Permite buscar por nombre de usuario o email
    search_fields = ('user__username', 'user__email', 'user__first_name', 'user__last_name')
    
    # Campos de solo lectura
    readonly_fields = ('user',)
    
    def get_email(self, obj):
        return obj.user.email
    get_email.short_description = 'Email'
    
    def get_username(self, obj):
        return obj.user.username
    get_username.short_description = 'Usuario'

# Extendemos el UserAdmin base para incluir el perfil Colaborador.
class UserAdmin(BaseUserAdmin):
    # Añadimos el perfil Colaborador como un Inline
    inlines = (ColaboradorInline,)
    
    # También puedes personalizar la lista de campos para el usuario
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'get_colaborador_rol')
    
    @admin.display(description='Rol')
    def get_colaborador_rol(self, obj):
        """Muestra el rol del colaborador en la lista de usuarios."""
        if hasattr(obj, 'colaborador'):
            return obj.colaborador.rol
        return 'Sin Perfil'
    
# -----------------------------------------------
# 2. CONFIGURACIÓN DEL MODELO PRODUCTO (INVENTARIO)
# -----------------------------------------------

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    """Configuración para el modelo Producto."""
    
    # Campos que se muestran en la lista del Admin
    list_display = ('sku', 'nombre', 'stock_actual', 'stock_minimo', 'precio', 'activo', 'fecha_modificacion', 'stock_bajo_alerta')
    
    # Campos por los que se puede filtrar
    list_filter = ('activo', 'unidad', 'fecha_creacion')
    
    # Campos de búsqueda
    search_fields = ('sku', 'nombre', 'descripcion')
    
    # Campos que son enlaces a la página de edición
    list_display_links = ('sku', 'nombre')
    
    # Campos de solo lectura (no editables)
    readonly_fields = ('fecha_creacion', 'fecha_modificacion')
    
    # Campos a incluir en la alerta de stock
    @admin.display(boolean=True, description='Alerta Stock')
    def stock_bajo_alerta(self, obj):
        """Muestra una alerta si el stock actual es <= al stock mínimo."""
        return obj.stock_actual <= obj.stock_minimo
        
    # Agrupación de campos en la página de edición
    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'sku', 'descripcion', 'imagen', 'activo')
        }),
        ('Control de Inventario y Precios', {
            'fields': ('unidad', 'stock_actual', 'stock_minimo', 'precio')
        }),
        ('Tiempos', {
            'fields': ('fecha_creacion', 'fecha_modificacion'),
            'classes': ('collapse',), # Oculta esta sección por defecto
        }),
    )



# -----------------------------------------------
# 3. CONFIGURACIÓN DEL MODELO CLIENTE (HU12, HU14, HU16)
# -----------------------------------------------

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    """Configuración para el modelo Cliente."""
    
    # Muestra los campos clave y la lógica de negocio (cumpleaños) en la lista
    list_display = (
        'nombreCliente', 
        'rut', 
        'fechaNacimiento', 
        'numeroContacto', 
        'email', 
        'activo', 
        'es_su_cumpleanos' # Muestra si es su cumpleaños hoy (Lógica HU16)
    )
    
    # Permite buscar rápidamente por nombre y RUT
    search_fields = ('nombreCliente', 'rut', 'numeroContacto')
    
    # Permite filtrar por estado (Activo/Inactivo)
    list_filter = ('activo',)
    
    # Campos que son enlaces a la página de edición
    list_display_links = ('nombreCliente', 'rut')


# ===============================================
# 4. REGISTRO FINAL DE MODELOS
# ===============================================

# Desregistramos el modelo User base
admin.site.unregister(User)
# Registramos nuestro UserAdmin personalizado
admin.site.register(User, UserAdmin)

# Registrar VentaServicio y sus items para que aparezcan en el Admin (Agenda)
class ItemConsumidoInline(admin.TabularInline):
    model = ItemConsumido
    extra = 0


@admin.register(VentaServicio)
class VentaServicioAdmin(admin.ModelAdmin):
    list_display = ('id', 'cliente', 'get_colaborador_user', 'fecha_registro', 'monto_total', 'descuento_aplicado')
    list_filter = ('descuento_aplicado', 'fecha_registro')
    search_fields = ('cliente__nombreCliente', 'colaborador__user__username')
    inlines = (ItemConsumidoInline,)

    def get_colaborador_user(self, obj):
        return obj.colaborador.user.username if obj.colaborador and obj.colaborador.user else '-'
    get_colaborador_user.short_description = 'Colaborador'