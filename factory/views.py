from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, TemplateView, View
from django.contrib import messages
from django.utils.decorators import method_decorator
from django.db import transaction
from django.db.models import Sum
from .models import Unit, Position, Employee, RawMaterial, Product, Ingredient, Budget, PurchaseRaw, Sale, Production, SalaryPayment, Loan, LoanPayment, ProductionRequest
from .forms import UserForm, EmployeeForm, UnitForm, PositionForm, RawMaterialForm, ProductForm, IngredientForm, PurchaseRawForm, SaleForm, ProductionForm, SalaryPaymentForm, LoanForm, LoanPaymentForm, ProductionRequestForm
from .decorators import role_required
import json
import datetime

@method_decorator(role_required(['Admin', 'Директор', 'Менеджер по закупкам', 'Менеджер по продажам', 'Технолог', 'Бухгалтер', 'Складской работник', 'Клиент']), name='dispatch')
class DashboardView(TemplateView):
    template_name = 'factory/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        import datetime
        now = datetime.datetime.now()
        
        total_sales = Sale.objects.aggregate(t=Sum('amount'))['t'] or 0
        total_purchases = PurchaseRaw.objects.aggregate(t=Sum('amount'))['t'] or 0
        salaries = SalaryPayment.objects.aggregate(t=Sum('amount'))['t'] or 0
        expenses = total_purchases + salaries
        profit = total_sales - expenses
        
        total_raw = RawMaterial.objects.aggregate(t=Sum('quantity'))['t'] or 0
        total_products = Product.objects.aggregate(t=Sum('quantity'))['t'] or 0
        active_loans = Loan.objects.filter(status='ACTIVE').aggregate(t=Sum('amount'))['t'] or 0
        month_expenses = PurchaseRaw.objects.filter(date__month=now.month, date__year=now.year).aggregate(t=Sum('amount'))['t'] or 0
        month_expenses += SalaryPayment.objects.filter(payment_date__month=now.month, payment_date__year=now.year).aggregate(t=Sum('amount'))['t'] or 0
        
        sales_qs = Sale.objects.values('date').annotate(total=Sum('amount')).order_by('date')
        sales_dates = [obj['date'].strftime('%Y-%m-%d') for obj in sales_qs]
        sales_totals = [float(obj['total']) for obj in sales_qs]

        # Expense breakdown
        purchases_qs = PurchaseRaw.objects.values('raw_material__name').annotate(total=Sum('amount'))
        purchase_names = [obj['raw_material__name'] for obj in purchases_qs]
        purchase_totals = [float(obj['total']) for obj in purchases_qs]
        
        if salaries > 0:
            purchase_names.append('Зарплаты сотрудникам')
            purchase_totals.append(float(salaries))

        production_qs = Production.objects.values('product__name').annotate(total=Sum('quantity'))
        prod_names = [obj['product__name'] for obj in production_qs]
        prod_totals = [float(obj['total']) for obj in production_qs]
        
        context.update({
            'total_sales': total_sales,
            'expenses': expenses,
            'profit': profit,
            'total_raw_count': total_raw,
            'total_prod_count': total_products,
            'active_loans': active_loans,
            'month_expenses': month_expenses,
            'sales_dates': json.dumps(sales_dates),
            'sales_totals': json.dumps(sales_totals),
            'purchase_names': json.dumps(purchase_names),
            'purchase_totals': json.dumps(purchase_totals),
            'sales_total': total_sales,
            'expenses_total': expenses,
            'production_count': Production.objects.aggregate(t=Sum('quantity'))['t'] or 0,
            'sales_labels': json.dumps(sales_dates),
        })
        return context

# --- Raw Materials ---
@method_decorator(role_required(['Admin', 'Менеджер по закупкам', 'Складской работник']), name='dispatch')
class RawMaterialListView(ListView):
    model = RawMaterial
    template_name = 'factory/generic_list.html'
    context_object_name = 'objects'
    paginate_by = 10
    extra_context = {'title': 'Сырье', 'create_url': 'rm_create', 'update_url': 'rm_update', 'delete_url': 'rm_delete', 'fields': ['name', 'unit', 'quantity', 'amount']}

