from django.contrib import admin
from django.urls import path
from core.views import dashboard, add_expense, recurring_expenses_detail, edit_recurring_expense, delete_recurring_expense, add_recurring_expense, add_category, category_list, edit_category, delete_category,income_dashboard,expense_dashboard, edit_expense, delete_expense, reminder_list, edit_reminder, add_reminder, delete_reminder, budget_list, add_budget, edit_budget, delete_budget
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path("", dashboard, name="dashboard"),  # Homepage (Login Required)
    path("add-expense/", add_expense, name="add_expense"),  # Requires Login
    path('income/', income_dashboard, name='income_dashboard'),
    path('expense/', expense_dashboard, name='expense_dashboard'),
    path('expense/edit/<int:expense_id>/', edit_expense, name='edit_expense'),
    path('expense/delete/<int:expense_id>/', delete_expense, name='delete_expense'),


    path('recurring-expenses/', recurring_expenses_detail, name='recurring'),
    path('recurring-expenses/edit/<int:id>/', edit_recurring_expense, name='edit_recurring_expense'),
    path('recurring-expenses/delete/<int:id>/', delete_recurring_expense, name='delete_recurring_expense'),
    path('recurring-expenses/add/', add_recurring_expense, name='add_recurring_expense'),
    
    path("add/", add_category, name="add_category"),
    path("list/", category_list, name="category_list"),
    path('<int:id>/edit/', edit_category, name='edit_category'),
    path('<int:id>/delete/', delete_category, name='delete_category'),


    # Reminder
    path("reminders/", reminder_list, name="reminder_list"),
    path("reminders/add/", add_reminder, name="add_reminder"),
    path("reminders/edit/<int:id>/", edit_reminder, name="edit_reminder"),
    path("reminders/delete/<int:id>/", delete_reminder, name="delete_reminder"),


    # Budget
    path('budgets/', budget_list, name='budget_list'),
    path('budgets/add/', add_budget, name='add_budget'),
    path('budgets/edit/<int:budget_id>/', edit_budget, name='edit_budget'),
    path('budgets/delete/<int:budget_id>/', delete_budget, name='delete_budget'),


   



    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/login/'), name='logout'),
]
