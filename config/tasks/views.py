from django.shortcuts import render

# Create your views here.

from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated

from .models import Task, Category
from .serializers import TaskSerializer, CategorySerializer
from .permissions import IsOwner

from .filters import TaskFilter
from rest_framework.decorators import action
from rest_framework.response import Response

from django.db.models import Count, Q
from django.utils import timezone
class TaskViewSet(ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated,IsOwner]
    filterset_class = TaskFilter
    search_fields = ['title', 'description']
    ordering_fields = ['due_date', 'created_at', 'status']
    ordering = ['-created_at']
    def get_queryset(self):
        return Task.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(
    detail=False,
    methods=['get'],
    url_path='stats'
    )
    def stats(self, request):
       queryset = self.get_queryset()
       today = timezone.localdate()

       total = queryset.count() 
       by_status = queryset.aggregate(
       todo=Count('id', filter=Q(status='todo')),
       in_progress=Count('id', filter=Q(status='in_progress')),
       done=Count('id', filter=Q(status='done')),
       )

       by_priority = queryset.aggregate(
       low=Count('id', filter=Q(priority='low')),
       medium=Count('id', filter=Q(priority='medium')),
       high=Count('id', filter=Q(priority='high')),
       )
       overdue = queryset.filter(
       due_date__lt=today
       ).exclude(status='done').count()

       due_today = queryset.filter(
       due_date=today
       ).count()
       done_count = by_status['done']

       completion_rate = round(
       (done_count / total) * 100, 2
       ) if total else 0
       return Response({
        'total': total,
        'by_status': by_status,
        'by_priority': by_priority,
        'overdue': overdue,
        'due_today': due_today,
        'completion_rate': completion_rate,
       })

class CategoryViewSet(ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated,IsOwner]
    ordering = ['-created_at']
    def get_queryset(self):
       return Category.objects.filter(owner=self.request.user)
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