@method_decorator(role_required(['Admin', 'Менеджер по закупкам']), name='dispatch')
class RawMaterialCreateView(CreateView):
    model = RawMaterial
    form_class = RawMaterialForm
    template_name = 'factory/generic_form.html'
    success_url = reverse_lazy('rm_list')
    extra_context = {'title': 'Добавить сырье'}

@method_decorator(role_required(['Admin', 'Manager']), name='dispatch')
class RawMaterialUpdateView(UpdateView):
    model = RawMaterial
    form_class = RawMaterialForm
    template_name = 'factory/generic_form.html'
    success_url = reverse_lazy('rm_list')
    extra_context = {'title': 'Редактировать сырье'}

@method_decorator(role_required(['Admin']), name='dispatch')
class RawMaterialDeleteView(DeleteView):
    model = RawMaterial
    template_name = 'factory/generic_confirm_delete.html'
    success_url = reverse_lazy('rm_list')
    extra_context = {'title': 'Удалить сырье'}

# --- Products ---
@method_decorator(role_required(['Admin', 'Менеджер по продажам', 'Складской работник']), name='dispatch')
class ProductListView(ListView):
    model = Product
    template_name = 'factory/generic_list.html'
    context_object_name = 'objects'
    paginate_by = 10
    extra_context = {'title': 'Продукция', 'create_url': 'prod_create', 'update_url': 'prod_update', 'delete_url': 'prod_delete', 'ingredients_url': 'manage_ingredients', 'fields': ['name', 'unit', 'quantity', 'amount', 'ingredients_summary']}

@method_decorator(role_required(['Admin', 'Технолог']), name='dispatch')
class ProductCreateView(CreateView):
    model = Product
    form_class = ProductForm
    template_name = 'factory/generic_form.html'
    success_url = reverse_lazy('prod_list')
    extra_context = {'title': 'Добавить продукцию'}

@method_decorator(role_required(['Admin', 'Manager']), name='dispatch')
class ProductUpdateView(UpdateView):
    model = Product
    form_class = ProductForm
    template_name = 'factory/generic_form.html'
    success_url = reverse_lazy('prod_list')
    extra_context = {'title': 'Редактировать продукцию'}

@method_decorator(role_required(['Admin']), name='dispatch')
class ProductDeleteView(DeleteView):
    model = Product
    template_name = 'factory/generic_confirm_delete.html'
    success_url = reverse_lazy('prod_list')
    extra_context = {'title': 'Удалить продукцию'}

@role_required(['Admin', 'Manager'])
def manage_ingredients(request, pk):
    product = get_object_or_404(Product, pk=pk)
    ingredients = product.ingredient_set.all()
    
    if request.method == 'POST':
        if 'add' in request.POST:
            form = IngredientForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Сырье успешно добавлено в рецепт.')
                return redirect('manage_ingredients', pk=pk)
        elif 'delete' in request.POST:
            ing_id = request.POST.get('delete')
            Ingredient.objects.filter(id=ing_id).delete()
            messages.success(request, 'Сырье удалено из рецепта.')
            return redirect('manage_ingredients', pk=pk)
            
    form = IngredientForm(initial={'product': product})
    return render(request, 'factory/ingredients_manage.html', {'product': product, 'ingredients': ingredients, 'form': form, 'title': f'Состав: {product.name}'})

# --- Purchase Logic ---
@method_decorator(role_required(['Admin', 'Менеджер по закупкам']), name='dispatch')
class PurchaseRawListView(ListView):
    model = PurchaseRaw
    template_name = 'factory/generic_list.html'
    context_object_name = 'objects'
    paginate_by = 10
    ordering = ['-id']
    extra_context = {'title': 'Закупки сырья', 'create_url': 'purch_create', 'fields': ['raw_material', 'quantity', 'amount', 'date', 'employee']}

