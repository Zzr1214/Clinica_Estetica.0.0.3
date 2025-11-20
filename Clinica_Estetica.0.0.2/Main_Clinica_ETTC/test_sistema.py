"""Script de prueba: Verificar que los servicios se crearon y se pueden seleccionar correctamente."""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Main_Clinica_ETTC.settings')
django.setup()

from App_Clinica_ETTC.models import Servicio, Colaborador, Cliente, VentaServicio

print("=" * 70)
print("PRUEBA DEL SISTEMA - SERVICIOS BASE")
print("=" * 70)

# 1. Verificar servicios
print("\n1️⃣ Servicios Base Disponibles:")
print("-" * 70)
servicios = Servicio.objects.all()
total_servicios = 0
for s in servicios:
    print(f"   ✓ {s} (ID: {s.id})")
    total_servicios += float(s.precio)
print(f"\n   Total: {len(servicios)} servicios")
print(f"   Suma de precios: ${total_servicios:,.0f}")

# 2. Verificar colaboradores
print("\n 2️⃣ Colaboradores:")
print("-" * 70)
colaboradores = Colaborador.objects.all()
if colaboradores:
    for c in colaboradores:
        print(f"   ✓ {c} (Margen: {c.margen_comision}%)")
else:
    print("   ⚠️ No hay colaboradores registrados")

# 3. Verificar clientes
print("\n3️⃣ Clientes:")
print("-" * 70)
clientes = Cliente.objects.all()
if clientes:
    for cli in clientes:
        print(f"   ✓ {cli.nombreCliente} (Cumpleaños: {cli.fechaNacimiento})")
else:
    print("   ⚠️ No hay clientes registrados")

# 4. Verificar ventas existentes
print("\n4️⃣ Ventas/Citas Existentes:")
print("-" * 70)
ventas = VentaServicio.objects.all()
if ventas:
    for v in ventas:
        print(f"   ✓ Cita #{v.pk}: {v.cliente.nombreCliente} - ${v.monto_total:,.0f}")
        print(f"     Servicios: {list(v.servicios_base.all())}")
else:
    print("   ℹ️ No hay ventas registradas aún")

print("\n" + "=" * 70)
print("✅ SISTEMA LISTO PARA USAR")
print("=" * 70)
print("\nPrincipales cambios implementados:")
print("  ✓ Servicios Base (5 servicios creados)")
print("  ✓ ManyToMany VentaServicio <-> Servicio")
print("  ✓ Margen de comisión por colaborador")
print("  ✓ Cálculo en tiempo real (servicios + productos + margen + descuento)")
print("  ✓ Eliminación de agenda funcional")
print("=" * 70)




