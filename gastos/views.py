from django.shortcuts import render, redirect
from .models import Movimiento, Categoria, Usuario
from django.db.models import Sum


def inicio(request):

    # 🔹 Crear categorías básicas si no existen
    categorias_base = [
        ('Sueldo', 'ingreso'),
        ('Propina', 'ingreso'),
        ('Alquiler', 'egreso'),
        ('Servicios', 'egreso'),
        ('Salidas', 'egreso'),
        ('Transporte', 'egreso'),
        ('Prestamos', 'egreso'),
        ('Comida', 'egreso'),
    ]

    for nombre, tipo in categorias_base:
        Categoria.objects.get_or_create(nombre=nombre, tipo=tipo)

    # 🔹 Traer movimientos
    movimientos = Movimiento.objects.all().order_by('-fecha')

    # 🔹 Totales
    ingresos = Movimiento.objects.filter(tipo='ingreso').aggregate(total=Sum('monto'))['total'] or 0
    egresos = Movimiento.objects.filter(tipo='egreso').aggregate(total=Sum('monto'))['total'] or 0

    egresos = abs(egresos)
    saldo = ingresos - egresos

    # 🔹 Datos para gráfico
    gastos = Movimiento.objects.filter(tipo='egreso') \
        .values('categoria__nombre') \
        .annotate(total=Sum('monto'))

    categorias = []
    montos = []

    for g in gastos:
        categorias.append(g['categoria__nombre'])
        montos.append(abs(g['total']))

    return render(request, 'inicio.html', {
        'movimientos': movimientos,
        'ingresos': ingresos,
        'egresos': egresos,
        'saldo': saldo,
        'categorias': categorias,
        'montos': montos
    })


def crear_movimiento(request):
    categorias = Categoria.objects.all()
    usuarios = Usuario.objects.all()

    if request.method == 'POST':
        tipo = request.POST.get('tipo')
        monto = request.POST.get('monto')
        fecha = request.POST.get('fecha')
        categoria_id = request.POST.get('categoria')
        usuario_id = request.POST.get('usuario')

        if categoria_id and usuario_id:
            try:
                categoria = Categoria.objects.get(id=categoria_id)
                usuario = Usuario.objects.get(id=usuario_id)

                Movimiento.objects.create(
                    tipo=tipo,
                    monto=monto,
                    fecha=fecha,
                    categoria=categoria,
                    usuario=usuario
                )

                return redirect('/')
            except:
                pass

    return render(request, 'crear.html', {
        'categorias': categorias,
        'usuarios': usuarios
    })