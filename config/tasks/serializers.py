
from rest_framework import serializers
from .models import Category, Task


class CategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = ['id', 'name', 'created_at']
        read_only_fields = ['id', 'created_at']

class TaskSerializer(serializers.ModelSerializer):

    owner = serializers.ReadOnlyField(source='owner.username')
    category = serializers.PrimaryKeyRelatedField(
    queryset=Category.objects.none(),
    required=False,
    allow_null=True
    )

    class Meta:
        model = Task
        fields = [
            'id',
            'title',
            'description',
            'status',
            'priority',
            'due_date',
            'category',
            'owner',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'owner',
            'created_at',
            'updated_at',
        ]
    def __init__(self, *args, **kwargs):
      super().__init__(*args, **kwargs)

      request = self.context.get('request')

      if request and request.user.is_authenticated:
        self.fields['category'].queryset = Category.objects.filter(
            owner=request.user
        )    

    def validate_due_date(self, value):
        from datetime import date

        if self.instance is None and value and value < date.today():
            raise serializers.ValidationError(
                "Due date cannot be in the past."
            )

        return value
