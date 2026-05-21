from django.db import models
from django.core.exceptions import ValidationError

class Unit(models.Model):
    id = models.AutoField(db_column='UnitID', primary_key=True)
    name = models.CharField(db_column='UnitName', max_length=50, verbose_name="Наименование")

    class Meta:
        db_table = 'Units'
        managed = False
        verbose_name = "Единица измерения"
        verbose_name_plural = "Единицы измерения"

    def __str__(self):
        return self.name

class Position(models.Model):
    id = models.AutoField(db_column='PositionID', primary_key=True)
    name = models.CharField(db_column='PositionName', max_length=100, verbose_name="Название должности")

    class Meta:
        db_table = 'Positions'
        managed = False
        verbose_name = "Должность"
        verbose_name_plural = "Должности"

    def __str__(self):
        return self.name

class Employee(models.Model):
    id = models.AutoField(db_column='EmployeeID', primary_key=True)
    full_name = models.CharField(db_column='FullName', max_length=150, verbose_name="ФИО")
    position = models.ForeignKey(Position, on_delete=models.DO_NOTHING, db_column='PositionID', verbose_name="Должность")
    salary = models.FloatField(db_column='Salary', verbose_name="Зарплата")
    address = models.CharField(db_column='Address', max_length=200, blank=True, null=True, verbose_name="Адрес")
    phone = models.CharField(db_column='Phone', max_length=20, blank=True, null=True, verbose_name="Телефон")

    class Meta:
        db_table = 'Employees'
        managed = False
        verbose_name = "Сотрудник"
        verbose_name_plural = "Сотрудники"

    def __str__(self):
        return self.full_name

class RawMaterial(models.Model):
    id = models.AutoField(db_column='RawID', primary_key=True)
    name = models.CharField(db_column='RawName', max_length=100, verbose_name="Наименование сырья")
    unit = models.ForeignKey(Unit, on_delete=models.DO_NOTHING, db_column='UnitID', verbose_name="Единица измерения")
    quantity = models.FloatField(db_column='Quantity', default=0, verbose_name="Количество")
    amount = models.FloatField(db_column='Amount', default=0, verbose_name="Себестоимость")

    class Meta:
        db_table = 'RawMaterials'
        managed = False
        verbose_name = "Сырье"
        verbose_name_plural = "Сырье"

    def __str__(self):
        return f"{self.name} ({self.quantity} {self.unit.name})"

class Product(models.Model):
    id = models.AutoField(db_column='ProductID', primary_key=True)
    name = models.CharField(db_column='ProductName', max_length=100, verbose_name="Наименование продукции")
    unit = models.ForeignKey(Unit, on_delete=models.DO_NOTHING, db_column='UnitID', verbose_name="Единица измерения")
    quantity = models.FloatField(db_column='Quantity', default=0, verbose_name="Количество")
    amount = models.FloatField(db_column='Amount', default=0, verbose_name="Себестоимость")

    class Meta:
        db_table = 'Products'
        managed = False
        verbose_name = "Продукция"
        verbose_name_plural = "Продукция"

    def __str__(self):
        return f"{self.name} ({self.quantity} {self.unit.name})"

    @property
    def ingredients_summary(self):
        ingredients = self.ingredient_set.all()
        if not ingredients:
            return "Нет состава"
        return ", ".join([f"{i.raw_material.name} ({i.quantity} шт)" for i in ingredients])

class Ingredient(models.Model):
    id = models.AutoField(db_column='IngredientID', primary_key=True)
    product = models.ForeignKey(Product, on_delete=models.DO_NOTHING, db_column='ProductID', verbose_name="Продукция")
    raw_material = models.ForeignKey(RawMaterial, on_delete=models.DO_NOTHING, db_column='RawID', verbose_name="Сырье")
    quantity = models.FloatField(db_column='Quantity', verbose_name="Количество")

    class Meta:
        db_table = 'Ingredients'
        managed = False
        verbose_name = "Состав продукции"
        verbose_name_plural = "Состав продукции"

    def __str__(self):
        return f"{self.raw_material.name} для {self.product.name}"

class Budget(models.Model):
    id = models.AutoField(db_column='BudgetID', primary_key=True)
    amount = models.FloatField(db_column='Amount', verbose_name="Текущий бюджет")

    class Meta:
        db_table = 'Budget'
        managed = False
        verbose_name = "Бюджет"
        verbose_name_plural = "Бюджет"

    @classmethod
    def get_solo(cls):
        budget = cls.objects.first()
        if not budget:
            budget = cls.objects.create(amount=0)
        return budget

class PurchaseRaw(models.Model):
    id = models.AutoField(db_column='PurchaseID', primary_key=True)
    raw_material = models.ForeignKey(RawMaterial, on_delete=models.DO_NOTHING, db_column='RawID', verbose_name="Сырье")
    quantity = models.FloatField(db_column='Quantity', verbose_name="Количество")
    amount = models.FloatField(db_column='Amount', verbose_name="Сумма")
    date = models.DateField(db_column='PurchaseDate', auto_now_add=True, verbose_name="Дата закупки")
    employee = models.ForeignKey(Employee, on_delete=models.DO_NOTHING, db_column='EmployeeID', verbose_name="Ответственный")

    class Meta:
        db_table = 'PurchaseRaw'
        managed = False
        verbose_name = "Закупка сырья"
        verbose_name_plural = "Закупки сырья"
        ordering = ['-id']

