from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import logout
from django.utils import timezone
from django.db import transaction, IntegrityError
from django.db.models import Q 
from django.db.models.deletion import ProtectedError
from django.db.models import ProtectedError

# --- IMPORTACIONES DE MODELOS Y FORMULARIOS ---
from .models import (
    Producto, Cliente, Servicio, VentaServicio, ItemConsumido, Colaborador
)
from .forms import (
    ProductoForm, ClienteForm, VentaServicioForm, ItemConsumidoFormset, ColaboradorForm
)
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

# ----------------- I. FUNCIONES DE ROL (RBAC) AMPLIADAS -----------------

def es_administrador(user):
    # Permite que los superusers del sistema también actúen como administradores
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return hasattr(user, 'colaborador') and user.colaborador.rol == 'Administrador'

def es_estilista(user):
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return hasattr(user, 'colaborador') and user.colaborador.rol == 'Estilista'

def is_recepcionista_o_superior(user):
    """Permite el acceso a Recepcionista, Estilista y Administrador."""
    if not user.is_authenticated:
        return False
    # Si es superuser, permitir acceso
    if user.is_superuser:
        return True
    if not hasattr(user, 'colaborador'):
        return False
    rol = user.colaborador.rol
    return rol in ['Recepcionista', 'Estilista', 'Administrador']

# ----------------- II. VISTAS BASE Y SESIÓN -----------------
def inicio(request):
    """
    Página principal. Redirige a la agenda si el usuario está autenticado,
    o al login si no lo está.
    """
    # Mostrar la página de inicio/dashboard para usuarios autenticados
    if request.user.is_authenticated:
        try:
            return render(request, 'paginas/inicio.html', {'titulo': 'Dashboard'})
        except Exception:
            # Si falta la plantilla, como fallback redirigimos a la agenda
            return redirect('agenda_list')

    return redirect('login')


def nosotros(request):
    """Página estática "Nosotros" (plantilla opcional)."""
    try:
        return render(request, 'paginas/nosotros.html')
    except Exception:
        # Si no existe plantilla, devolver un texto simple para evitar errores de import
        return render(request, 'paginas/base.html', {'mensaje': 'Nosotros'})


def exit(request):
    """Cierra sesión del usuario y redirige al login."""
    logout(request)
    messages.info(request, 'Sesión cerrada correctamente.')
    return redirect('login')


# ----------------- III. CRUD DE PRODUCTOS (STUBS MÍNIMOS) -----------------
def productos(request):
    """Listado de productos: pasa el queryset al template de inventario."""
    productos_qs = Producto.objects.all()
    context = {
        'productos': productos_qs,
        'now': timezone.now(),
    }
    return render(request, 'productos/index.html', context)


def crear(request):
    """Crear un nuevo producto. Solo administradores."""
    if not request.user.is_authenticated:
        return redirect('login')

    if not es_administrador(request.user):
        messages.error(request, 'No tienes permisos para crear productos.')
        return redirect('productos')

    if request.method == 'POST':
        formulario = ProductoForm(request.POST, request.FILES)
        if formulario.is_valid():
            producto = formulario.save()
            messages.success(request, f'Producto "{producto.nombre}" creado correctamente.')
            return redirect('productos')
        else:
            messages.error(request, 'Por favor corrige los errores en el formulario.')
    else:
        formulario = ProductoForm()

    context = {'formulario': formulario, 'titulo': 'Crear Producto'}
    return render(request, 'productos/crear.html', context)


def editar(request, id):
    """Editar un producto existente. Solo administradores."""
    if not request.user.is_authenticated:
        return redirect('login')

    producto = get_object_or_404(Producto, pk=id)

    if not es_administrador(request.user):
        messages.error(request, 'No tienes permisos para editar productos.')
        return redirect('productos')

    if request.method == 'POST':
        formulario = ProductoForm(request.POST, request.FILES, instance=producto)
        if formulario.is_valid():
            formulario.save()
            messages.success(request, f'Producto "{producto.nombre}" actualizado correctamente.')
            return redirect('productos')
        else:
            messages.error(request, 'Por favor corrige los errores en el formulario.')
    else:
        formulario = ProductoForm(instance=producto)

    context = {'formulario': formulario, 'producto': producto, 'titulo': 'Editar Producto'}
    return render(request, 'productos/editar.html', context)


