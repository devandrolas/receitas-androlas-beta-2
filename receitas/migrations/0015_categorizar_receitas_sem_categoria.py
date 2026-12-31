from django.db import migrations


def categorizar_receitas_sem_categoria(apps, schema_editor):
    Categoria = apps.get_model('receitas', 'Categoria')
    Receita = apps.get_model('receitas', 'Receita')
    banco = schema_editor.connection.alias

    categorias = {}
    for nome in ('Bolo', 'Massas/salgados', 'Pão', 'Sobremesa'):
        categoria, _ = Categoria.objects.using(banco).get_or_create(nome=nome)
        categorias[nome] = categoria

    receitas = {
        'Pão Caseiro Simples': 'Pão',
        'Bolo de caneca de chocolate': 'Bolo',
    }
    for nome_receita, nome_categoria in receitas.items():
        Receita.objects.using(banco).filter(
            nome__iexact=nome_receita,
            categoria_id__isnull=True,
        ).update(categoria_id=categorias[nome_categoria].pk)


class Migration(migrations.Migration):

    dependencies = [
        ('receitas', '0014_alter_receita_imagem'),
    ]

    operations = [
        migrations.RunPython(
            categorizar_receitas_sem_categoria,
            migrations.RunPython.noop,
        ),
    ]