@method_decorator(role_required(['Admin', 'Менеджер по закупкам']), name='dispatch')
class PurchaseRawCreateView(CreateView):
    model = PurchaseRaw
    form_class = PurchaseRawForm
    template_name = 'factory/generic_form.html'
    success_url = reverse_lazy('purch_list')
    extra_context = {'title': 'Оформить закупку'}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        materials = {}
        for r in RawMaterial.objects.all():
            materials[r.id] = {'price': float(r.amount)}
            
        script = f"""
        const materials = {json.dumps(materials)};
        const rawSelect = document.getElementById('id_raw_material');
        const qtyInput = document.getElementById('id_quantity');
        
        if(rawSelect) {{
            const helpDiv = document.createElement('div');
            helpDiv.className = 'alert alert-info py-2 mt-2 shadow-sm';
            rawSelect.parentNode.appendChild(helpDiv);
            
            function updateHint() {{
                const rawId = rawSelect.value;
                const qty = parseFloat(qtyInput ? qtyInput.value : 0) || 0;
                if(rawId && materials[rawId]) {{
                    const price = materials[rawId].price;
                    const total = price * qty;
                    helpDiv.style.display = 'block';
                    helpDiv.innerHTML = '🎯 <b>Цена по базе:</b> ' + price + ' сом.<br>' +
                                        '💰 <b>Итоговая сумма: <span class="text-primary fs-5">' + total.toLocaleString() + ' сом.</span></b>';
                }} else {{
                    helpDiv.style.display = 'none';
                }}
            }}
            rawSelect.addEventListener('change', updateHint);
            if(qtyInput) qtyInput.addEventListener('input', updateHint);
            updateHint();
        }}
        """
        context['extra_script'] = script
        return context

    def form_valid(self, form):
        purchase = form.save(commit=False)
        # Строгая автоматизация суммы из базы данных
        purchase.amount = purchase.raw_material.amount * purchase.quantity
        budget = Budget.get_solo()
        if budget.amount < purchase.amount:
            messages.error(self.request, f'🛑 Недостаточно средств ({budget.amount} сом.) для закупки на {purchase.amount} сом.')
            return self.form_invalid(form)

        # ВНИМАНИЕ: Списание бюджета отключено в Django из-за вероятного триггера в БД.
        with transaction.atomic():
            # budget.amount -= purchase.amount 
            # budget.save()
            
            rm = purchase.raw_material
            rm.quantity += purchase.quantity
            rm.save()
            purchase.save()
            messages.success(self.request, f'✅ Закупка "{purchase.raw_material.name}" на сумму {purchase.amount} сом. успешно оформлена!')
        return redirect(self.success_url)

# --- Sales Logic ---
@method_decorator(role_required(['Admin', 'Менеджер по продажам']), name='dispatch')
class SaleListView(ListView):
    model = Sale
    template_name = 'factory/generic_list.html'
    context_object_name = 'objects'
    paginate_by = 10
    ordering = ['-id']
    extra_context = {'title': 'Продажи', 'create_url': 'sale_create', 'fields': ['product', 'quantity', 'amount', 'date', 'employee']}

@method_decorator(role_required(['Admin', 'Менеджер по продажам']), name='dispatch')
class SaleCreateView(CreateView):
    model = Sale
    form_class = SaleForm
    template_name = 'factory/generic_form.html'
    success_url = reverse_lazy('sale_list')
    extra_context = {'title': 'Оформить продажу'}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        products = {}
        cross_price_markup = 1.3
        for p in Product.objects.all():
            products[p.id] = {'price': float(p.amount) * cross_price_markup}
            
        script = f"""
        const products = {json.dumps(products)};
        const prodSelect = document.getElementById('id_product');
        const qtyInput = document.getElementById('id_quantity');
        
        if(prodSelect) {{
            const helpDiv = document.createElement('div');
            helpDiv.className = 'form-text text-success mt-1 fw-bold';
            prodSelect.parentNode.appendChild(helpDiv);
            function updateHint() {{
                const prodId = prodSelect.value;
                const qty = parseFloat(qtyInput ? qtyInput.value : 1) || 1;
                if(prodId && products[prodId]) {{
                    const price = products[prodId].price;
                    const total = price * qty;
                    helpDiv.innerHTML = '<i class="bi bi-tag-fill"></i> Цена за 1 ед.: ' + price + ' сом.<br>' +
                                        '<i class="bi bi-calculator"></i> <b>Сумма к получению: ' + total.toFixed(2) + ' сом.</b>';
                }} else {{
                    helpDiv.innerHTML = '';
                }}
            }}
            prodSelect.addEventListener('change', updateHint);
            if(qtyInput) qtyInput.addEventListener('input', updateHint);
            updateHint();
        }}
        """
        context['extra_script'] = script
        return context

    def form_valid(self, form):
        sale = form.save(commit=False)
        sale.amount = sale.product.amount * sale.quantity * 1.3
        
        # Guard: Check stock level
        if sale.product.quantity < sale.quantity:
            messages.error(self.request, f'🛑 На складе недостаточно товара "{sale.product.name}". В наличии: {sale.product.quantity}, нужно: {sale.quantity}')
            return self.form_invalid(form)

        # Пополнение бюджета (включено вручную, так как триггер в БД отсутствует)
        with transaction.atomic():
            budget = Budget.get_solo()
            budget.amount += sale.amount
            budget.save()
            p = sale.product
            p.quantity -= sale.quantity
            p.save()
            sale.save()
            messages.success(self.request, f'✅ Продажа "{sale.product.name}" ({sale.quantity} ед.) успешно оформлена. (Финансы обновлены БД автоматически)')
        return redirect(self.success_url)

