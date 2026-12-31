from django.db import models
from django.conf import settings
import os

class Categoria(models.Model):
    nome = models.CharField(max_length=100)

    def __str__(self):
        return self.nome
def nome_imagem_receita(instance, filename):
    if instance.pk is None:
        raise ValueError('A receita precisa ter um ID antes de salvar sua imagem.')
    extensao = os.path.splitext(filename)[1]
    return f'receitas/receita{instance.pk}{extensao}'

class Receita(models.Model):
    DIFICULDADE_CHOICES = (
        ('facil', 'Fácil'),
        ('media', 'Média'),
        ('dificil', 'Difícil'),
    )

    nome = models.CharField(max_length=100)
    ingredientes = models.TextField()
    modo_preparo = models.TextField()
    complemento_modo_preparo = models.TextField(blank=True, null=True)
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True, blank=True)
    tempo_preparo = models.CharField(max_length=50, blank=True)
    rendimento = models.CharField(max_length=50, blank=True)
    dificuldade = models.CharField(max_length=10, choices=DIFICULDADE_CHOICES, blank=True)
    economica = models.BooleanField(default=False)
    email = models.EmailField(blank=True, null=True)
    nome_pessoa = models.CharField(max_length=50, blank=True, null=True)
    imagem = models.ImageField(upload_to=nome_imagem_receita, max_length=255)
    imagem_credito = models.CharField(max_length=255, blank=True)
    imagem_fonte_url = models.URLField(blank=True)
    imagem_licenca = models.CharField(max_length=100, blank=True)
    imagem_licenca_url = models.URLField(blank=True)

    def save(self, *args, **kwargs):
        if not self.pk and self.imagem and not self.imagem._committed:
            arquivo_imagem = self.imagem.file
            self.imagem = ''
            super().save(*args, **kwargs)
            self.imagem = arquivo_imagem
            super().save(using=kwargs.get('using'), update_fields=['imagem'])
            return
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nome

    @property
    def imagem_url(self):
        if not self.imagem:
            return ''
        if self.imagem.name.startswith(('http://', 'https://')):
            return self.imagem.name
        if not self.imagem.storage.exists(self.imagem.name):
            return f'{settings.STATIC_URL}receitas/sem-imagem.svg'
        return self.imagem.url


class Favorito(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='receitas_favoritas')
    receita = models.ForeignKey(Receita, on_delete=models.CASCADE, related_name='favoritos')
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['usuario', 'receita'], name='unico_favorito_por_usuario'),
        ]
        ordering = ['-criado_em']

    def __str__(self):
        return f'{self.usuario} — {self.receita}'


class Avaliacao(models.Model):
    NOTA_CHOICES = (
        (1, '1 estrela'),
        (2, '2 estrelas'),
        (3, '3 estrelas'),
        (4, '4 estrelas'),
        (5, '5 estrelas'),
    )

    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='avaliacoes_receitas')
    receita = models.ForeignKey(Receita, on_delete=models.CASCADE, related_name='avaliacoes')
    nota = models.PositiveSmallIntegerField(choices=NOTA_CHOICES)
    comentario = models.TextField(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['usuario', 'receita'], name='unica_avaliacao_por_usuario'),
        ]
        ordering = ['-criado_em']

    def __str__(self):
        return f'{self.receita} — {self.nota} estrelas por {self.usuario}'


class Sugestao(models.Model):
    nome_pessoa = models.CharField(max_length=100)
    assunto_sugestao = models.CharField(max_length=50)
    sugestao = models.TextField()
    email = models.EmailField(default='sem_email@example.com')

    def __str__(self):
        return self.nome_pessoa


class ReceitaPreparada(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='receitas_preparadas')
    receita = models.ForeignKey(Receita, on_delete=models.CASCADE, related_name='marcacoes_preparadas')
    preparada_em = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['usuario', 'receita'], name='unica_receita_preparada'),
        ]


class HistoricoVisualizacao(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='historico_receitas')
    receita = models.ForeignKey(Receita, on_delete=models.CASCADE, related_name='historico_visualizacoes')
    visualizada_em = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['usuario', 'receita'], name='unico_historico_visualizacao'),
        ]
        ordering = ['-visualizada_em']


class SugestaoReceita(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sugestoes_receitas')
    receita = models.ForeignKey(Receita, on_delete=models.CASCADE, related_name='sugestoes_comunidade')
    texto = models.TextField()
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criada_em']

    def __str__(self):
        return f'{self.receita} — sugestão de {self.usuario}'