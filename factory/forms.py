from django import forms
from django.contrib.auth.models import User
from .models import (
    Unit, Position, Employee, RawMaterial, Product, Ingredient, 
    PurchaseRaw, Sale, Production, SalaryPayment, Loan, LoanPayment,
    ProductionRequest
)

class ProductionRequestForm(forms.ModelForm):
    class Meta:
        model = ProductionRequest
        fields = ['requester_name', 'product', 'quantity']

class UnitForm(forms.ModelForm):
    class Meta:
        model = Unit
        fields = '__all__'

class PositionForm(forms.ModelForm):
    class Meta:
        model = Position
        fields = '__all__'

class UserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password']

class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = '__all__'

class RawMaterialForm(forms.ModelForm):
    class Meta:
        model = RawMaterial
        fields = '__all__'

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = '__all__'

class IngredientForm(forms.ModelForm):
    class Meta:
        model = Ingredient
        fields = '__all__'

class PurchaseRawForm(forms.ModelForm):
    class Meta:
        model = PurchaseRaw
        fields = ['raw_material', 'quantity', 'employee']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show employees who can buy (Менеджер по закупкам)
        self.fields['employee'].queryset = Employee.objects.filter(
            position__name='Менеджер по закупкам'
        )

class SaleForm(forms.ModelForm):
    class Meta:
        model = Sale
        fields = ['product', 'quantity', 'employee']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show employees who can sell (Менеджер по продажам)
        self.fields['employee'].queryset = Employee.objects.filter(
            position__name='Менеджер по продажам'
        )

class ProductionForm(forms.ModelForm):
    class Meta:
        model = Production
        fields = ['product', 'quantity', 'employee']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show employees who can produce (Технолог)
        self.fields['employee'].queryset = Employee.objects.filter(
            position__name='Технолог'
        )

class SalaryPaymentForm(forms.ModelForm):
    class Meta:
        model = SalaryPayment
        fields = ['employee']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Exclude Director from salary dropdowns if needed (show all except director)
        self.fields['employee'].queryset = Employee.objects.all()

class LoanForm(forms.ModelForm):
    class Meta:
        model = Loan
        fields = ['amount', 'interest_rate', 'duration_months']

class LoanPaymentForm(forms.ModelForm):
    class Meta:
        model = LoanPayment
        fields = ['loan', 'amount_paid']
