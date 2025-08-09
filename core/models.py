from django.db import models
from django.contrib.auth.models import User

#ingresos
class Income(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    source = models.CharField(max_length=100)
    date = models.DateField()

    def __str__(self):
        return self.source
        #  f"{self.user.username} - Ingreso: {self.amount} ({self.source})"

#gastos
class Expense(models.Model):
    CATEGORY_CHOICES=[
        ('Alimentos','Alimentos'),
        ('Transporte','Transporte'),
        ('Vivienda','Vivienda'),
        ('Salud','Salud'),
        ('Educación','Educación'),
        ('Entretenimiento','Entretenimiento'),
        ('Otros','Otros'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES)
    description = models.TextField(blank=True)
    date = models.DateField()

    def __str__(self):
        return self.category


# Income: monto, fuente y fecha del ingreso.

# Expense: monto, categoría (con menú desplegable), descripción opcional y fecha.

# Savings: se calcula con ingresos - gastos por mes. Guardamos resumen mensual.