def eliminar(request, id):
    """Eliminar un producto. Solo administradores. Acepta POST (y GET por compatibilidad con el modal actual)."""
    if not request.user.is_authenticated:
        return redirect('login')

    producto = get_object_or_404(Producto, pk=id)

    if not es_administrador(request.user):
        messages.error(request, 'No tienes permisos para eliminar productos.')
        return redirect('productos')

    if request.method in ['POST', 'GET']:
        nombre = producto.nombre
        producto.delete()
        messages.success(request, f'Producto "{nombre}" eliminado correctamente.')
        return redirect('productos')

    # Si se accede por GET sin intención de borrar, mostrar confirmación
    context = {'producto': producto, 'titulo': 'Confirmar Eliminación'}
    return render(request, 'productos/confirm_delete.html', context)


# ----------------- IV. CRUD DE CLIENTES (STUBS MÍNIMOS) -----------------
def cliente_index(request):
    return redirect('cliente_list')


@login_required
@user_passes_test(is_recepcionista_o_superior)
def cliente_list(request):
    """Lista paginada de clientes con búsqueda por nombre, RUT o teléfono."""
    q = request.GET.get('q', '').strip()
    clientes_qs = Cliente.objects.all().order_by('nombreCliente')
    if q:
        clientes_qs = clientes_qs.filter(
            Q(nombreCliente__icontains=q) | Q(rut__icontains=q) | Q(numeroContacto__icontains=q)
        )

    paginator = Paginator(clientes_qs, 10)
    page = request.GET.get('page')
    try:
        clientes_page = paginator.get_page(page)
    except PageNotAnInteger:
        clientes_page = paginator.page(1)
    except EmptyPage:
        clientes_page = paginator.page(paginator.num_pages)

    context = {
        'clientes': clientes_page,
        'titulo': 'Listado de Clientes'
    }
    return render(request, 'clientes/list.html', context)


@login_required
@user_passes_test(es_administrador)
def colaborador_list(request):
    """Lista de colaboradores. Solo accesible por administradores."""
    q = request.GET.get('q', '').strip()
    colaboradores_qs = Colaborador.objects.select_related('user').all().order_by('-fecha_ingreso')
    if q:
        colaboradores_qs = colaboradores_qs.filter(
            Q(user__username__icontains=q) | Q(user__first_name__icontains=q) | Q(rut__icontains=q)
        )

    paginator = Paginator(colaboradores_qs, 10)
    page = request.GET.get('page')
    try:
        colaboradores_page = paginator.get_page(page)
    except PageNotAnInteger:
        colaboradores_page = paginator.page(1)
    except EmptyPage:
        colaboradores_page = paginator.page(paginator.num_pages)

    context = {
        'colaboradores': colaboradores_page,
        'titulo': 'Listado de Colaboradores'
    }
    return render(request, 'colaboradores/list.html', context)


@login_required
@user_passes_test(es_administrador)
def colaborador_create(request):
    if request.method == 'POST':
        form = ColaboradorForm(request.POST)
        if form.is_valid():
            colaborador = form.save()
            messages.success(request, f'Colaborador "{colaborador.user.username}" creado correctamente.')
            return redirect('colaborador_list')
        else:
            messages.error(request, 'Por favor corrige los errores en el formulario.')
    else:
        form = ColaboradorForm()

    return render(request, 'colaboradores/crear.html', {'form': form, 'titulo': 'Crear Colaborador'})


@login_required
@user_passes_test(es_administrador)
def colaborador_edit(request, pk):
    colaborador = get_object_or_404(Colaborador, pk=pk)
    if request.method == 'POST':
        form = ColaboradorForm(request.POST, instance=colaborador)
        if form.is_valid():
            form.save()
            messages.success(request, f'Colaborador "{colaborador.user.username}" actualizado correctamente.')
            return redirect('colaborador_list')
        else:
            messages.error(request, 'Por favor corrige los errores en el formulario.')
    else:
        form = ColaboradorForm(instance=colaborador)

    return render(request, 'colaboradores/editar.html', {'form': form, 'colaborador': colaborador, 'titulo': 'Editar Colaborador'})


