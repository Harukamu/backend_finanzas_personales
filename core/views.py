from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action  
from rest_framework.response import Response
from django.db.models.functions import TruncMonth
from django.db.models import Sum
from .models import Income, Expense 
from .serializers import IncomeSerializer, ExpenseSerializer 

class IncomeViewSet(viewsets.ModelViewSet):
    serializer_class = IncomeSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Income.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'], url_path='monthly')
    def resumen_mensual(self, request):
        user = request.user
        mes = request.query_params.get("mes")
        if not mes:
            return Response({"error": "Falta el parámetro 'mes'."}, status=400)
        try:
            year, month = map(int, mes.split("-"))
        except ValueError:
            return Response({"error": "Formato de mes inválido. Usa YYYY-MM."}, status=400)

        ingresos = Income.objects.filter(user=user, date__year=year, date__month=month).aggregate(total=Sum('amount'))['total'] or 0
        gastos = Expense.objects.filter(user=user, date__year=year, date__month=month).aggregate(total=Sum('amount'))['total'] or 0

        return Response({
            "ingresos": ingresos,
            "gastos": gastos,
        })

    @action(detail=False, methods=['get'], url_path='monthly-summary')
    def ingresos_por_mes(self, request):
        user = request.user
        ingresos = (
            Income.objects.filter(user=user)
            .annotate(month=TruncMonth('date'))
            .values('month')
            .annotate(total=Sum('amount'))
            .order_by('month')
        )
        return Response(ingresos)

class ExpenseViewSet(viewsets.ModelViewSet):
    serializer_class = ExpenseSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Expense.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'], url_path='top-expenses')
    def ranking_categorias(self, request):
        user = request.user
        ranking = Expense.objects.filter(user=user).values('category').annotate(total=Sum('amount')).order_by('-total')
        return Response(ranking)

    @action(detail=False, methods=['get'], url_path='monthly-summary')
    def gastos_por_mes(self, request):
        user = request.user
        gastos = (
            Expense.objects.filter(user=user)
            .annotate(month=TruncMonth('date'))
            .values('month')
            .annotate(total=Sum('amount'))
            .order_by('month')
        )
        return Response(gastos)
    
    @action(detail=False, methods=['get'], url_path='highest-records')
    def gastos_individuales_mas_altos(self, request):
        user = request.user
        top_gastos = (
            Expense.objects.filter(user=user)
            .order_by('-amount')[:5]  # Los 5 más altos
            .values('category', 'amount')
        )
        return Response(top_gastos)


    # def perform_update(self, serializer):
    #     user = self.request.user
    #     month = serializer.validated_data['month']
    #     income_total = Income.objects.filter(user=user, date__year=month.year, date__month=month.month).aggregate(total=Sum('amount'))['total'] or 0
    #     expense_total = Expense.objects.filter(user=user, date__year=month.year, date__month=month.month).aggregate(total=Sum('amount'))['total'] or 0
    #     saved = income_total - expense_total
    #     serializer.save(user=user, saved_amount=saved)

#perform_create asegura que el usuario autenticado se guarde automáticamente, 
# sin necesidad de enviarlo desde el frontend.
# Vistas API