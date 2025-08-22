from django.shortcuts import render, redirect
from app.models import *
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Logomarca
from app.services.utils import verificar_cpf, verificar_email


# Create your views here.

def entrar(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('index')
        return render(request, 'entrar.html', {'error': 'Credenciais inválidas.'})
    return render(request, 'entrar.html')

def registrar(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        cpf = request.POST.get('cpf')
        if username and password and email and cpf:
            try:
                if verificar_email(email) and verificar_cpf(cpf):
                    usuario_cpf = Usuario.objects.filter(CPF=cpf).first()
                    if usuario_cpf:
                        return render(request, 'registrar.html', {'error': 'CPF já cadastrado.'})
                    usuario_email = Usuario.objects.filter(email=email).first()
                    if usuario_email:
                        return render(request, 'registrar.html', {'error': 'Email já cadastrado.'})
                    usuario = Usuario.objects.create_user(username=username, password=password, email=email, CPF=cpf)
                    login(request, usuario)
                    return redirect('index')
                else:
                    return render(request, 'registrar.html', {'error': 'Email ou CPF inválido.'})
            except Exception as e:
                return render(request, 'registrar.html', {'error': "Nome ou CPF já cadastrado."})
        else:
            return render(request, 'registrar.html', {'error': 'Todos os campos são obrigatórios.'})
    return render(request, 'registrar.html')

@login_required(login_url='entrar')
def sair(request):
    logout(request)
    return redirect('index')

def index(request):
    try:
        logomarcas = Logomarca.listar_logomarcas()
        return render(request, 'index.html', {'logomarcas': logomarcas})
    except Exception as e:
        return render(request, 'index.html')

@login_required(login_url='entrar')
def adicionar_logomarca(request):
    if request.user.is_superuser:
        if request.method == 'POST':
            nome = request.POST.get('nome')
            imagem = request.FILES.get('imagem')
            descricao = request.POST.get('descricao')
            if nome and imagem:
                Logomarca.adicionar_logomarca(nome, imagem, descricao)
                return redirect('index')
            return render(request, 'adicionar_logomarca.html', {'error': 'Os campos "nome" e "imagem" são obrigatórios.'})
        return render(request, 'adicionar_logomarca.html')
    return render(request, 'index.html', {'error': 'Acesso negado.'})

@login_required(login_url='entrar')
def editar_logomarca(request, id):
    if not request.user.is_superuser:
        return render(request, 'index.html', {'error': 'Acesso negado.'})
    try:
        logomarca = Logomarca.obter_logomarca_por_id(id)
    except:
        return render(request, 'index.html', {'error': 'Logomarca não encontrada.'})
    if request.method == 'POST':
        nome = request.POST.get('nome')
        imagem = request.FILES.get('imagem')
        descricao = request.POST.get('descricao')
        if not imagem:
            imagem = logomarca.imagem
        if nome:
            logomarca.editar_logomarca(nome=nome, imagem=imagem, descricao=descricao)
            return redirect('index')
        return render(request, 'editar_logomarca.html', {'logomarca': logomarca, 'error': 'O campo "nome" é obrigatório.'})
    return render(request, 'editar_logomarca.html', {'logomarca': logomarca})

@login_required(login_url='entrar')
def excluir_logomarca(request, id):
    if not request.user.is_superuser:
        return render(request, 'index.html', {'error': 'Acesso negado.'})
    try:
        logomarca = Logomarca.obter_logomarca_por_id(id)
    except:
        return render(request, 'index.html', {'error': 'Logomarca não encontrada.'})
    logomarca.excluir_logomarca()
    return redirect('index')

def votar_logomarca(request, id):
    try:
        logomarca = Logomarca.obter_logomarca_por_id(id)
        usuario = request.user
    except:
        return render(request, 'index.html', {'error': 'Logomarca não encontrada.'})
    if not request.user.is_authenticated:
        logomarcas = Logomarca.listar_logomarcas()
        return render(request, 'index.html', {'error': 'Você precisa se cadastrar para votar.', 'entrar': 'True', 'logomarcas': logomarcas})
    if not usuario.ja_votou():
        logomarca.votar()
        usuario.votar()
        return redirect('index')
    return render(request, 'index.html', {'error': 'Você já votou em uma logomarca.'})


@login_required(login_url='entrar')
def dashboard(request):
    if not request.user.is_superuser:
        return render(request, 'index.html', {'error': 'Acesso negado.'})
    try:
        logomarcas = Logomarca.listar_logomarcas()
        logomarcas_em_ordem = sorted(logomarcas, key=lambda x: x.votos, reverse=True)
        try:
            quantidade_de_alunos = Usuario.objects.filter(is_superuser=False).count()
        except:
            quantidade_de_alunos = 0
        try:
            quantidade_de_votos = sum(logomarca.votos for logomarca in logomarcas)
        except:
            quantidade_de_votos = 0
        return render(request, 'dashboard.html', {'logomarcas': logomarcas_em_ordem, 'quantidade_de_alunos': quantidade_de_alunos, 'quantidade_de_votos': quantidade_de_votos})
    except Exception as e:
        return render(request, 'dashboard.html', {'error': 'Erro ao carregar o dashboard.'})