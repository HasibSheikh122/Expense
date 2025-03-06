from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils.timezone import now
from .models import Expense, Category, Budget, Insight, Reminder, RecurringExpense
from django.db.models import Sum
from .forms import ExpenseForm, RecurringExpenseForm, CategoryForm, ReminderForm, BudgetForm
from django.core.paginator import Paginator

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from .models import Expense, Budget, Reminder, RecurringExpense, Insight, Category
from decimal import Decimal

from django.contrib import messages


from django.db.models import Sum


@login_required
def dashboard(request):
    """User Dashboard View"""
    user = request.user
    
    # মোট আয় ও ব্যয়
    total_income = Expense.objects.filter(user=user, expense_type="income").aggregate(Sum("amount"))["amount__sum"] or 0
    total_expense = Expense.objects.filter(user=user, expense_type="expense").aggregate(Sum("amount"))["amount__sum"] or 0
    
    # বাজেট ব্যবহৃত পরিমাণ
    budget_used = Budget.objects.filter(user=user).aggregate(Sum("amount"))["amount__sum"] or 0

    # **সবচেয়ে বেশি খরচ হওয়া ক্যাটাগরিগুলোর তালিকা**
    top_categories = Expense.objects.filter(user=user, expense_type="expense") \
        .values("category__name") \
        .annotate(total=Sum("amount")) \
        .order_by("-total")[:5]  # শীর্ষ ৫টি ক্যাটাগরি দেখাবে
    
    # সবচেয়ে বেশি খরচ হওয়া ক্যাটাগরি
    top_category = Expense.objects.filter(user=user, expense_type='expense').values("category__name") \
    .annotate(total=Sum("amount")) \
    .order_by("-total") \
    .first()
    top_category_name = top_category["category__name"] if top_category else "N/A"
    
    # Insights আপডেট বা তৈরি করা
    insight, created = Insight.objects.get_or_create(user=user)
    insight.total_income = total_income
    insight.total_expense = total_expense
    insight.top_category = top_category_name
    
    # AI Budget Suggestion (সিম্পল লজিক)
    if total_expense > total_income:
        insight.recommendation = "⚠️ আপনার ব্যয় আপনার আয়ের চেয়ে বেশি, ব্যয় কমানোর চেষ্টা করুন!"
    elif total_expense > (total_income * Decimal('0.7')):
        insight.recommendation = "📊 আপনি আপনার আয়ের ৭০% খরচ করে ফেলেছেন, বাজেটে নজর দিন।"
    else:
        insight.recommendation = "✅ আপনার ব্যয় নিয়ন্ত্রণে আছে, ভালোভাবে পরিকল্পনা করুন।"
    
    insight.save()
    
    # পেন্ডিং রিমাইন্ডার ও রিকারিং এক্সপেন্স
    pending_reminders = Reminder.objects.filter(user=user, is_sent=False).count()
    total_recurring_expenses = RecurringExpense.objects.filter(user=user, is_active=True).aggregate(Sum("amount"))["amount__sum"] or 0
    active_recurring_expenses = RecurringExpense.objects.filter(user=user, is_active=True)
    
    context = {
        "total_income": total_income,
        "total_expense": total_expense,
        "budget_used": budget_used,
        "top_category": top_category_name,
        "top_categories": top_categories,
        "insights": insight,  # নতুনভাবে ইনসাইট পাঠানো হলো
        "pending_reminders": pending_reminders,
        "total_recurring_expenses": total_recurring_expenses,
        "active_recurring_expenses": active_recurring_expenses
    }
    return render(request, "tracker/dashboard.html", context)