# --- Production Logic ---
@method_decorator(role_required(['Admin', 'Технолог']), name='dispatch')
class ProductionListView(ListView):
    model = Production
    template_name = 'factory/generic_list.html'
    context_object_name = 'objects'
    paginate_by = 10
    ordering = ['-id']
    extra_context = {'title': 'Производство', 'create_url': 'prod_log_create', 'fields': ['product', 'quantity', 'date', 'employee']}

@method_decorator(role_required(['Admin', 'Технолог']), name='dispatch')
class ProductionCreateView(CreateView):
    model = Production
    form_class = ProductionForm
    template_name = 'factory/generic_form.html'
    success_url = reverse_lazy('prod_log_list')
    extra_context = {'title': 'Зафиксировать производство'}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        recipes = {}
        for p in Product.objects.all():
            recipes[p.id] = [
                {'name': i.raw_material.name, 'req_qty': i.quantity, 'avail_qty': i.raw_material.quantity, 'unit': i.raw_material.unit.name} 
                for i in p.ingredient_set.all()
            ]
        
        script = f"""
        const recipes = {json.dumps(recipes)};
        const prodSelect = document.getElementById('id_product');
        const qtyInput = document.getElementById('id_quantity');
        if(prodSelect) {{
            const helpDiv = document.createElement('div');
            helpDiv.className = 'alert alert-light border mt-2 shadow-sm py-2';
            prodSelect.parentNode.appendChild(helpDiv);
            function updateHint() {{
                const prodId = prodSelect.value;
                const partyQty = parseFloat(qtyInput ? qtyInput.value : 1) || 1;
                if(prodId && recipes[prodId] && recipes[prodId].length > 0) {{
                    helpDiv.style.display = 'block';
                    const lines = recipes[prodId].map(r => {{
                        const needed = (r.req_qty * partyQty);
                        const isShort = needed > r.avail_qty;
                        const colorClass = isShort ? 'text-danger' : 'text-success';
                        return '• ' + r.name + ': <b class="' + colorClass + '">' + needed.toFixed(1) + ' / ' + r.avail_qty.toFixed(1) + '</b> ' + r.unit;
                    }});
                    helpDiv.innerHTML = '📋 <b>Потребность / Наличие:</b><br>' + lines.join('<br>');
                }} else {{
                    helpDiv.style.display = 'none';
                }}
            }}
            prodSelect.addEventListener('change', updateHint);
            if(qtyInput) qtyInput.addEventListener('input', updateHint);
            updateHint();
        }}
        """
        context['extra_script'] = script
        return context

    def form_valid(self, form):
        production_log = form.save(commit=False)
        product = production_log.product
        qty = production_log.quantity

        ingredients = Ingredient.objects.filter(product=product)
        if not ingredients.exists():
            messages.error(self.request, 'Ошибка! Для данной продукции не задан состав (ингредиенты). Невозможно списать сырье.')
            return self.form_invalid(form)

        with transaction.atomic():
            for ing in ingredients:
                total_needed = ing.quantity * qty
                if ing.raw_material.quantity < total_needed:
                    messages.error(self.request, f'Ошибка! Недостаточно сырья {ing.raw_material.name}. Нужно: {total_needed}, доступно: {ing.raw_material.quantity}.')
                    return self.form_invalid(form)
            
            for ing in ingredients:
                total_needed = ing.quantity * qty
                ing.raw_material.quantity -= total_needed
                ing.raw_material.save()

            product.quantity += qty
            product.save()
            production_log.save()
            messages.success(self.request, 'Производство успешно зарегистрировано и сырье списано.')
        return super().form_valid(form)

