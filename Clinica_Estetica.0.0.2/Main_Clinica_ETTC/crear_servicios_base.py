#!/usr/bin/env python
"""Script para crear los 5 servicios base de la clínica"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Main_Clinica_ETTC.settings')
django.setup()

from App_Clinica_ETTC.models import Servicio

servicios_base = [
    {'nombre': 'Corte de Pelo (Mujer)', 'precio': 30000},
    {'nombre': 'Teñir el Pelo (Tinte Base)', 'precio': 50000},
    {'nombre': 'Lavar y Secar', 'precio': 15000},
    {'nombre': 'Manicura/Pedicura', 'precio': 25000},
    {'nombre': 'Diseño de Barba', 'precio': 20000},
]

print("=" * 60)
print("Creando Servicios Base...")
print("=" * 60)

for srv in servicios_base:
    obj, created = Servicio.objects.get_or_create(
        nombre=srv['nombre'],
        defaults={'precio': srv['precio']}
    )
    if created:
        print(f"✓ Creado: {obj.nombre} (${obj.precio:,})")
    else:
        print(f"✗ Ya existe: {obj.nombre}")

print("\n" + "=" * 60)
print("Servicios Disponibles:")
print("=" * 60)
for s in Servicio.objects.all().order_by('nombre'):
    print(f"  {s.id}. {s.nombre}: ${s.precio:,}")
print("=" * 60)
