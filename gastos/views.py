from django.shortcuts import render, redirect
from .models import Movimiento, Categoria
from django.contrib.auth.models import User
from django.db.models import Sum


def inicio(request):
    # 🔹 Crear categorías automáticamente si no existen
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

    # 🔥 FILTRO POR MES
    mes = request.GET.get('mes')

    filtro = Movimiento.objects.all()

    if mes:
        filtro = filtro.filter(fecha__month=mes)

    movimientos = filtro.order_by('-fecha')

    # 🔥 TOTALES
    ingresos = filtro.filter(tipo='ingreso').aggregate(total=Sum('monto'))['total'] or 0
    egresos = filtro.filter(tipo='egreso').aggregate(total=Sum('monto'))['total'] or 0

    egresos = abs(egresos)
    saldo = ingresos - egresos

    # 🔥 GRAFICO
    gastos_por_categoria = (
        filtro
        .filter(tipo='egreso', categoria__isnull=False)
        .values('categoria__nombre')
        .annotate(total=Sum('monto'))
    )

    categorias = []
    montos = []

    for g in gastos_por_categoria:
        if g['categoria__nombre'] and g['total']:
            categorias.append(g['categoria__nombre'])
            montos.append(float(abs(g['total'])))

    return render(request, 'inicio.html', {
        'movimientos': movimientos,
        'ingresos': ingresos,
        'egresos': egresos,
        'saldo': saldo,
        'categorias': categorias,
        'montos': montos,
        'mes_seleccionado': mes  # 👈 IMPORTANTE PARA EL SELECT
    })


def crear_movimiento(request):
    categorias = Categoria.objects.all()
    usuarios = User.objects.all()

    if request.method == 'POST':
        tipo = request.POST.get('tipo')
        monto = request.POST.get('monto')
        fecha = request.POST.get('fecha')
        categoria_id = request.POST.get('categoria')
        usuario_id = request.POST.get('usuario')

        categoria = Categoria.objects.get(id=categoria_id)
        usuario = User.objects.get(id=usuario_id)

        Movimiento.objects.create(
            tipo=tipo,
            monto=monto,
            fecha=fecha,
            categoria=categoria,
            usuario=usuario
        )

        return redirect('/')

    return render(request, 'crear.html', {
        'categorias': categorias,
        'usuarios': usuarios
    })