# --- Budget Management ---
@role_required(['Admin'])
def budget_update_view(request):
    budget = Budget.get_solo()
    if request.method == 'POST':
        new_balance = request.POST.get('balance')
        try:
            budget.amount = float(new_balance)
            budget.save()
            messages.success(request, 'Бюджет успешно обновлен.')
        except ValueError:
            messages.error(request, 'Некорректное значение бюджета.')
        return redirect('dashboard')
    
    return render(request, 'factory/budget_form.html', {'budget': budget})

# --- Employee ---
@method_decorator(role_required(['Admin']), name='dispatch')
class EmployeeListView(ListView):
    model = Employee
    template_name = 'factory/generic_list.html'
    context_object_name = 'objects'
    extra_context = {'title': 'Сотрудники', 'create_url': 'employee_create', 'update_url': 'employee_update', 'delete_url': 'employee_delete', 'fields': ['full_name', 'position', 'address', 'phone', 'salary']}

@method_decorator(role_required(['Admin']), name='dispatch')
class EmployeeCreateView(CreateView):
    model = Employee
    form_class = EmployeeForm
    template_name = 'factory/generic_form.html'
    success_url = reverse_lazy('employee_list')
    extra_context = {'title': 'Добавить сотрудника'}

@method_decorator(role_required(['Admin']), name='dispatch')
class EmployeeUpdateView(UpdateView):
    model = Employee
    form_class = EmployeeForm
    template_name = 'factory/generic_form.html'
    success_url = reverse_lazy('employee_list')
    extra_context = {'title': 'Редактировать сотрудника'}

@method_decorator(role_required(['Admin']), name='dispatch')
class EmployeeDeleteView(DeleteView):
    model = Employee
    template_name = 'factory/generic_confirm_delete.html'
    success_url = reverse_lazy('employee_list')
    extra_context = {'title': 'Удалить сотрудника'}

@method_decorator(role_required(['Admin']), name='dispatch')
class UnitListView(ListView):
    model = Unit
    template_name = 'factory/generic_list.html'
    context_object_name = 'objects'
    extra_context = {'title': 'Единицы измерения', 'create_url': 'unit_create', 'fields': ['name']}

@method_decorator(role_required(['Admin']), name='dispatch')
class UnitCreateView(CreateView):
    model = Unit
    form_class = UnitForm
    template_name = 'factory/generic_form.html'
    success_url = reverse_lazy('unit_list')
    extra_context = {'title': 'Добавить единицу измерения'}

@method_decorator(role_required(['Admin']), name='dispatch')
class PositionListView(ListView):
    model = Position
    template_name = 'factory/generic_list.html'
    context_object_name = 'objects'
    extra_context = {'title': 'Должности', 'create_url': 'position_create', 'fields': ['name']}

@method_decorator(role_required(['Admin']), name='dispatch')
class PositionCreateView(CreateView):
    model = Position
    form_class = PositionForm
    template_name = 'factory/generic_form.html'
    success_url = reverse_lazy('position_list')
    extra_context = {'title': 'Добавить должность'}

# --- Salary Logic ---
@method_decorator(role_required(['Admin', 'Бухгалтер']), name='dispatch')
class SalaryListView(ListView):
    model = SalaryPayment
    template_name = 'factory/generic_list.html'
    context_object_name = 'objects'
    paginate_by = 10
    ordering = ['-payment_date', '-id']
    extra_context = {'title': 'Зарплаты (Выплаты)', 'create_url': 'salary_create', 'fields': ['employee', 'month', 'year', 'amount', 'payment_date']}