def update_insights(user):
    """ ইউজারের ব্যয়ের ইনসাইট আপডেট করবে """
    
    # মোট আয় এবং ব্যয় বের করা
    total_income = Expense.objects.filter(user=user, expense_type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = Expense.objects.filter(user=user, expense_type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
    
    # সবচেয়ে বেশি খরচ করা ক্যাটাগরি বের করা
    top_category = Expense.objects.filter(user=user, expense_type='expense') \
        .values('category__name') \
        .annotate(total_spent=Sum('amount')) \
        .order_by('-total_spent') \
        .first()

    # AI Recommendation System (Simple Logic)
    if total_expense > (total_income * Decimal(0.7)):
        recommendation = "আপনার ব্যয়ের পরিমাণ আপনার আয়ের ৭০% ছাড়িয়ে গেছে! দয়া করে বাজেট ঠিক করুন।"
    elif top_category:
        recommendation = f"আপনার ব্যয়ের প্রধান খাত: {top_category['category__name']}. এখানে কিছু খরচ কমানো যেতে পারে।"
    else:
        recommendation = "আপনার ব্যয়ের ধরন এখনো পরিষ্কার নয়। আরো ডাটা প্রয়োজন।"
    
    # ইনসাইট আপডেট বা তৈরি করা
    insight, created = Insight.objects.update_or_create(
        user=user,
        defaults={
            "total_income": total_income,
            "total_expense": total_expense,
            "top_category": top_category['category__name'] if top_category else None,
            "recommendation": recommendation,
        }
    )
    
    return insight


@login_required
def add_expense(request):
    """নতুন খরচ যোগ করুন"""
    if request.method == "POST":
        form = ExpenseForm(request.POST, user=request.user)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user
            expense.save()
            update_insights(request.user)

            messages.success(request, "খরচ সফলভাবে যোগ করা হয়েছে।")
            return redirect("dashboard")
        else:
            messages.error(request, "ফর্মটি সঠিকভাবে পূরণ করুন।")
    else:
        form = ExpenseForm(user=request.user)

    return render(request, "tracker/add_expense.html", {"form": form})



@login_required
def income_dashboard(request):
    """ইনকাম ড্যাশবোর্ড (pagination সহ)"""
    incomes = Expense.objects.filter(user=request.user, expense_type='income').order_by('-date')

    # Pagination (প্রতি পেজে ১০টি ইনকাম দেখাবে)
    paginator = Paginator(incomes, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Data for Chart.js
    dates = [income.date.strftime('%Y-%m-%d') for income in incomes]
    amounts = [float(income.amount) for income in incomes]

    # Pie Chart Data (Category-wise distribution)
    category_data = {}
    for income in incomes:
        category_name = income.category.name if income.category else "Uncategorized"
        category_data[category_name] = category_data.get(category_name, 0) + float(income.amount)

    categories = list(category_data.keys())
    category_amounts = list(category_data.values())

    return render(request, 'expance/income.html', {
        'page_obj': page_obj,  # Pagination object
        'dates': dates,
        'amounts': amounts,
        'categories': categories,
        'category_amounts': category_amounts,
    })

@login_required
def expense_dashboard(request):
    """খরচের ড্যাশবোর্ড (pagination সহ)"""
    expenses = Expense.objects.filter(user=request.user, expense_type='expense').order_by('-date')

    # Pagination (প্রতি পেজে ১০টি খরচ দেখাবে)
    paginator = Paginator(expenses, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Data for Charts
    dates = [expense.date.strftime("%Y-%m-%d") for expense in expenses]
    amounts = [float(expense.amount) for expense in expenses]

    # Pie Chart Data (Category-wise expense distribution)
    category_data = {}
    for expense in expenses:
        if expense.category:
            category_name = expense.category.name
            category_data[category_name] = category_data.get(category_name, 0) + float(expense.amount)

    categories = list(category_data.keys())
    category_amounts = list(category_data.values())

    return render(request, 'expance/expense.html', {
        'page_obj': page_obj,  # Pagination object
        'dates': dates,
        'amounts': amounts,
        'categories': categories,
        'category_amounts': category_amounts,
    })





@login_required
def edit_expense(request, expense_id):
    """খরচ বা আয় সম্পাদনা করুন"""
    expense = get_object_or_404(Expense, id=expense_id, user=request.user)  # ইউজার ভিত্তিক ফিল্টার

    if request.method == 'POST':
        form = ExpenseForm(request.POST, request.FILES, instance=expense)
        form.fields['category'].queryset = Category.objects.filter(user=request.user)  # ইউজারের ক্যাটাগরি
        
        if form.is_valid():
            form.save()
            messages.success(request, "খরচ সফলভাবে আপডেট করা হয়েছে।")
            return redirect('expense_dashboard' if expense.expense_type == 'expense' else 'income_dashboard')
        else:
            messages.error(request, "ফর্মটি সঠিকভাবে পূর্ণ হয়নি।")
    else:
        form = ExpenseForm(instance=expense)
        form.fields['category'].queryset = Category.objects.filter(user=request.user)  # ইউজারের ক্যাটাগরি

    return render(request, 'tracker/edit_expense.html', {'form': form, 'expense': expense})

@login_required
def delete_expense(request, expense_id):
    """খরচ বা আয় মুছুন"""
    expense = get_object_or_404(Expense, id=expense_id, user=request.user)
    if request.method == 'POST':
        expense.delete()
        messages.success(request, "খরচ বা আয় সফলভাবে মুছে ফেলা হয়েছে।")
        return redirect('expense_dashboard' if expense.expense_type == 'expense' else 'income_dashboard')
    return render(request, 'tracker/ex_confirm_delete.html', {'expense': expense})

@login_required
def expense_overview(recurring_expenses):
    """Helper function to get recurring types and amounts for chart"""
    recurring_types = []
    amounts = []
    for expense in recurring_expenses:
        recurring_types.append(expense.get_recurring_type_display())  # human-readable format
        amounts.append(expense.amount)
    return recurring_types, amounts

@login_required
def recurring_expenses_detail(request):
    """Recurring Expenses Detail View with Pagination"""
    user = request.user
    recurring_expenses = RecurringExpense.objects.filter(user=user, is_active=True).order_by('-start_date')

    # Pagination (প্রতি পেজে ১০টি recurring expense দেখাবে)
    paginator = Paginator(recurring_expenses, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Prepare data for charts
    recurring_types = [expense.get_recurring_type_display() for expense in recurring_expenses]
    amounts = [float(expense.amount) for expense in recurring_expenses]  # Convert Decimal to float

    context = {
        'page_obj': page_obj,  # Pagination object
        'recurring_types': recurring_types,
        'amounts': amounts,
    }
    return render(request, "tracker/recurring_expenses_detail.html", context)

@login_required
def edit_recurring_expense(request, id):
    """Edit Recurring Expense"""
    expense = get_object_or_404(RecurringExpense, id=id, user=request.user)  # ইউজার ভিত্তিক ফিল্টার
    if request.method == "POST":
        form = RecurringExpenseForm(request.POST, instance=expense)
        form.fields['category'].queryset = Category.objects.filter(user=request.user)  # ইউজারের ক্যাটাগরি
        if form.is_valid():
            form.save()
            return redirect('recurring')  # Redirect to the recurring expenses list page
    else:
        form = RecurringExpenseForm(instance=expense)
        form.fields['category'].queryset = Category.objects.filter(user=request.user)  # ইউজারের ক্যাটাগরি
    return render(request, 'tracker/edit_recurring_expense.html', {'form': form, 'expense': expense})

@login_required
def delete_recurring_expense(request, id):
    """Delete Recurring Expense"""
    expense = get_object_or_404(RecurringExpense, id=id)
    if request.method == "POST":
        expense.delete()
        return redirect('recurring')  # Redirect to the recurring expenses list page
    return render(request, 'tracker/confirm_delete.html', {'expense': expense})

@login_required
def add_recurring_expense(request):
    """View to add a recurring expense"""
    if request.method == "POST":
        form = RecurringExpenseForm(request.POST, user=request.user)  # Pass user to form
        if form.is_valid():
            form.instance.user = request.user  # Save expense for current user
            form.save()
            return redirect('recurring')  # Redirect to list page after saving
    else:
        form = RecurringExpenseForm(user=request.user)  # Pass user to form
    return render(request, 'tracker/add_recurring_expense.html', {'form': form})

# Category Section
@login_required
def add_category(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user  # Logged-in user set করবো
            category.save()
            return redirect('category_list')  # Success হলে list পেজে যাবে
    else:
        form = CategoryForm()
    
    return render(request, "categories/add_category.html", {"form": form})


@login_required
def category_list(request):
    # শুধু বর্তমান ইউজারের ক্যাটাগরি নিয়ে আসছি
    categories = Category.objects.filter(user=request.user)
    # Pagination setup - 10 ক্যাটাগরি প্রতি পেজে
    paginator = Paginator(categories, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    # pagination সহ categories পাঠানো
    return render(request, "categories/category_list.html", {"categories": page_obj})

# Edit Category
@login_required
def edit_category(request, id):
    category = get_object_or_404(Category, id=id)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            return redirect('category_list')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'categories/edit_category.html', {'form': form})

# Delete Category
@login_required
def delete_category(request, id):
    category = get_object_or_404(Category, id=id)
    if request.method == 'POST':
        category.delete()
        return redirect('category_list')
    return render(request, 'categories/delete_category.html', {'category': category})

@login_required
def reminder_list(request):
    """সকল রিমাইন্ডার দেখানোর ভিউ"""
    reminders = Reminder.objects.filter(user=request.user).order_by("due_date")
    return render(request, "reminder/reminder_list.html", {"reminders": reminders})

@login_required
def add_reminder(request):
    """নতুন রিমাইন্ডার যোগ করার ভিউ"""
    if request.method == "POST":
        form = ReminderForm(request.POST)
        if form.is_valid():
            reminder = form.save(commit=False)
            reminder.user = request.user
            reminder.save()
            messages.success(request, "নতুন রিমাইন্ডার সফলভাবে যোগ করা হয়েছে!")
            return redirect("reminder_list")
    else:
        form = ReminderForm()
    
    return render(request, "reminder/add_reminder.html", {"form": form})

@login_required
def edit_reminder(request, id):
    """রিমাইন্ডার এডিট করার ভিউ"""
    reminder = get_object_or_404(Reminder, id=id, user=request.user)
    if request.method == "POST":
        form = ReminderForm(request.POST, instance=reminder)
        if form.is_valid():
            form.save()
            messages.success(request, "রিমাইন্ডার সফলভাবে আপডেট করা হয়েছে!")
            return redirect("reminder_list")
    else:
        form = ReminderForm(instance=reminder)

    return render(request, "reminder/edit_reminder.html", {"form": form})

@login_required
def delete_reminder(request, id):
    """রিমাইন্ডার ডিলিট করার ভিউ"""
    reminder = get_object_or_404(Reminder, id=id, user=request.user)
    if request.method == "POST":
        reminder.delete()
        messages.success(request, "রিমাইন্ডার মুছে ফেলা হয়েছে!")
        return redirect("reminder_list")

    return render(request, "reminder/delete_reminder.html", {"reminder": reminder})

@login_required
def budget_list(request):
    """সকল বাজেট দেখানোর জন্য ভিউ (pagination সহ)"""
    budgets = Budget.objects.filter(user=request.user).order_by('-month')
    # Pagination (প্রতি পেজে ১০টি বাজেট দেখাবে)
    paginator = Paginator(budgets, 5)  
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    # Prepare data for the pie chart and bar chart
    labels = []
    amounts = []
    for budget in page_obj:  # শুধু বর্তমান পেজের বাজেট ব্যবহার করবো
        labels.append(budget.category.name if budget.category else 'Uncategorized')
        amounts.append(float(budget.amount))
    # Data for the bar chart (grouping by month)
    months = {}
    for budget in budgets:  # পুরো queryset ব্যবহার করবো
        month = budget.month.strftime("%Y-%m")  # Group by month (year-month format)
        if month not in months:
            months[month] = 0
        months[month] += float(budget.amount)
    
    month_labels = list(months.keys())
    month_values = list(months.values())
    
    return render(request, 'budget/budget_list.html', {
        'page_obj': page_obj,  # পেজিনেশন অবজেক্ট পাঠাচ্ছি
        'labels': labels,
        'amounts': amounts,
        'month_labels': month_labels,
        'month_values': month_values,
    })


@login_required
def add_budget(request):
    """নতুন বাজেট যোগ করার জন্য ভিউ"""
    if request.method == "POST":
        form = BudgetForm(request.POST)
        if form.is_valid():
            budget = form.save(commit=False)
            budget.user = request.user  # ব্যবহারকারী সেট করা
            budget.save()
            return redirect('budget_list')
    else:
        form = BudgetForm()
    return render(request, 'budget/add_budget.html', {'form': form})

@login_required
def edit_budget(request, budget_id):
    """বাজেট সম্পাদনা করার জন্য ভিউ"""
    budget = get_object_or_404(Budget, id=budget_id, user=request.user)
    if request.method == "POST":
        form = BudgetForm(request.POST, instance=budget)
        if form.is_valid():
            form.save()
            return redirect('budget_list')
    else:
        form = BudgetForm(instance=budget)
    return render(request, 'budget/edit_budget.html', {'form': form})

@login_required
def delete_budget(request, budget_id):
    """বাজেট মুছে ফেলার জন্য ভিউ"""
    budget = get_object_or_404(Budget, id=budget_id, user=request.user)
    if request.method == "POST":
        budget.delete()
        return redirect('budget_list')
    return render(request, 'budget/delete_budget.html', {'budget': budget})





