from django import forms
from .models import Avaliacao, Categoria, Receita, Sugestao, SugestaoReceita

class ReceitaForm(forms.ModelForm):
    categoria = forms.ModelChoiceField(
        queryset=Categoria.objects.exclude(nome__iexact='Sem Categoria').order_by('nome'),
        empty_label='Selecione uma categoria',
    )

    class Meta:
        model = Receita
        fields = [
            'nome', 'categoria', 'tempo_preparo', 'rendimento', 'dificuldade',
            'ingredientes', 'modo_preparo', 'nome_pessoa', 'email', 'imagem',
        ]


class AvaliacaoForm(forms.ModelForm):
    nota = forms.ChoiceField(
        choices=[('', 'Selecione uma nota')] + list(Avaliacao.NOTA_CHOICES),
        label='Sua avaliação',
    )

    class Meta:
        model = Avaliacao
        fields = ['nota', 'comentario']
        labels = {'comentario': 'Comentário'}
        widgets = {
            'comentario': forms.Textarea(attrs={'rows': 4, 'placeholder': 'O que achou desta receita?'}),
        }

class SugestaoForm(forms.ModelForm):
    class Meta:
        model = Sugestao
        fields = ['nome_pessoa', 'assunto_sugestao', 'sugestao', 'email']


class SugestaoReceitaForm(forms.ModelForm):
    class Meta:
        model = SugestaoReceita
        fields = ['texto']
        labels = {'texto': 'Sugestão para melhorar esta receita'}
        widgets = {
            'texto': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Sugira um ingrediente, uma etapa ou uma melhoria...',
            }),
        }