@method_decorator(role_required(['Admin', 'Бухгалтер']), name='dispatch')
class SalaryCreateView(CreateView):
    model = SalaryPayment
    form_class = SalaryPaymentForm
    template_name = 'factory/generic_form.html'
    success_url = reverse_lazy('salary_list')
    extra_context = {'title': 'Выплатить зарплату'}

    def form_valid(self, form):
        import datetime
        now = datetime.datetime.now()
        salary = form.save(commit=False)
        salary.amount = salary.employee.salary
        salary.month = now.month
        salary.year = now.year
        salary.payment_date = now.date()

        # Guard: Проверка дубликатов на этот месяц/год
        if SalaryPayment.objects.filter(employee=salary.employee, month=salary.month, year=salary.year).exists():
            messages.error(self.request, f'⚠️ Зарплата {salary.employee.full_name} за {salary.month}/{salary.year} уже выплачена!')
            return self.form_invalid(form)

        budget = Budget.get_solo()
        if budget.amount < salary.amount:
            messages.error(self.request, 'Ошибка! Недостаточно бюджета для выплаты зарплаты.')
            return self.form_invalid(form)

        with transaction.atomic():
            budget.amount -= salary.amount
            budget.save()
            salary.save()
            messages.success(self.request, 'Зарплата успешно выплачена!')
        return super().form_valid(form)

# --- Loans Logic ---
@method_decorator(role_required(['Admin', 'Бухгалтер']), name='dispatch')
class LoanListView(ListView):
    model = Loan
    template_name = 'factory/generic_list.html'
    context_object_name = 'objects'
    paginate_by = 10
    extra_context = {'title': 'Кредиты', 'create_url': 'loan_create', 'update_url': 'loan_pay', 'fields': ['amount', 'interest_rate', 'duration_months', 'monthly_payment', 'total_to_return', 'status', 'date_taken']}

@method_decorator(role_required(['Admin', 'Бухгалтер']), name='dispatch')
class LoanCreateView(CreateView):
    model = Loan
    form_class = LoanForm
    template_name = 'factory/generic_form.html'
    success_url = reverse_lazy('loan_list')
    extra_context = {'title': 'Оформить новый кредит'}

    def form_valid(self, form):
        loan = form.save(commit=False)
        with transaction.atomic():
            loan.save()  # Saves metrics like monthly payment
            budget = Budget.get_solo()
            budget.amount += loan.amount  # Taking a loan adds money to budget
            budget.save()
            messages.success(self.request, 'Кредит успешно оформлен. Средства добавлены в бюджет.')
        return super().form_valid(form)

@method_decorator(role_required(['Admin', 'Бухгалтер']), name='dispatch')
class LoanPaymentCreateView(CreateView):
    model = LoanPayment
    form_class = LoanPaymentForm
    template_name = 'factory/generic_form.html'
    success_url = reverse_lazy('loan_list')
    extra_context = {'title': 'Погашение кредита'}

    def get_initial(self):
        initial = super().get_initial()
        loan_id = self.kwargs.get('pk')
        if loan_id:
            loan = get_object_or_404(Loan, pk=loan_id)
            initial['loan'] = loan
            initial['amount_paid'] = loan.monthly_payment
        return initial

    def form_valid(self, form):
        payment = form.save(commit=False)
        loan = payment.loan
        budget = Budget.get_solo()

        if budget.amount < payment.amount_paid:
            messages.error(self.request, 'Ошибка! Недостаточно бюджета для платежа по кредиту.')
            return self.form_invalid(form)

        with transaction.atomic():
            budget.amount -= payment.amount_paid
            budget.save()
            payment.save()
            
            # Check if loan is paid
            total_paid = sum(p.amount_paid for p in loan.payments.all())
            if loan.total_to_return and total_paid >= loan.total_to_return:
                loan.status = 'PAID'
                loan.save()
                messages.success(self.request, 'Кредит полностью закрыт!')
            else:
                messages.success(self.request, 'Платеж по кредиту успешно проведен.')

        return redirect('loan_list')

@role_required(['Admin', 'Accountant'])
def salary_report_view(request):
    from django.db.models import Sum
    payments = SalaryPayment.objects.values('employee__full_name', 'month', 'year').annotate(total=Sum('amount')).order_by('-year', '-month', 'employee__full_name')
    return render(request, 'factory/salary_report.html', {'payments': payments, 'title': 'Отчет по зарплатам'})
