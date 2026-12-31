from django.shortcuts import render
from django.http import HttpResponse
from django.contrib.auth.models import User
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.messages import constants
from django.contrib import auth
from receitas.models import Favorito, HistoricoVisualizacao, ReceitaPreparada
# Create your views here.
def cadastro(request):
    if request.method == 'GET':
        return render(request, 'pages/cadastro.html')
    else:
        username = request.POST.get('username')
        senha = request.POST.get('senha')
        confirmar_senha = request.POST.get('confirmar_senha')
        email = request.POST.get('email')
        if not senha == confirmar_senha:
            messages.add_message(
                request, constants.ERROR, 'As senhas não coincídem'
            )
            return redirect('/usuarios/cadastro')

        user = User.objects.filter(username=username)

        if user.exists():
            messages.add_message(
                request,
                constants.ERROR,
                'Já existe um usuário com o mesmo username',
            )
            return redirect('/usuarios/cadastro')

        try:
            user = User.objects.create_user(
                username=username,
                password=confirmar_senha,
                email=email,
            )
            messages.add_message(
                request, constants.SUCCESS, 'Usuário cadastrado com sucesso.'
            )
            return redirect('/usuarios/logar')
        except:
            messages.add_message(
                request, constants.ERROR, 'Erro interno do sistema'
            )
            return redirect('/usuarios/cadastro')


def logar(request):
    if request.method == 'GET':
        return render(request, 'pages/login.html')
    elif request.method == 'POST':
        username = request.POST.get('username')
        senha = request.POST.get('senha')

        user = auth.authenticate(request, username=username, password=senha)
        if user:
            auth.login(request, user)
            messages.add_message(request, constants.SUCCESS, 'Logado!')
            return redirect('home')
        else:
            messages.add_message(
                request, constants.ERROR, 'Username ou senha inválidos'
            )
            return redirect('/usuarios/logar')


def logout(request):
    auth.logout(request)
    return redirect('/usuarios/logar')


def perfil(request):
    if not request.user.is_authenticated:
        return redirect('login')
    favoritos = Favorito.objects.filter(usuario=request.user).select_related('receita', 'receita__categoria')
    preparadas = ReceitaPreparada.objects.filter(usuario=request.user).select_related('receita', 'receita__categoria')
    historico = HistoricoVisualizacao.objects.filter(usuario=request.user).select_related('receita', 'receita__categoria')
    return render(request, 'pages/perfil.html', {
        'favoritos': favoritos,
        'preparadas': preparadas,
        'historico': historico,
    })
