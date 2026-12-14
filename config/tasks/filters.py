import django_filters

from django.utils import timezone

from .models import Task
from .models import Task, Category

class TaskFilter(django_filters.FilterSet):
    due_before = django_filters.DateFilter(
        field_name='due_date',
        lookup_expr='lte'
    )

    due_after = django_filters.DateFilter(
        field_name='due_date',
        lookup_expr='gte'
    )
    overdue = django_filters.BooleanFilter(
    method='filter_overdue'
    )
    category = django_filters.ModelChoiceFilter(
    queryset=Category.objects.none()
    )

    def __init__(self, *args, **kwargs):
      super().__init__(*args, **kwargs)

      if self.request and self.request.user.is_authenticated:
         self.filters['category'].queryset = Category.objects.filter(
             owner=self.request.user
         )

    def filter_overdue(self, queryset, name, value):
       if value:
          return queryset.filter(
             due_date__lt=timezone.localdate()
          ).exclude(status='done')

       return queryset

    class Meta:
      model = Task
      fields = ['status', 'priority', 'category']