from django.urls import path
from . import views


urlpatterns = [
    path('home/', views.home, name="home_legacy"),
    path('acesso/', views.acesso, name="acesso"),
    path('adicionar/', views.adicionar_receita, name='adicionar_receita'),
    path('sugestao/', views.sugestao, name="sugestao"),
    path('paes/', views.paes, name='paes'),
    path('bolos/', views.bolos, name='bolos'),
    path('outras_sobremesas/', views.outras_sobremesas, name='outras_sobremesas'),
    path('outras_massas_e_salgados/', views.outras_massas_e_salgados, name='outras_massas_e_salgados'),
    path('economicas/', views.receitas_economicas, name='receitas_economicas'),
    path('categoria/<int:categoria_id>/', views.receitas_por_categoria, name='receitas_por_categoria'),
    path('buscar/', views.buscar_receitas, name='buscar_receitas'),
    path('receita<int:num_receita>/', views.exibir_receita, name='exibir_receita'),
    path('receita<int:num_receita>/favorito/', views.alternar_favorito, name='alternar_favorito'),
    path('receita<int:num_receita>/avaliar/', views.avaliar_receita, name='avaliar_receita'),
    path('receita<int:num_receita>/preparada/', views.alternar_preparada, name='alternar_preparada'),
    path('receita<int:num_receita>/sugestao/', views.sugerir_melhoria_receita, name='sugerir_melhoria_receita'),
    path('receita<int:num_receita>/imprimir/', views.imprimir_receita, name='imprimir_receita'),

]