class Sale(models.Model):
    id = models.AutoField(db_column='SaleID', primary_key=True)
    product = models.ForeignKey(Product, on_delete=models.DO_NOTHING, db_column='ProductID', verbose_name="Продукция")
    quantity = models.FloatField(db_column='Quantity', verbose_name="Количество")
    amount = models.FloatField(db_column='Amount', verbose_name="Сумма")
    date = models.DateField(db_column='SaleDate', auto_now_add=True, verbose_name="Дата продажи")
    employee = models.ForeignKey(Employee, on_delete=models.DO_NOTHING, db_column='EmployeeID', verbose_name="Ответственный")

    class Meta:
        db_table = 'Sales'
        managed = False
        verbose_name = "Продажа"
        verbose_name_plural = "Продажи"
        ordering = ['-id']

class Production(models.Model):
    id = models.AutoField(db_column='ProductionID', primary_key=True)
    product = models.ForeignKey(Product, on_delete=models.DO_NOTHING, db_column='ProductID', verbose_name="Продукция")
    quantity = models.FloatField(db_column='Quantity', verbose_name="Количество")
    date = models.DateField(db_column='ProductionDate', auto_now_add=True, verbose_name="Дата производства")
    employee = models.ForeignKey(Employee, on_delete=models.DO_NOTHING, db_column='EmployeeID', verbose_name="Ответственный")

    class Meta:
        db_table = 'Production'
        managed = False
        verbose_name = "Производство"
        verbose_name_plural = "Дневники производства"
        ordering = ['-id']

# === NEW MANAGED MODELS ===

class SalaryPayment(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.DO_NOTHING, db_constraint=False, db_column='EmployeeID', verbose_name="Сотрудник")
    month = models.IntegerField(verbose_name="Месяц (1-12)")
    year = models.IntegerField(verbose_name="Год")
    amount = models.FloatField(verbose_name="Сумма к выплате")
    payment_date = models.DateField(auto_now_add=True, verbose_name="Дата выплаты")

    class Meta:
        verbose_name = "Зарплата (Выплата)"
        verbose_name_plural = "Зарплаты (Выплаты)"
        ordering = ['-payment_date', '-id']

    def __str__(self):
        return f"ЗП {self.employee.full_name} за {self.month}/{self.year} ({self.amount} сом.)"

class Loan(models.Model):
    STATUS_CHOICES = (
        ('ACTIVE', 'Активный'),
        ('PAID', 'Погашен'),
    )
    amount = models.FloatField(verbose_name="Сумма кредита")
    interest_rate = models.FloatField(verbose_name="Годовой процент (%)")
    duration_months = models.IntegerField(verbose_name="Срок (месяцы)")
    total_to_return = models.FloatField(blank=True, null=True, verbose_name="Общая сумма к возврату")
    monthly_payment = models.FloatField(blank=True, null=True, verbose_name="Ежемесячный платеж")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='ACTIVE', verbose_name="Статус")
    date_taken = models.DateField(auto_now_add=True, verbose_name="Дата оформления")

    class Meta:
        verbose_name = "Кредит"
        verbose_name_plural = "Кредиты"

    def save(self, *args, **kwargs):
        if not self.pk:
            # Simple interest for simplicity (or annuity based on standard formula)
            # Standard annuity formula: P = S * (r(1+r)^n) / ((1+r)^n - 1)
            if self.interest_rate > 0:
                monthly_rate = (self.interest_rate / 100) / 12
                self.monthly_payment = self.amount * (monthly_rate * (1 + monthly_rate)**self.duration_months) / ((1 + monthly_rate)**self.duration_months - 1)
                self.total_to_return = self.monthly_payment * self.duration_months
            else:
                self.total_to_return = self.amount
                self.monthly_payment = self.amount / self.duration_months
        super().save(*args, **kwargs)

    def amount_paid(self):
        return sum(payment.amount_paid for payment in self.payments.all())

class LoanPayment(models.Model):
    loan = models.ForeignKey(Loan, on_delete=models.CASCADE, related_name='payments', verbose_name="Кредит")
    amount_paid = models.FloatField(verbose_name="Сумма платежа")
    date_paid = models.DateField(auto_now_add=True, verbose_name="Дата платежа")

    class Meta:
        verbose_name = "Платеж по кредиту"
        verbose_name_plural = "Платежи по кредитам"

    def __str__(self):
        return f"Платеж {self.amount_paid} сом. по кредиту №{self.loan.pk}"

class ProductionRequest(models.Model):
    STATUS_CHOICES = (
        ('CREATED', 'Создана'),
        ('CHECKING', 'На проверке наличия сырья'),
        ('PURCHASING', 'На процессе закупки сырья'),
        ('PRODUCING', 'На процессе производства'),
        ('SELLING', 'На процессе продажи'),
        ('DONE', 'Выполнена'),
        ('ERROR', 'Ошибка'),
    )
    requester_name = models.CharField(max_length=200, verbose_name="ФИО заявителя")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, db_constraint=False, verbose_name="Готовая продукция")
    quantity = models.FloatField(default=1, verbose_name="Количество")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='CREATED', verbose_name="Статус")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    refusal_reason = models.TextField(blank=True, null=True, verbose_name="Причина отказа")

    class Meta:
        verbose_name = "Заявка на производство"
        verbose_name_plural = "Заявки на производство"
        ordering = ['-created_at']

    def __str__(self):
        return f"Заявка №{self.id} от {self.requester_name} ({self.product.name})"

