# ETTC_App/forms.py

from django import forms
from django.forms import inlineformset_factory
from .models import (
    Cliente, Producto, Servicio, VentaServicio, ItemConsumido, Colaborador
)

# -------------------- 1. GESTIÓN DE CLIENTES (HU12, HU14) --------------------

class ClienteForm(forms.ModelForm):
    """
    Formulario para dar de alta y modificar a un cliente.
    """
    class Meta:
        model = Cliente
        fields = [
            'nombreCliente', 
            'rut', 
            'numeroContacto', 
            'email', 
            'fechaNacimiento',
            'activo' 
        ]
        
        widgets = {
            'nombreCliente': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre completo'}),
            'rut': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ej: 12345678-K'}),
            'numeroContacto': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Teléfono/WhatsApp'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'ejemplo@correo.cl'}),
            'fechaNacimiento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), 
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'})
        }

# -------------------- 2. GESTIÓN DE PRODUCTOS Y SERVICIOS BASE --------------------

class ProductoForm(forms.ModelForm):
    """
    Formulario base para gestionar productos de inventario.
    """
    class Meta:
        model = Producto
        # Usamos fields explícitamente para controlar el orden
        fields = [
            'sku', 'nombre', 'descripcion', 'imagen', 'unidad', 
            'stock_actual', 'stock_minimo', 'precio', 'activo'
        ]
        widgets = {
            'stock_actual': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'stock_minimo': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'precio': forms.NumberInput(attrs={'class': 'form-control', 'min': '0', 'step': '0.01'}),
        }


class ServicioBaseForm(forms.ModelForm):
    """
    Formulario para agregar o editar servicios base.
    """
    class Meta:
        model = Servicio
        fields = '__all__'


class ColaboradorForm(forms.ModelForm):
    """Formulario para crear/editar colaboradores. Solo administradores deben poder acceder."""
    class Meta:
        model = Colaborador
        fields = ['user', 'rol', 'margen_comision', 'rut', 'numeroContacto', 'direccion', 'datos_relevantes']
        widgets = {
            'user': forms.Select(attrs={'class': 'form-select', 'required': True}),
            'rol': forms.Select(attrs={'class': 'form-select'}),
            'margen_comision': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'rut': forms.TextInput(attrs={'class': 'form-control'}),
            'numeroContacto': forms.TextInput(attrs={'class': 'form-control'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control'}),
            'datos_relevantes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


# -------------------- 3. REGISTRO DE SERVICIO (CORE DEL PROTOTIPO) --------------------

class VentaServicioForm(forms.ModelForm):
    """
    Cabecera de la transacción de venta/servicio.
    """
    class Meta:
        model = VentaServicio
        fields = ['cliente', 'colaborador', 'servicios_base', 'fecha_agendada']
        widgets = {
            'cliente': forms.Select(attrs={'class': 'form-select', 'required': True}), 
            'colaborador': forms.Select(attrs={'class': 'form-select', 'required': True}),
            'servicios_base': forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
            'fecha_agendada': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local', 'required': True}),
        }
    
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        # Si el usuario tiene colaborador, auto-selecciona su colaborador
        if user and hasattr(user, 'colaborador'):
            self.fields['colaborador'].initial = user.colaborador
            # Opcionalmente, ocultamos el campo si es solo lectura
            self.fields['colaborador'].disabled = True

class ItemConsumidoForm(forms.ModelForm):
    """
    Formulario para registrar cada producto y su cantidad consumida (HU03).
    """
    class Meta:
        model = ItemConsumido
        fields = ['producto', 'cantidad']
        widgets = {
            'producto': forms.Select(attrs={'class': 'form-select', 'required': True}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'required': True}),
        }

# Formset para permitir múltiples productos en una sola venta
ItemConsumidoFormset = inlineformset_factory(
    VentaServicio,  
    ItemConsumido,  
    form=ItemConsumidoForm,
    extra=1,        
    can_delete=True,
    labels={
        'producto': 'Producto Consumido',
        'cantidad': 'Cantidad'
    }
)