@login_required
@user_passes_test(es_administrador)
def colaborador_delete(request, pk):
    colaborador = get_object_or_404(Colaborador, pk=pk)
    if request.method == 'POST':
        nombre = colaborador.user.username
        colaborador.delete()
        messages.success(request, f'Colaborador "{nombre}" eliminado correctamente.')
        return redirect('colaborador_list')

    return render(request, 'colaboradores/confirm_delete.html', {'colaborador': colaborador, 'titulo': 'Confirmar Eliminación de Colaborador'})


@login_required
@user_passes_test(is_recepcionista_o_superior)
def cliente_create(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            cliente = form.save()
            messages.success(request, f'Cliente "{cliente.nombreCliente}" creado correctamente.')
            return redirect('cliente_list')
        else:
            messages.error(request, 'Por favor corrige los errores en el formulario.')
    else:
        form = ClienteForm()

    return render(request, 'clientes/crear.html', {'form': form, 'titulo': 'Crear Cliente'})


@login_required
@user_passes_test(is_recepcionista_o_superior)
def cliente_edit(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, f'Cliente "{cliente.nombreCliente}" actualizado correctamente.')
            return redirect('cliente_list')
        else:
            messages.error(request, 'Por favor corrige los errores en el formulario.')
    else:
        form = ClienteForm(instance=cliente)

    return render(request, 'clientes/editar.html', {'form': form, 'cliente': cliente, 'titulo': 'Editar Cliente'})


@login_required
@user_passes_test(is_recepcionista_o_superior)
def cliente_delete(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        try:
            nombre = cliente.nombreCliente
            cliente.delete()
            messages.success(request, f'Cliente "{nombre}" eliminado correctamente.')
            return redirect('cliente_list')
        except ProtectedError as e:
            # Obtener ventas relacionadas para informar al usuario
            ventas_relacionadas = VentaServicio.objects.filter(cliente=cliente)
            messages.error(request, 'No se puede eliminar el cliente porque existen citas/ventas vinculadas. Elimine primero las citas asociadas.')
            return render(request, 'clientes/cannot_delete.html', {
                'cliente': cliente,
                'ventas': ventas_relacionadas,
                'titulo': 'No se puede eliminar el cliente'
            })

    return render(request, 'clientes/confirm_delete.html', {'cliente': cliente, 'titulo': 'Confirmar Baja'})

# ----------------- III. CRUD DE PRODUCTOS (SIN CAMBIOS) -----------------
# ... (productos, crear, editar, eliminar quedan sin cambios) ...

# ----------------- IV. CRUD DE CLIENTES (SIN CAMBIOS) -----------------
# ... (cliente_index, cliente_list, cliente_create, cliente_edit, cliente_delete quedan sin cambios) ...


# ----------------- V. CORE DE NEGOCIO: REGISTRO DE SERVICIO (CREAR CITA) -----------------

@login_required
@user_passes_test(is_recepcionista_o_superior)
def servicio_registro_view(request):
    """
    Vista CRÍTICA (CREAR CITA): Maneja la lógica de Cálculo, Descuento (HU16), Resta de Stock (HU04) y Alerta (HU05).
    Permite múltiples productos, calcula totales y aplica automáticamente 20% descuento si es cumpleaños del cliente.
    """
    if request.method == 'POST':
        venta_form = VentaServicioForm(request.POST, prefix='venta', user=request.user)
        formset = ItemConsumidoFormset(request.POST, prefix='consumo')

        if venta_form.is_valid() and formset.is_valid():
            try:
                # CRÍTICO: Aseguramos la integridad de la transacción con atomic
                with transaction.atomic():
                    venta = venta_form.save(commit=False)
                    
                    # Aseguramos que el usuario tenga un Colaborador asociado.
                    if hasattr(request.user, 'colaborador'):
                        venta.colaborador = request.user.colaborador
                    else:
                        if request.user.is_superuser or request.user.is_staff:
                            colaborador_obj, created = Colaborador.objects.get_or_create(
                                user=request.user,
                                defaults={'rol': 'Administrador'}
                            )
                            venta.colaborador = colaborador_obj
                        else:
                            raise IntegrityError('El usuario no tiene un perfil de colaborador asignado.')
                    
                    cliente = venta.cliente
                    colaborador = venta.colaborador
                    total_servicios = 0 
                    total_productos = 0
                    
                    consumos_a_guardar = [] 
                    
                    # ========== CÁLCULO 1: SERVICIOS BASE ==========
                    # Obtener servicios base seleccionados
                    servicios_base = venta.servicios_base.all()
                    for servicio in servicios_base:
                        total_servicios += float(servicio.precio)
                    
                    # ========== CÁLCULO 2: PRODUCTOS ==========
                    # Validar y acumular productos
                    for form in formset:
                        if form.cleaned_data and not form.cleaned_data.get('DELETE'):
                            producto = form.cleaned_data.get('producto')
                            cantidad = form.cleaned_data.get('cantidad')
                            
                            if producto and cantidad:
                                if cantidad > producto.stock_actual:
                                    raise IntegrityError(f"Stock insuficiente para {producto.nombre}. Disponible: {producto.stock_actual}")
                                    
                                total_productos += cantidad * float(producto.precio)
                                
                                consumos_a_guardar.append({
                                    'producto': producto, 
                                    'cantidad': cantidad, 
                                    'precio_unitario': float(producto.precio)
                                })
                    
                    # Si no hay productos ni servicios, mostrar error
                    if not consumos_a_guardar and not servicios_base:
                        raise IntegrityError('Debe agregar al menos un producto o servicio a la venta.')
                    
                    # Calcular subtotal
                    subtotal = total_servicios + total_productos
                    
                    # ========== CÁLCULO 3: COMISIÓN DEL COLABORADOR (no suma al cliente) ==========
                    margen_comision = float(colaborador.margen_comision) if colaborador.margen_comision else 0
                    # La comisión es lo que recibe el colaborador (parte del subtotal),
                    # pero NO se suma al precio que paga el cliente.
                    colaborador_monto = subtotal * (margen_comision / 100)
                    subtotal_con_margen = subtotal  # Precio base para el cliente
                    
                    monto_final = subtotal_con_margen
                    venta.descuento_aplicado = False
                    
                    # ========== CÁLCULO 4: DESCUENTO POR CUMPLEAÑOS ==========
                    # Aplicar descuento automático por cumpleaños (HU16)
                    # Verificar si la fecha agendada coincide con el cumpleaños del cliente
                    fecha_agendada = venta.fecha_agendada
                    if fecha_agendada:
                        if fecha_agendada.day == cliente.fechaNacimiento.day and fecha_agendada.month == cliente.fechaNacimiento.month:
                            descuento = subtotal_con_margen * 0.20
                            monto_final = subtotal_con_margen - descuento
                            venta.descuento_aplicado = True
                            messages.success(request, f'🎂 ¡Feliz Cumpleaños {cliente.nombreCliente}! Se aplicó un 20% de descuento.')
                    else:
                        # Fallback: si no hay fecha agendada, usar el método original (hoy es cumpleaños)
                        if cliente.es_su_cumpleanos():
                            descuento = subtotal_con_margen * 0.20
                            monto_final = subtotal_con_margen - descuento
                            venta.descuento_aplicado = True
                            messages.success(request, f'🎂 ¡Feliz Cumpleaños {cliente.nombreCliente}! Se aplicó un 20% de descuento.')
                    
                    venta.total_servicios = total_servicios
                    venta.total_productos = total_productos
                    venta.monto_total = monto_final
                    venta.save()
                    
                    # Procesar consumos y actualizar inventario (HU04, HU05)
                    for consumo in consumos_a_guardar:
                        producto = consumo['producto']
                        cantidad = consumo['cantidad']
                        
                        ItemConsumido.objects.create(
                            venta=venta,
                            producto=producto,
                            cantidad=cantidad,
                            precio_unitario=consumo['precio_unitario']
                        )
                        
                        # Resta de Stock (HU04)
                        producto.stock_actual -= cantidad
                        producto.save() 
                        
                        # Comprobación Bajo-Mínimos (HU05)
                        if producto.stock_actual <= producto.stock_minimo:
                            messages.warning(request, f'⚠️ Stock bajo: {producto.nombre} por debajo de mínimo ({producto.stock_minimo}). Reposición requerida.')

                    messages.success(request, f'✅ Servicio finalizado. Total: ${monto_final:.2f}' + 
                                    (f' (Descuento: 20%)' if venta.descuento_aplicado else ''))
                    return redirect('venta_confirmacion', pk=venta.pk)

            except IntegrityError as e:
                messages.error(request, f'❌ Error en la transacción: {e}')
                
        else:
            # Mostrar errores del formulario
            if venta_form.errors:
                for field, errors in venta_form.errors.items():
                    for error in errors:
                        messages.error(request, f'{field}: {error}')
            for form_idx, form in enumerate(formset):
                if form.errors:
                    for field, errors in form.errors.items():
                        for error in errors:
                            messages.error(request, f'Producto {form_idx + 1} - {field}: {error}')
            
    else:
        venta_form = VentaServicioForm(prefix='venta', user=request.user)
        formset = ItemConsumidoFormset(prefix='consumo')

    context = {
        'venta_form': venta_form,
        'formset': formset,
        'titulo': 'Registro de Servicio y Cálculo (con Descuento por Cumpleaños)'
    }
    return render(request, 'servicios/registro_form.html', context)

    
@login_required
@user_passes_test(is_recepcionista_o_superior) # CORRECCIÓN: El resumen debe ser visible para Recepcionista y Admin
def venta_confirmacion(request, pk):
    """
    Muestra el resumen de la venta finalizada.
    """
    venta = get_object_or_404(VentaServicio, pk=pk)
    items_qs = ItemConsumido.objects.filter(venta=venta)
    # Construir una lista con subtotal calculado para evitar operaciones en plantilla
    items = []
    for it in items_qs:
        try:
            subtotal = float(it.cantidad) * float(it.precio_unitario)
        except Exception:
            subtotal = 0
        items.append({
            'producto': it.producto,
            'cantidad': it.cantidad,
            'precio_unitario': it.precio_unitario,
            'subtotal': subtotal,
        })
    # Calcular comisión del colaborador para mostrar en la confirmación
    subtotal_total = float(venta.total_servicios) + float(venta.total_productos)
    colaborador_monto = 0
    if venta.colaborador and venta.colaborador.margen_comision:
        colaborador_monto = subtotal_total * (float(venta.colaborador.margen_comision) / 100)

    context = {
        'venta': venta,
        'items': items,
        'colaborador_monto': colaborador_monto,
        'titulo': 'Venta Finalizada'
    }
    return render(request, 'servicios/confirmacion.html', context)


# ----------------- VI. CRUD DE AGENDA (Citas/VentaServicio) -----------------

@login_required
@user_passes_test(is_recepcionista_o_superior)
def agenda_list(request): # CORRECCIÓN: Renombrado de agenda_view a agenda_list
    """
    Muestra una lista de citas/servicios registrados, ordenados por fecha.
    """
    # Se obtienen todas las ventas/citas registradas
    citas = VentaServicio.objects.select_related('cliente', 'colaborador').all().order_by('-fecha_registro') 
    
    context = {
        'citas': citas,
        'titulo': 'Agenda y Citas Registradas'
    }
    return render(request, 'agenda/list.html', context)


@login_required
@user_passes_test(is_recepcionista_o_superior)
def agenda_create(request):
    """
    Vista ligera para agendar una cita: guarda solo cliente, colaborador y fecha_agendada.
    Redirige a `agenda_edit` para completar servicios/productos.
    """
    if request.method == 'POST':
        form = VentaServicioForm(request.POST, prefix='venta', user=request.user)
        # En la pantalla de creación solo permitimos cliente y fecha; removemos campos que no deben ser obligatorios
        if 'colaborador' in form.fields:
            del form.fields['colaborador']
        if 'servicios_base' in form.fields:
            del form.fields['servicios_base']
        if form.is_valid():
            try:
                venta = form.save(commit=False)
                # Asignar colaborador si el usuario tiene perfil
                if hasattr(request.user, 'colaborador'):
                    venta.colaborador = request.user.colaborador
                else:
                    if request.user.is_superuser or request.user.is_staff:
                        colaborador_obj, created = Colaborador.objects.get_or_create(
                            user=request.user,
                            defaults={'rol': 'Administrador'}
                        )
                        venta.colaborador = colaborador_obj
                # Inicializar montos vacíos
                venta.total_servicios = 0
                venta.total_productos = 0
                venta.monto_total = 0
                venta.descuento_aplicado = False
                venta.save()
                messages.success(request, f'✅ Cita creada. Completa servicios y productos para la cita #{venta.pk}.')
                return redirect('agenda_detalles', pk=venta.pk)
            except Exception as e:
                messages.error(request, f'Error al crear la cita: {e}')
        else:
            for field, errors in form.errors.items():
                for err in errors:
                    messages.error(request, f'{field}: {err}')
    else:
        form = VentaServicioForm(prefix='venta', user=request.user)
        # Ocultar campos innecesarios en la pantalla de agendar rápida
        if 'colaborador' in form.fields:
            del form.fields['colaborador']
        if 'servicios_base' in form.fields:
            del form.fields['servicios_base']

    return render(request, 'agenda/create.html', {'venta_form': form, 'titulo': 'Agendar Nuevo Servicio'})


@login_required
@user_passes_test(is_recepcionista_o_superior)
def agenda_edit(request, pk): # ADICIÓN: Vista de Editar Cita
    """
    Permite editar (re-agendar o modificar) una cita VentaServicio existente.
    NOTA PROTOTIPO: Por la complejidad del stock, solo se cargan los datos para visualización.
    """
    cita = get_object_or_404(VentaServicio, pk=pk)

    if request.method == 'POST':
        messages.error(request, f'La edición de la cita #{pk} no está permitida por seguridad de inventario. Por favor, cancele y registre una nueva cita.')
        return redirect('agenda_list')

    else:
        # Redirigimos al flow de detalles para editar selecciones (productos/servicios)
        return redirect('agenda_detalles', pk=cita.pk)


@login_required
@user_passes_test(is_recepcionista_o_superior)
def agenda_detalles(request, pk):
    """
    Página donde se muestran los detalles de la cita (cliente, colaborador, fecha),
    se seleccionan productos y servicios, se calculan totales incluyendo margen del colaborador
    y descuento de cumpleaños, y se puede confirmar la venta.
    """
    cita = get_object_or_404(VentaServicio, pk=pk)

    if request.method == 'POST':
        # No pasar `user` aquí para permitir seleccionar cualquier colaborador existente
        form = VentaServicioForm(request.POST, prefix='venta', instance=cita)
        formset = ItemConsumidoFormset(request.POST, prefix='consumo', instance=cita)

        # Guardar cambios sin finalizar
        if 'save' in request.POST:
            if form.is_valid() and formset.is_valid():
                venta = form.save(commit=False)
                # Preservar valores que podrían no venir en el POST (por campos deshabilitados/ocultos)
                if not form.cleaned_data.get('cliente'):
                    venta.cliente = cita.cliente
                if not form.cleaned_data.get('colaborador'):
                    venta.colaborador = cita.colaborador
                if not form.cleaned_data.get('fecha_agendada'):
                    venta.fecha_agendada = cita.fecha_agendada
                venta.save()
                # actualizar m2m servicios
                form.save_m2m()
                # Actualizar items sin afectar stock (todavía no confirmado)
                # Eliminamos items antiguos y recreamos (no ajustamos stock hasta confirmar)
                ItemConsumido.objects.filter(venta=venta).delete()
                for f in formset:
                    if f.cleaned_data and not f.cleaned_data.get('DELETE'):
                        ItemConsumido.objects.create(
                            venta=venta,
                            producto=f.cleaned_data['producto'],
                            cantidad=f.cleaned_data['cantidad'],
                            precio_unitario=float(f.cleaned_data['producto'].precio)
                        )
                messages.success(request, 'Cambios guardados. Puedes seguir editando o confirmar la venta.')
                return redirect('agenda_detalles', pk=venta.pk)
            else:
                # Mostrar errores detallados para ayudar al diagnóstico
                if not form.is_valid():
                    for field, errors in form.errors.items():
                        for error in errors:
                            messages.error(request, f'Error en formulario de venta - {field}: {error}')
                if not formset.is_valid():
                    # Errores no-form
                    for err in formset.non_form_errors():
                        messages.error(request, f'Error general del formset: {err}')
                    # Errores por formulario
                    for idx, f in enumerate(formset.forms):
                        if f.errors:
                            for field, errors in f.errors.items():
                                for error in errors:
                                    messages.error(request, f'Producto {idx + 1} - {field}: {error}')
                messages.error(request, 'Corrige los errores antes de guardar.')

        # Confirmar la venta: aplicar cálculos, restar stock y finalizar
        if 'confirm' in request.POST:
            if form.is_valid() and formset.is_valid():
                try:
                    with transaction.atomic():
                        venta = form.save(commit=False)
                        # Preservar valores si no fueron enviados (evita sobreescritura con None)
                        if not form.cleaned_data.get('cliente'):
                            venta.cliente = cita.cliente
                        if not form.cleaned_data.get('colaborador'):
                            venta.colaborador = cita.colaborador
                        if not form.cleaned_data.get('fecha_agendada'):
                            venta.fecha_agendada = cita.fecha_agendada
                        form.save_m2m()

                        # Restaurar stocks de items anteriores
                        anteriores = list(ItemConsumido.objects.filter(venta=venta))
                        for it in anteriores:
                            prod = it.producto
                            prod.stock_actual += it.cantidad
                            prod.save()
                        # Eliminar items antiguos
                        ItemConsumido.objects.filter(venta=venta).delete()

                        total_servicios = 0
                        total_productos = 0

                        # Servicios
                        servicios_base = venta.servicios_base.all()
                        for s in servicios_base:
                            total_servicios += float(s.precio)

                        # Productos (crear items y restar stock)
                        consumos = []
                        for f in formset:
                            if f.cleaned_data and not f.cleaned_data.get('DELETE'):
                                prod = f.cleaned_data['producto']
                                cantidad = f.cleaned_data['cantidad']
                                if cantidad > prod.stock_actual:
                                    raise IntegrityError(f'Stock insuficiente para {prod.nombre}. Disponible: {prod.stock_actual}')
                                total_productos += cantidad * float(prod.precio)
                                consumos.append({'producto': prod, 'cantidad': cantidad, 'precio_unitario': float(prod.precio)})

                        subtotal = total_servicios + total_productos

                        # Comisión del colaborador (no se suma al total que paga el cliente)
                        colaborador = venta.colaborador
                        margen = float(colaborador.margen_comision) if colaborador and colaborador.margen_comision else 0
                        colaborador_monto = subtotal * (margen / 100)

                        # Precio base para el cliente (no incluimos la comisión como recargo)
                        monto_final = subtotal
                        venta.descuento_aplicado = False

                        # Descuento por cumpleaños: aplicar sobre el monto que paga el cliente
                        if venta.fecha_agendada:
                            if (venta.fecha_agendada.day == venta.cliente.fechaNacimiento.day and 
                                venta.fecha_agendada.month == venta.cliente.fechaNacimiento.month):
                                descuento = monto_final * 0.20
                                monto_final = monto_final - descuento
                                venta.descuento_aplicado = True
                        else:
                            if venta.cliente.es_su_cumpleanos():
                                descuento = monto_final * 0.20
                                monto_final = monto_final - descuento
                                venta.descuento_aplicado = True

                        venta.total_servicios = total_servicios
                        venta.total_productos = total_productos
                        venta.monto_total = monto_final
                        venta.save()

                        # Crear items y restar stock definitivo
                        for c in consumos:
                            ItemConsumido.objects.create(
                                venta=venta,
                                producto=c['producto'],
                                cantidad=c['cantidad'],
                                precio_unitario=c['precio_unitario']
                            )
                            p = c['producto']
                            p.stock_actual -= c['cantidad']
                            p.save()

                        messages.success(request, 'Venta confirmada correctamente.')
                        return redirect('venta_confirmacion', pk=venta.pk)

                except IntegrityError as e:
                    messages.error(request, f'Error al confirmar la venta: {e}')
            else:
                # Mostrar errores detallados en confirmación
                if not form.is_valid():
                    for field, errors in form.errors.items():
                        for error in errors:
                            messages.error(request, f'Error en formulario de venta - {field}: {error}')
                if not formset.is_valid():
                    for err in formset.non_form_errors():
                        messages.error(request, f'Error general del formset: {err}')
                    for idx, f in enumerate(formset.forms):
                        if f.errors:
                            for field, errors in f.errors.items():
                                for error in errors:
                                    messages.error(request, f'Producto {idx + 1} - {field}: {error}')
                messages.error(request, 'Corrige los errores antes de confirmar.')

    else:
        # No pasar `user` en GET para que el campo 'colaborador' sea editable y
        # puedas seleccionar el colaborador desde la lista existente.
        form = VentaServicioForm(prefix='venta', instance=cita)
        formset = ItemConsumidoFormset(prefix='consumo', instance=cita)

    # Calcular totales para mostrar en la página (sin alterar base de datos)
    total_servicios = 0
    total_productos = 0
    servicios_base = cita.servicios_base.all()
    for s in servicios_base:
        total_servicios += float(s.precio)

    # Sumar items guardados (si existen)
    for it in cita.items_consumidos.all():
        total_productos += it.cantidad * float(it.precio_unitario)

    subtotal = total_servicios + total_productos
    descuento = 0
    descuento_aplicado = False
    monto_final = subtotal
    if cita.fecha_agendada:
        if (cita.fecha_agendada.day == cita.cliente.fechaNacimiento.day and cita.fecha_agendada.month == cita.cliente.fechaNacimiento.month):
            descuento = monto_final * 0.20
            monto_final = monto_final - descuento
            descuento_aplicado = True
    else:
        if cita.cliente.es_su_cumpleanos():
            descuento = monto_final * 0.20
            monto_final = monto_final - descuento
            descuento_aplicado = True

    # Comisión del colaborador: calculada sobre el monto final que paga el cliente
    colaborador_monto = 0
    if cita.colaborador and cita.colaborador.margen_comision:
        colaborador_monto = monto_final * (float(cita.colaborador.margen_comision) / 100)

    context = {
        'cita': cita,
        'form': form,
        'formset': formset,
        'available_services': Servicio.objects.all(),
        'available_products': Producto.objects.all(),
        'total_servicios': total_servicios,
        'total_productos': total_productos,
        'colaborador_monto': colaborador_monto,
        'descuento': descuento,
        'descuento_aplicado': descuento_aplicado,
        'monto_final': monto_final,
        'titulo': f'Detalles Cita #{cita.pk}'
    }
    return render(request, 'agenda_detalles/detail.html', context)


@login_required
@user_passes_test(is_recepcionista_o_superior)
def agenda_delete(request, pk):
    """
    Permite eliminar un registro de VentaServicio (Cancelar Cita).
    Acepta GET (para mostrar confirmación) o POST (para ejecutar eliminación).
    """
    cita = get_object_or_404(VentaServicio, pk=pk)

    if request.method == 'POST':
        # Eliminar la cita
        nombre_cliente = cita.cliente.nombreCliente
        try:
            with transaction.atomic():
                cita.delete()
            messages.success(request, f"✅ Cita del cliente {nombre_cliente} cancelada con éxito.")
        except ProtectedError as e:
            # Mostrar objetos que impiden la eliminación si están disponibles
            protected = getattr(e, 'protected_objects', None)
            if protected:
                detalles = ', '.join([str(o) for o in protected])
                messages.error(request, f"❌ No se puede cancelar la cita porque existen relaciones protegidas: {detalles}")
            else:
                messages.error(request, f"❌ No se puede cancelar la cita: {e}")
        except Exception as e:
            messages.error(request, f"❌ Error al cancelar la cita: {e}")
        return redirect('agenda_list')

    # Si es GET, muestra la página de confirmación
    context = {'cita': cita, 'titulo': 'Confirmar Cancelación de Cita'}
    return render(request, 'agenda/confirm_delete.html', context)


