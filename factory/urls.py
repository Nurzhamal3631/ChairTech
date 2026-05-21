from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),
    
    # Auth
    path('login/', auth_views.LoginView.as_view(template_name='factory/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # Raw Materials
    path('raw-materials/', views.RawMaterialListView.as_view(), name='rm_list'),
    path('raw-materials/add/', views.RawMaterialCreateView.as_view(), name='rm_create'),
    path('raw-materials/<int:pk>/edit/', views.RawMaterialUpdateView.as_view(), name='rm_update'),
    path('raw-materials/<int:pk>/delete/', views.RawMaterialDeleteView.as_view(), name='rm_delete'),

    # Products
    path('products/', views.ProductListView.as_view(), name='prod_list'),
    path('products/create/', views.ProductCreateView.as_view(), name='prod_create'),
    path('products/<int:pk>/edit/', views.ProductUpdateView.as_view(), name='prod_update'),
    path('products/<int:pk>/delete/', views.ProductDeleteView.as_view(), name='prod_delete'),
    path('products/<int:pk>/ingredients/', views.manage_ingredients, name='manage_ingredients'),

    # Purchases
    path('purchases/', views.PurchaseRawListView.as_view(), name='purch_list'),
    path('purchases/create/', views.PurchaseRawCreateView.as_view(), name='purch_create'),

    # Sales
    path('sales/', views.SaleListView.as_view(), name='sale_list'),
    path('sales/create/', views.SaleCreateView.as_view(), name='sale_create'),

    # Production
    path('production/', views.ProductionListView.as_view(), name='prod_log_list'),
    path('production/create/', views.ProductionCreateView.as_view(), name='prod_log_create'),

    # Budget
    path('budget/update/', views.budget_update_view, name='budget_update'),
    
    # Salaries
    path('salaries/', views.SalaryListView.as_view(), name='salary_list'),
    path('salaries/create/', views.SalaryCreateView.as_view(), name='salary_create'),
    path('salaries/report/', views.salary_report_view, name='salary_report'),

    # Loans
    path('loans/', views.LoanListView.as_view(), name='loan_list'),
    path('loans/create/', views.LoanCreateView.as_view(), name='loan_create'),
    path('loans/<int:pk>/pay/', views.LoanPaymentCreateView.as_view(), name='loan_pay'),
    path('loans/<int:pk>/pay-full/', views.LoanPayFullView.as_view(), name='loan_pay_full'),


    # Dictionaries & Employees
    path('units/', views.UnitListView.as_view(), name='unit_list'),
    path('units/add/', views.UnitCreateView.as_view(), name='unit_create'),
    path('positions/', views.PositionListView.as_view(), name='position_list'),
    path('positions/add/', views.PositionCreateView.as_view(), name='position_create'),
    path('employees/', views.EmployeeListView.as_view(), name='employee_list'),
    path('employees/add/', views.EmployeeCreateView.as_view(), name='employee_create'),
    path('employees/<int:pk>/edit/', views.EmployeeUpdateView.as_view(), name='employee_update'),
    path('employees/<int:pk>/delete/', views.EmployeeDeleteView.as_view(), name='employee_delete'),

    # Production Requests
    path('requests/', views.RequestListView.as_view(), name='request_list'),
    path('requests/create/', views.RequestCreateView.as_view(), name='request_create'),
    path('requests/process/<int:pk>/', views.RequestProcessView.as_view(), name='request_process'),
]