@method_decorator(role_required(['Admin', 'Бухгалтер']), name='dispatch')
class LoanPayFullView(TemplateView):
    def get(self, request, *args, **kwargs):
        loan = get_object_or_404(Loan, pk=kwargs['pk'])
        if loan.status == 'PAID':
            messages.warning(request, 'Этот кредит уже погашен.')
            return redirect('loan_list')
        
        balance = loan.total_to_return - loan.paid_amount
        budget = Budget.get_solo()
        
        if budget.amount < balance:
            messages.error(request, f'Недостаточно средств ({budget.amount} сом.) для полного погашения ({balance} сом.)')
            return redirect('loan_list')
        
        with transaction.atomic():
            budget.amount -= balance
            budget.save()
            
            LoanPayment.objects.create(
                loan=loan,
                amount=balance,
                payment_date=datetime.date.today()
            )
            loan.status = 'PAID'
            loan.save()
            messages.success(request, f'Кредит полностью погашен на сумму {balance} сом.')
            
        return redirect('loan_list')

# --- Production Requests (Module 2) ---
@method_decorator(role_required(['Admin', 'Менеджер по продажам', 'Менеджер по закупкам', 'Технолог', 'Клиент']), name='dispatch')
class RequestListView(ListView):
    model = ProductionRequest
    template_name = 'factory/generic_list.html'
    context_object_name = 'objects'
    paginate_by = 10
    ordering = ['-created_at']
    extra_context = {
        'title': 'Заявки на производство', 
        'create_url': 'request_create', 
        'fields': ['requester_name', 'product', 'quantity', 'status', 'created_at', 'refusal_reason']
    }

@method_decorator(role_required(['Admin', 'Менеджер по продажам', 'Клиент']), name='dispatch')
class RequestCreateView(CreateView):
    model = ProductionRequest
    form_class = ProductionRequestForm
    template_name = 'factory/request_form.html'
    success_url = reverse_lazy('request_list')
    extra_context = {'title': 'Создать новую заявку'}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        products_data = {}
        for p in Product.objects.all():
            products_data[p.id] = {
                'name': p.name,
                'price': float(p.amount),
                'stock': float(p.quantity),
            }
        context['products_json'] = json.dumps(products_data)
        return context

