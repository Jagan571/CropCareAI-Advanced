from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [('cropcare', '0001_initial')]
    operations = [migrations.CreateModel(name='DiseaseScan', fields=[
        ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
        ('image', models.ImageField(upload_to='disease_scans/%Y/%m/%d/')),
        ('created_at', models.DateTimeField(auto_now_add=True)),
        ('disease_name', models.CharField(blank=True, max_length=150)),
        ('confidence', models.FloatField(blank=True, null=True)),
        ('farmer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='disease_scans', to='auth.user')),
    ])]
