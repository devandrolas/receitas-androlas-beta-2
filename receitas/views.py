from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, F
from django.shortcuts import redirect, render, get_object_or_404, get_list_or_404
from django.urls import reverse
from django.contrib import auth, messages
from django.views.decorators.http import require_POST
from urllib.parse import urlencode
from .models import (
    Avaliacao,
    Categoria,
    Favorito,
    HistoricoVisualizacao,
    Receita,
    ReceitaPreparada,
    SugestaoReceita,
)
from .forms import AvaliacaoForm, ReceitaForm, SugestaoForm, SugestaoReceitaForm

def home(request):
    receitas_populares = (
        Receita.objects.annotate(
            total_avaliacoes=Count('avaliacoes', distinct=True),
            total_favoritos=Count('favoritos', distinct=True),
        )
        .annotate(popularidade=F('total_avaliacoes') + F('total_favoritos'))
        .filter(popularidade__gt=0)
        .order_by('-popularidade', '-id')[:6]
    )
    return render(request, 'pages/home.html', {
        'receitas_recentes': Receita.objects.order_by('-id')[:6],
        'receitas_populares': receitas_populares,
    })

def acesso(request):
    return render(request, 'pages/acesso.html')

def adicionar_receita(request):
    if not request.user.is_authenticated:
        return redirect('/usuarios/logar')
    else:
        if request.method == 'POST':
            form = ReceitaForm(request.POST, request.FILES)
            if form.is_valid():
                form.save()
                messages.success(request,
                                """Receita adicionada com sucesso!
                                 Em breve o administrador irá verificar sua receita e adicioná-la ao site!
                                 Certifique-se de verificar seu email: O administrador te enviará notícias por lá!""")
                return redirect('adicionar_receita')
        else:
            form = ReceitaForm()
        return render(request, 'pages/adicionar_receita.html', {'form': form})

def sugestao(request):
    if not request.user.is_authenticated:
        return redirect('/usuarios/logar')
    else:
        if request.method == "POST":
            form = SugestaoForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request,
                                """Sugestão enviada com sucesso!
                                 Em breve o administrador irá verificar sua sugestão e tentar adicioná-la ao site!
                                 Certifique-se de verificar seu email: O administrador te enviará notícias por lá!""")
                return redirect('sugestao')
        else:
            form = SugestaoForm()
        return render(request, 'pages/sugestao.html', {'form': form})

def paes(request):
    categoria = get_object_or_404(Categoria, nome='Pão')
    receitas = get_list_or_404(Receita, categoria=categoria)
    return render(request, "pages/lista_categoria.html", {
        'receitas': receitas,
        'titulo': 'Receitas de pães',
        'introducao': 'Pães fresquinhos, dos clássicos tradicionais às ideias para acompanhar qualquer refeição.',
    })
def bolos(request):
    categoria = get_object_or_404(Categoria, nome='Bolo')
    receitas = get_list_or_404(Receita, categoria=categoria)
    return render(request, "pages/lista_categoria.html", {
        'receitas': receitas,
        'titulo': 'Receitas de bolos',
        'introducao': 'Bolos caseiros e sobremesas para celebrar os momentos simples e especiais.',
    })
def outras_sobremesas(request):
    categoria = get_object_or_404(Categoria, nome='Sobremesa')
    receitas = get_list_or_404(Receita, categoria=categoria)
    return render(request, "pages/lista_categoria.html", {
        'receitas': receitas,
        'titulo': 'Outras sobremesas',
        'introducao': 'Receitas doces para dividir, presentear e deixar o dia mais gostoso.',
    })


def outras_massas_e_salgados(request):
    categoria = get_object_or_404(Categoria, nome='Massas/salgados')
    receitas = get_list_or_404(Receita, categoria=categoria)
    return render(request, "pages/lista_categoria.html", {
        'receitas': receitas,
        'titulo': 'Massas e salgados',
        'introducao': 'Ideias saborosas para o lanche, almoço e encontros com a família.',
    })

def buscar_receitas(request):
    query = request.GET.get('q')
    if query:
        receitas = Receita.objects.filter(nome__icontains=query)
    else:
        receitas = Receita.objects.all()
    return render(request, 'pages/buscar.html', {
        'receitas': receitas,
        'termo_busca': query or '',
    })


def receitas_por_categoria(request):
    categoria_id = request.GET.get('categoria_id')
    termo_busca = request.GET.get('q')

    categorias = Categoria.objects.all()

    if categoria_id:
        categoria = get_object_or_404(Categoria, id=categoria_id)
        receitas = Receita.objects.filter(categoria=categoria)
    else:
        receitas = Receita.objects.all()

    if termo_busca:
        receitas = receitas.filter(nome__icontains=termo_busca)

    context = {
        'receitas': receitas,
        'termo_busca': termo_busca,
        'categorias': categorias,
    }
    return render(request, 'pages/buscar.html', context)
