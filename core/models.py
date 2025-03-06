from django.db import models
from django.contrib.auth.models import User
from django.utils.timezone import now
from datetime import timedelta
from django.contrib.auth.models import AbstractUser


    

class Category(models.Model):
    """ব্যয়ের ক্যাটাগরি (যেমন: খাবার, যাতায়াত, বিল ইত্যাদি)"""
    name = models.CharField(max_length=100)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="categories")
    
    
    

    def __str__(self):
        return self.name

class Expense(models.Model):
    """ব্যয়ের হিসাব রাখার জন্য মডেল"""
    
    EXPENSE_TYPE_CHOICES = [
        ('expense', 'Expense'),
        ('income', 'Income'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="expenses")
    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    expense_type = models.CharField(max_length=10, choices=EXPENSE_TYPE_CHOICES, default='expense')
    date = models.DateTimeField(default=now)
    currency = models.CharField(max_length=3, default="USD")  # Multi-currency support
    receipt_image = models.ImageField(upload_to='receipts/', null=True, blank=True)  # Bill scanner
    is_recurring = models.BooleanField(default=False)  # Recurring expense
    
    def __str__(self):
        return f"{self.user.username} - {self.amount} {self.currency} ({self.expense_type})"

class RecurringExpense(models.Model):
    """অটো রিকারিং এক্সপেন্স বা ইনকামের জন্য মডেল"""
    RECURRING_TYPE_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="recurring_expenses")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField(blank=True, null=True)
    recurring_type = models.CharField(max_length=10, choices=RECURRING_TYPE_CHOICES, default='monthly')
    start_date = models.DateField(default=now)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.username} - {self.amount} ({self.recurring_type})"

class Budget(models.Model):
    """মাসিক বাজেট সেট করার জন্য মডেল"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="budgets")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    month = models.DateField()
    
    def __str__(self):
        return f"{self.user.username} - {self.category}: {self.amount} Budget"

class Insight(models.Model):
    """ব্যয়ের এনালাইসিস এবং AI ইনসাইট সংরক্ষণ"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="insights")
    total_income = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total_expense = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    top_category = models.CharField(max_length=100, blank=True, null=True)
    recommendation = models.TextField(blank=True, null=True)  # AI Budget Suggestion

    def __str__(self):
        return f"{self.user.username} - Insights"

class Reminder(models.Model):
    """Reminder System - নির্দিষ্ট তারিখে নোটিফিকেশন পাঠানোর জন্য"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reminders")
    expense = models.ForeignKey(Expense, on_delete=models.CASCADE, null=True, blank=True)
    message = models.CharField(max_length=255)
    due_date = models.DateTimeField()
    is_sent = models.BooleanField(default=False)

    def __str__(self):
        return f"Reminder for {self.user.username} - {self.message} on {self.due_date}"
