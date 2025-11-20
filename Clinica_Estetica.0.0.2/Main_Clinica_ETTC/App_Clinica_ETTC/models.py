# ETTC_App/models.py

from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone 
from django.conf import settings # Necesario para vincular el modelo User

# ===============================================
# 1. MODELO DE PERFIL (COLABORADOR)
# ===============================================

class Colaborador(models.Model):
    """
    Extiende al usuario estándar de Django para agregar el campo 'rol', 
    necesario para la gestión de permisos en las plantillas.
    """
    # Definición de los roles
    ROLES = [
        ('Administrador', 'Administrador'),
        ('Recepcionista', 'Recepcionista'),
        ('Estilista', 'Estilista'),
        ('Terapeuta', 'Terapeuta'), 
    ]

    # Vincula al usuario estándar de Django (relación uno a uno)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='colaborador' # Nombre usado en las plantillas: user.colaborador
    )
    
    # Campo que contiene el rol
    rol = models.CharField(
        max_length=20, 
        choices=ROLES, 
        default='Recepcionista', # Rol por defecto para un nuevo colaborador
        verbose_name='Rol del Colaborador'
    )
    
    # Margen/comisión variable por colaborador (opcional, para precios dinámicos)
    margen_comision = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name='Margen/Comisión (%)',
        help_text='Porcentaje adicional al precio base (ej: 10% = 10.00)'
    )
    # Datos de contacto y personales adicionales para el colaborador
    rut = models.CharField(max_length=20, null=True, blank=True, verbose_name='RUT')
    numeroContacto = models.CharField(max_length=30, null=True, blank=True, verbose_name='Teléfono/Contacto')
    direccion = models.CharField(max_length=255, null=True, blank=True, verbose_name='Dirección')
    datos_relevantes = models.TextField(null=True, blank=True, verbose_name='Datos Relevantes')
    
    fecha_ingreso = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Colaborador (Perfil de Usuario)'
        verbose_name_plural = 'Colaboradores (Perfiles de Usuario)'

    def __str__(self):
        if self.margen_comision > 0:
            return f"{self.user.username} ({self.rol}) - {self.margen_comision:.0f}%"
        return f"{self.user.username} ({self.rol})"


# ===============================================
# 2. MODELO DE INVENTARIO (PRODUCTO)
# ===============================================

class Producto(models.Model):
    # --- Identificación y Descripción ---
    sku = models.CharField(
        max_length=50, 
        unique=True, 
        verbose_name='SKU / Código de Barras',
        default='PENDIENTE'
    )
    nombre = models.CharField(max_length=100, verbose_name='Nombre del Producto')
    descripcion = models.TextField(
        null=True, 
        blank=True, 
        verbose_name='Descripción Detallada'
    )
    imagen = models.ImageField(
        upload_to='productos/', 
        null=True, 
        blank=True, 
        verbose_name='Imagen del Producto'
    )
    
    # --- Inventario y Precios ---
    unidad = models.CharField(
        max_length=10, 
        default='unidades', 
        verbose_name='Unidad de Medida'
    )
    
    stock_actual = models.IntegerField(
        default=0, 
        validators=[MinValueValidator(0)], 
        verbose_name='Stock Actual'
    )
    
    stock_minimo = models.IntegerField(
        default=5, 
        validators=[MinValueValidator(0)], 
        verbose_name='Stock Mínimo de Alerta'
    )
    
    precio = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name='Precio de Venta'
    )
    
    # --- Estado y Tiempos ---
    activo = models.BooleanField(
        default=True, 
        verbose_name='Producto Activo'
    )
    
    fecha_creacion = models.DateTimeField(
        default=timezone.now, 
        verbose_name='Fecha de Creación'
    ) 
    fecha_modificacion = models.DateTimeField(auto_now=True) 

    class Meta:
        verbose_name = 'Producto de Inventario'
        verbose_name_plural = 'Productos de Inventario'
        ordering = ['nombre']

    def __str__(self):
        return f"[{self.sku}] {self.nombre}"
    

# ===============================================
# 3. MODELO DE CLIENTE  

from datetime import date
from django.core.validators import RegexValidator

# Validador para un formato de RUT simple (ejemplo)
rut_validator = RegexValidator(r'^[0-9]{7,8}-[0-9Kk]$', 'Ingrese un RUT válido (ej: 12345678-K).')


