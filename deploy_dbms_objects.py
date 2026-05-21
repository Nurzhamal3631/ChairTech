import os
import django
from django.db import connection

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'manufacturing_erp.settings')
django.setup()

def run_sql(sql_command, commit=True):
    try:
        with connection.cursor() as cursor:
            # We split by 'GO' manually if needed, but standard cursor.execute might handle single blocks
            # But cursor.execute usually can't handle multiple batches separated by GO.
            # We will send them as individual executions.
            cursor.execute(sql_command)
        print(f" Успешно выполнено!")
    except Exception as e:
        print(f" Ошибка: {e}")

def main():
    print("Начинаем развертывание объектов СУБД (Таблицы, Триггеры, Процедуры)...\n")

    # 1. Table: AuditLogs
    print("1.  Создание таблицы AuditLogs...")
    audit_table_sql = """
    IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='AuditLogs' AND xtype='U')
    BEGIN
        CREATE TABLE [dbo].[AuditLogs] (
            [LogID] INT IDENTITY(1,1) PRIMARY KEY,
            [ActionType] NVARCHAR(50) NOT NULL,
            [Description] NVARCHAR(MAX) NOT NULL,
            [LogDate] DATETIME DEFAULT GETDATE(),
            [EmployeeID] INT NULL
        );
    END;
    """
    run_sql(audit_table_sql)

    # 2. Trigger: trg_AuditSale
    print("\n2.  Создание триггера trg_AuditSale...")
    audit_sale_sql = """
    CREATE OR ALTER TRIGGER [dbo].[trg_AuditSale]
    ON [dbo].[Sales]
    AFTER INSERT
    AS
    BEGIN
        SET NOCOUNT ON;
        INSERT INTO [dbo].[AuditLogs] (ActionType, Description, EmployeeID)
        SELECT 
            'ПРОДАЖА',
            CONCAT('Оформлена продажа ', i.Quantity, ' ед. товара (ID: ', i.ProductID, ') на сумму: ', i.Amount, ' сом.'),
            i.EmployeeID
        FROM inserted i;
    END;
    """
    run_sql(audit_sale_sql)

    # 3. Trigger: trg_AuditProduction
    print("\n3.  Создание триггера trg_AuditProduction...")
    audit_prod_sql = """
    CREATE OR ALTER TRIGGER [dbo].[trg_AuditProduction]
    ON [dbo].[Production]
    AFTER INSERT
    AS
    BEGIN
        SET NOCOUNT ON;
        INSERT INTO [dbo].[AuditLogs] (ActionType, Description, EmployeeID)
        SELECT 
            'ПРОИЗВОДСТВО',
            CONCAT('Завершено производство ', i.Quantity, ' ед. товара (ID: ', i.ProductID, ').'),
            i.EmployeeID
        FROM inserted i;
    END;
    """
    run_sql(audit_prod_sql)

    # 4. Trigger: trg_PreventNegativeSalary
    print("\n4.  Создание триггера trg_PreventNegativeSalary...")
    prevent_salary_sql = """
    CREATE OR ALTER TRIGGER [dbo].[trg_PreventNegativeSalary]
    ON [dbo].[factory_salarypayment]
    AFTER INSERT, UPDATE
    AS
    BEGIN
        SET NOCOUNT ON;
        
        IF EXISTS (
            SELECT 1 
            FROM inserted i
            JOIN dbo.Employees e ON i.EmployeeID = e.EmployeeID
            JOIN dbo.Positions p ON e.PositionID = p.PositionID
            WHERE i.amount > e.Salary
        )
        BEGIN
            RAISERROR (' Ошибка БД: Сумма выплаты не может превышать официальный оклад сотрудника!', 16, 1);
            ROLLBACK TRANSACTION;
        END
    END;
    """
    run_sql(prevent_salary_sql)

    # 5. Stored Procedure: sp_GenerateMonthlyFinancialReport
    print("\n5.  Создание процедуры sp_GenerateMonthlyFinancialReport...")
    sp_finance_sql = """
    CREATE OR ALTER PROCEDURE [dbo].[sp_GenerateMonthlyFinancialReport]
        @Year INT,
        @Month INT
    AS
    BEGIN
        SET NOCOUNT ON;
        
        DECLARE @TotalSales FLOAT = 0;
        DECLARE @TotalPurchases FLOAT = 0;
        DECLARE @TotalSalaries FLOAT = 0;
        DECLARE @TotalLoans FLOAT = 0;

        -- Считаем доходы (продажи)
        SELECT @TotalSales = ISNULL(SUM(Amount), 0)
        FROM [dbo].[Sales]
        WHERE YEAR(SaleDate) = @Year AND MONTH(SaleDate) = @Month;

        -- Считаем расходы (закупки + зарплаты + кредиты)
        SELECT @TotalPurchases = ISNULL(SUM(Amount), 0)
        FROM [dbo].[PurchaseRaw]
        WHERE YEAR(PurchaseDate) = @Year AND MONTH(PurchaseDate) = @Month;

        SELECT @TotalSalaries = ISNULL(SUM(amount), 0)
        FROM [dbo].[factory_salarypayment]
        WHERE YEAR(payment_date) = @Year AND MONTH(payment_date) = @Month;

        SELECT @TotalLoans = ISNULL(SUM(amount_paid), 0)
        FROM [dbo].[factory_loanpayment]
        WHERE YEAR(date_paid) = @Year AND MONTH(date_paid) = @Month;

        DECLARE @TotalExpenses FLOAT = @TotalPurchases + @TotalSalaries + @TotalLoans;
        DECLARE @NetProfit FLOAT = @TotalSales - @TotalExpenses;

        -- Возвращаем результат
        SELECT 
            @Year AS [Year],
            @Month AS [Month],
            @TotalSales AS [TotalIncome],
            @TotalPurchases AS [PurchasesExpense],
            @TotalSalaries AS [SalariesExpense],
            @TotalLoans AS [LoansExpense],
            @TotalExpenses AS [TotalExpense],
            @NetProfit AS [NetProfit];
    END;
    """
    run_sql(sp_finance_sql)

    # 6. Stored Procedure: sp_CalculateMaterialsNeeded
    print("\n6.  Создание процедуры sp_CalculateMaterialsNeeded...")
    sp_calc_sql = """
    CREATE OR ALTER PROCEDURE [dbo].[sp_CalculateMaterialsNeeded]
        @ProductID INT,
        @TargetQuantity FLOAT
    AS
    BEGIN
        SET NOCOUNT ON;
        
        SELECT 
            rm.RawName AS [Сырье],
            (i.Quantity * @TargetQuantity) AS [ТребуемоеКоличество],
            u.UnitName AS [ЕдиницаИзмерения],
            rm.Quantity AS [НаСкладеСейчас],
            CASE 
                WHEN rm.Quantity >= (i.Quantity * @TargetQuantity) THEN 'Хватает'
                ELSE 'Нужна закупка'
            END AS [Статус]
        FROM [dbo].[Ingredients] i
        JOIN [dbo].[RawMaterials] rm ON i.RawID = rm.RawID
        JOIN [dbo].[Units] u ON rm.UnitID = u.UnitID
        WHERE i.ProductID = @ProductID;
    END;
    """
    run_sql(sp_calc_sql)

    # 7. Stored Procedure: sp_ClearOldAuditLogs
    print("\n7.  Создание процедуры sp_ClearOldAuditLogs...")
    sp_clear_sql = """
    CREATE OR ALTER PROCEDURE [dbo].[sp_ClearOldAuditLogs]
    AS
    BEGIN
        SET NOCOUNT ON;
        
        DECLARE @DeletedRows INT;
        
        DELETE FROM [dbo].[AuditLogs]
        WHERE LogDate < DATEADD(YEAR, -1, GETDATE());
        
        SET @DeletedRows = @@ROWCOUNT;
        
        SELECT CONCAT('Очистка завершена. Удалено старых логов: ', @DeletedRows) AS [Результат];
    END;
    """
    run_sql(sp_clear_sql)

    print("\n Выполнение скрипта завершено! База данных готова к защите проекта.")

if __name__ == "__main__":
    main()

