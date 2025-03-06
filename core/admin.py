from django.contrib import admin
from .models import Category, Expense, RecurringExpense, Budget, Insight, Reminder

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'user')
    search_fields = ('name',)

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('user', 'category', 'amount', 'expense_type', 'date', 'currency', 'is_recurring')
    list_filter = ('expense_type', 'date', 'is_recurring')
    search_fields = ('user__username', 'category__name', 'description')
    readonly_fields = ('date',)  # Date পরিবর্তন করা যাবে না

@admin.register(RecurringExpense)
class RecurringExpenseAdmin(admin.ModelAdmin):
    list_display = ('user', 'category', 'amount', 'recurring_type', 'start_date', 'is_active')
    list_filter = ('recurring_type', 'is_active')
    search_fields = ('user__username', 'category__name')

@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ('user', 'category', 'amount', 'month')
    search_fields = ('user__username', 'category__name')

@admin.register(Insight)
class InsightAdmin(admin.ModelAdmin):
    list_display = ('user', 'total_income', 'total_expense', 'top_category')
    search_fields = ('user__username', 'top_category')

@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = ('user', 'message', 'due_date', 'is_sent')
    list_filter = ('is_sent',)
    search_fields = ('user__username', 'message')