class Cliente(models.Model):
    """
    Modelo del Cliente con datos clave para el contacto y la lógica de bonificación (HU16).
    """
    # Datos de identificación
    nombreCliente = models.CharField(max_length=100, verbose_name='Nombre Completo')
    rut = models.CharField(
        max_length=12, 
        unique=True, 
        validators=[rut_validator], 
        verbose_name='RUT',
        null=True, blank=True # Temporalmente opcional si no todos lo tienen
    )
    
    # Datos de contacto (HU12)
    numeroContacto = models.CharField(max_length=50, verbose_name='Teléfono/WhatsApp') 
    email = models.EmailField(blank=True, null=True, verbose_name='Correo Electrónico')
    
    # Dato Crítico para la Lógica de Negocio (HU16)
    fechaNacimiento = models.DateField(verbose_name='Fecha de Nacimiento') 
    
    activo = models.BooleanField(default=True, verbose_name='Cliente Activo') # Para dar de baja (HU15)
    
    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['nombreCliente']

    def es_su_cumpleanos(self):
        """Devuelve True si hoy es el cumpleaños del cliente (HU16)."""
        hoy = date.today()
        return (self.fechaNacimiento.day == hoy.day and self.fechaNacimiento.month == hoy.month)
        
    def __str__(self):
        return self.nombreCliente
    

# ===============================================
# 4. MODELO DE SERVICIO (BASE)
# ===============================================

class Servicio(models.Model):
    """Define los servicios base ofrecidos por la clínica (corte, teñir, etc.)."""
    nombre = models.CharField(max_length=100, verbose_name='Nombre del Servicio')
    precio = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        validators=[MinValueValidator(0.0)], 
        verbose_name='Precio Base'
    )
    
    class Meta:
        verbose_name = 'Servicio Base'
        verbose_name_plural = 'Servicios Base'
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} - ${self.precio:,.0f}"

# ===============================================
# 5. VENTA DE SERVICIO (TRANSACCIÓN HU02, HU16)
# ===============================================

class VentaServicio(models.Model):
    """
    Representa la transacción completa y el registro de la cita/servicio finalizado.
    """
    cliente = models.ForeignKey(
        Cliente, 
        on_delete=models.PROTECT, # No se puede borrar el cliente si tiene ventas
        verbose_name='Cliente Atendido'
    ) 
    colaborador = models.ForeignKey(
        Colaborador, 
        on_delete=models.PROTECT, 
        verbose_name='Estilista/Colaborador'
    ) 
    
    # Servicios base realizados (Corte, Coloración, etc.)
    servicios_base = models.ManyToManyField(
        Servicio,
        related_name='ventas_servicios',
        verbose_name='Servicios Realizados',
        help_text='Servicios base (Corte, Coloración, Peinado, etc.)',
        blank=True,
    )
    
    fecha_registro = models.DateTimeField(auto_now_add=True)
    fecha_agendada = models.DateTimeField(
        verbose_name='Fecha y Hora Agendada',
        null=True,
        blank=True,
        help_text='Fecha y hora en que se realiza el servicio'
    )
    
    # Campos que se calculan y guardan en la vista (views.py)
    total_servicios = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_productos = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    descuento_aplicado = models.BooleanField(
        default=False, 
        verbose_name='Descuento Cumpleaños 20%'
    ) 
    monto_total = models.DecimalField(max_digits=10, decimal_places=2, default=0) 

    class Meta:
        verbose_name = 'Venta de Servicio'
        verbose_name_plural = 'Ventas de Servicio'
        ordering = ['-fecha_registro']

    def __str__(self):
        return f"Venta #{self.id} a {self.cliente.nombreCliente}"

# ===============================================
# 6. ITEM CONSUMIDO (DETALLE DE PRODUCTOS HU03, HU04)
# ===============================================

class ItemConsumido(models.Model):
    """
    Detalle de los productos usados en una VentaServicio. 
    Es CRÍTICO para la resta de stock (HU04).
    """
    venta = models.ForeignKey(
        VentaServicio, 
        on_delete=models.CASCADE, 
        related_name='items_consumidos'
    ) 
    producto = models.ForeignKey(
        Producto, 
        on_delete=models.PROTECT, # No se puede borrar el producto si ha sido consumido
        verbose_name='Producto Consumido'
    ) 
    
    # Cantidad que se restará del stock_actual del producto
    cantidad = models.IntegerField(
        validators=[MinValueValidator(1)],
        verbose_name='Cantidad Consumida'
    )
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2) 

    class Meta:
        verbose_name = 'Item Consumido'
        verbose_name_plural = 'Items Consumidos'

    def __str__(self):
        return f"{self.cantidad}x {self.producto.nombre}"