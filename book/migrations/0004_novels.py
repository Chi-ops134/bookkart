from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('book', '0003_attempt'),
    ]

    operations = [
        migrations.AlterField(
            model_name='product',
            name='category',
            field=models.CharField(choices=[('1Y', 'FIRST YEAR'), ('2Y', 'SECOND YEAR'), ('3Y', 'THIRD YEAR'), ('4Y', 'FINAL YEAR'), ('GH', 'MATHS'), ('CR', 'GRAPHICS'), ('IC', 'ENGLISH'), ('MS', 'GRAPH THEORY'), ('ML', 'LABCOAT'), ('NV', 'NOVELS'), ('OT', 'OTHER PRODUCTS')], max_length=2),
        ),
    ]