def exibir_categoria(request, categoria_id):
    categoria = get_object_or_404(Categoria, id=categoria_id)
    receitas = Receita.objects.filter(categoria=categoria)
    return render(request, 'receitas_por_categoria.html', {
        'categoria': categoria,
        'receitas': receitas,
    })


def _separar_ingredientes(texto):
    linhas = texto.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    return [
        ingrediente.strip()
        for linha in linhas
        for ingrediente in linha.split(',')
        if ingrediente.strip()
    ]


def exibir_receita(request, num_receita):
    receita = get_object_or_404(Receita, id=num_receita)
    ingredientes = _separar_ingredientes(receita.ingredientes)
    avaliacoes = receita.avaliacoes.select_related('usuario')
    avaliacao_usuario = None
    favorito = False
    preparada = False
    if request.user.is_authenticated:
        avaliacao_usuario = avaliacoes.filter(usuario=request.user).first()
        favorito = Favorito.objects.filter(usuario=request.user, receita=receita).exists()
        preparada = ReceitaPreparada.objects.filter(usuario=request.user, receita=receita).exists()
        HistoricoVisualizacao.objects.update_or_create(
            usuario=request.user,
            receita=receita,
        )
    sugestoes_comunidade = receita.sugestoes_comunidade.select_related('usuario')
    sugestao_form = SugestaoReceitaForm()
    media_avaliacoes = avaliacoes.aggregate(media=Avg('nota'))['media']
    link_receita = request.build_absolute_uri(
        reverse('exibir_receita', args=[receita.pk])
    )

    return render(request, 'receita_detail.html', {
        'receita': receita,
        'ingredientes': ingredientes,
        'avaliacoes': avaliacoes,
        'avaliacao_usuario': avaliacao_usuario,
        'avaliacao_form': AvaliacaoForm(instance=avaliacao_usuario),
        'favorito': favorito,
        'preparada': preparada,
        'sugestoes_comunidade': sugestoes_comunidade,
        'sugestao_receita_form': sugestao_form,
        'media_avaliacoes': media_avaliacoes,
        'link_whatsapp': 'https://wa.me/?' + urlencode({
            'text': f'Confira a receita {receita.nome}: {link_receita}',
        }),
    })


def receitas_economicas(request):
    receitas = Receita.objects.filter(economica=True).order_by('-id')
    return render(request, 'pages/lista_categoria.html', {
        'receitas': receitas,
        'titulo': 'Receitas econômicas',
        'introducao': 'Pratos saborosos preparados com ingredientes acessíveis e rendimento inteligente.',
    })


def imprimir_receita(request, num_receita):
    receita = get_object_or_404(Receita, id=num_receita)
    ingredientes = _separar_ingredientes(receita.ingredientes)
    return render(request, 'receita_print.html', {
        'receita': receita,
        'ingredientes': ingredientes,
    })


@login_required(login_url='login')
@require_POST
def alternar_preparada(request, num_receita):
    receita = get_object_or_404(Receita, pk=num_receita)
    marcada, criada = ReceitaPreparada.objects.get_or_create(
        usuario=request.user,
        receita=receita,
    )
    if not criada:
        marcada.delete()
    return redirect('exibir_receita', num_receita=receita.pk)


@login_required(login_url='login')
@require_POST
def sugerir_melhoria_receita(request, num_receita):
    receita = get_object_or_404(Receita, pk=num_receita)
    form = SugestaoReceitaForm(request.POST)
    if form.is_valid():
        sugestao = form.save(commit=False)
        sugestao.usuario = request.user
        sugestao.receita = receita
        sugestao.save()
        messages.success(request, 'Sua sugestão foi publicada para a comunidade.')
    else:
        messages.error(request, 'Escreva uma sugestão antes de enviar.')
    return redirect('exibir_receita', num_receita=receita.pk)


@login_required(login_url='login')
@require_POST
def alternar_favorito(request, num_receita):
    receita = get_object_or_404(Receita, pk=num_receita)
    favorito, criado = Favorito.objects.get_or_create(usuario=request.user, receita=receita)
    if not criado:
        favorito.delete()
    return redirect('exibir_receita', num_receita=receita.pk)


@login_required(login_url='login')
@require_POST
def avaliar_receita(request, num_receita):
    receita = get_object_or_404(Receita, pk=num_receita)
    form = AvaliacaoForm(request.POST)
    if form.is_valid():
        Avaliacao.objects.update_or_create(
            usuario=request.user,
            receita=receita,
            defaults={
                'nota': form.cleaned_data['nota'],
                'comentario': form.cleaned_data['comentario'],
            },
        )
        messages.success(request, 'Sua avaliação foi salva.')
    else:
        messages.error(request, 'Escolha uma nota válida antes de enviar sua avaliação.')
    return redirect('exibir_receita', num_receita=receita.pk)