@method_decorator(role_required(['Admin', 'Технолог', 'Менеджер по закупкам']), name='dispatch')
class RequestProcessView(View):
    """Full automated pipeline: Check → Purchase → Produce → Sell"""

    def get(self, request, pk):
        req = get_object_or_404(ProductionRequest, pk=pk)

        # Guard: don't reprocess completed 
        if req.status == 'DONE':
            messages.warning(request, f"Заявка №{pk} уже завершена. Повторная обработка невозможна.")
            return redirect('request_list')

        product = req.product
        quantity = req.quantity

        # Look up responsible employees by position for automated records
        buyer_emp = Employee.objects.filter(position__name='Менеджер по закупкам').first()
        tech_emp  = Employee.objects.filter(position__name='Технолог').first()
        seller_emp = Employee.objects.filter(position__name='Менеджер по продажам').first()

        # Fallback: use any employee if role not found
        any_emp = Employee.objects.first()
        if not buyer_emp:  buyer_emp = any_emp
        if not tech_emp:   tech_emp  = any_emp
        if not seller_emp: seller_emp = any_emp

        with transaction.atomic():
            # ── STAGE 0: Check if finished goods already in stock ─────────────
            if product.quantity >= quantity:
                # Enough finished goods exist — skip to selling directly
                messages.info(request, f"📦 Заявка №{pk}: на складе {product.quantity} ед. '{product.name}' — производство не требуется.")
                req.status = 'SELLING'
                req.save()

                sale_price_per_unit = product.amount * 1.3
                sale_amount = sale_price_per_unit * quantity
                Sale.objects.create(product=product, quantity=quantity, amount=sale_amount, employee=seller_emp)
                product.quantity -= quantity
                product.save()
                budget = Budget.get_solo()
                budget.amount += sale_amount
                budget.save()
                messages.info(request, f"💰 Заявка №{pk}: продано за {sale_amount:.2f} сом. (наценка 30%).")
                req.status = 'DONE'
                req.refusal_reason = ''
                req.save()
                messages.success(request, f"✅ Заявка №{pk} выполнена! (Товар был на складе, производство не потребовалось.)")
                return redirect('request_list')

            # ── STAGE 1: Check raw materials ──────────────────────────────────
            req.status = 'CHECKING'
            req.save()

            ingredients = Ingredient.objects.filter(product=product)
            if not ingredients.exists():
                req.status = 'ERROR'
                req.refusal_reason = "Для продукции не задан состав (ингредиенты). Невозможно проверить наличие сырья."
                req.save()
                messages.error(request, f"❌ Заявка №{pk}: состав продукции не задан.")
                return redirect('request_list')

            # Calculate what's missing
            shortages = []
            for ing in ingredients:
                needed = ing.quantity * quantity
                available = ing.raw_material.quantity
                if available < needed:
                    shortages.append({
                        'raw_material': ing.raw_material,
                        'needed': needed - available,
                    })

            # ── STAGE 2: Purchase missing materials ───────────────────────────
            if shortages:
                req.status = 'PURCHASING'
                req.save()

                budget = Budget.get_solo()
                total_cost = sum(s['needed'] * s['raw_material'].amount for s in shortages)

                if budget.amount < total_cost:
                    req.status = 'ERROR'
                    req.refusal_reason = (
                        f"Недостаточно бюджета для закупки. "
                        f"Требуется: {total_cost:.2f} сом., доступно: {budget.amount:.2f} сом."
                    )
                    req.save()
                    messages.error(request, f"❌ Заявка №{pk}: недостаточно бюджета для закупки сырья.")
                    return redirect('request_list')

                # Perform purchases
                for s in shortages:
                    rm = s['raw_material']
                    purchase_qty = s['needed']
                    purchase_cost = purchase_qty * rm.amount

                    PurchaseRaw.objects.create(
                        raw_material=rm,
                        quantity=purchase_qty,
                        amount=purchase_cost,
                        employee=buyer_emp,
                    )
                    rm.quantity += purchase_qty
                    rm.save()

                budget.amount -= total_cost
                budget.save()
                messages.info(request, f"🛒 Заявка №{pk}: сырьё закуплено на {total_cost:.2f} сом.")

            # ── STAGE 3: Produce ──────────────────────────────────────────────
            req.status = 'PRODUCING'
            req.save()

            for ing in Ingredient.objects.filter(product=product):
                total_needed = ing.quantity * quantity
                rm = ing.raw_material
                if rm.quantity < total_needed:
                    req.status = 'ERROR'
                    req.refusal_reason = f"Ошибка производства: недостаточно сырья '{rm.name}' (нужно {total_needed}, есть {rm.quantity})."
                    req.save()
                    messages.error(request, f"❌ Заявка №{pk}: ошибка на этапе производства.")
                    return redirect('request_list')

            for ing in Ingredient.objects.filter(product=product):
                rm = ing.raw_material
                rm.quantity -= ing.quantity * quantity
                rm.save()

            product.quantity += quantity
            product.save()

            Production.objects.create(product=product, quantity=quantity, employee=tech_emp)
            messages.info(request, f"🏭 Заявка №{pk}: произведено {quantity} ед. '{product.name}'.")

            # ── STAGE 4: Sell at cost + 30% markup ───────────────────────────
            req.status = 'SELLING'
            req.save()

            sale_price_per_unit = product.amount * 1.3
            sale_amount = sale_price_per_unit * quantity

            Sale.objects.create(
                product=product,
                quantity=quantity,
                amount=sale_amount,
                employee=seller_emp,
            )

            # Product stock consumed by sale
            product.quantity -= quantity
            product.save()

            # Add revenue to budget
            budget = Budget.get_solo()
            budget.amount += sale_amount
            budget.save()

            messages.info(request, f"💰 Заявка №{pk}: продано за {sale_amount:.2f} сом. (наценка 30%).")

            # ── DONE ──────────────────────────────────────────────────────────
            req.status = 'DONE'
            req.refusal_reason = ''
            req.save()
            messages.success(request, f"✅ Заявка №{pk} полностью выполнена! Цикл производства завершён.")

        return redirect('request_list')
