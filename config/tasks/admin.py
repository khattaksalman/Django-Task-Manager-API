from django.contrib import admin

# Register your models here.


from .models import Category, Task


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'owner', 'created_at')
    search_fields = ('name',)


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'title',
        'owner',
        'status',
        'priority',
        'due_date',
    )

    list_filter = ('status', 'priority')
    search_fields = ('title', 'description')
