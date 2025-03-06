from django import forms
from .models import Expense, Category, RecurringExpense, Reminder, Budget

class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ["category", "amount", "description", "expense_type"]

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields["category"].queryset = Category.objects.filter(user=user)

    amount = forms.FloatField(
        min_value=0.01,
        error_messages={"min_value": "Amount must be a positive number."},
        widget=forms.NumberInput(attrs={"class": "form-control", "placeholder": "Enter amount"})
    )
    description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Enter description"})
    )
    expense_type = forms.ChoiceField(
        choices=[("income", "Income"), ("expense", "Expense")],
        widget=forms.Select(attrs={"class": "form-control"})
    )


class RecurringExpenseForm(forms.ModelForm):
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            # শুধুমাত্র লগইন করা ইউজারের ক্যাটাগরি ফিল্টার করো
            self.fields['category'].queryset = Category.objects.filter(user=user)

    class Meta:
        model = RecurringExpense
        fields = ['category', 'amount', 'description', 'recurring_type', 'start_date', 'is_active']



class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']
        labels = {'name': 'Category Name'}

class ReminderForm(forms.ModelForm):
    class Meta:
        model = Reminder
        fields = ["expense", "message", "due_date"]
        widgets = {
            "due_date": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }

class BudgetForm(forms.ModelForm):
    class Meta:
        model = Budget
        fields = ['category', 'amount', 'month']
        widgets = {
            'month': forms.DateInput(attrs={'type': 'date'}),
        }

