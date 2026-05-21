from django.contrib import admin
from .models import Unit, Position, Employee, RawMaterial, Product, Ingredient, Budget, PurchaseRaw, Sale, Production

admin.site.register(Unit)
admin.site.register(Position)
admin.site.register(Employee)
admin.site.register(RawMaterial)
admin.site.register(Product)
admin.site.register(Ingredient)
admin.site.register(Budget)
admin.site.register(PurchaseRaw)
admin.site.register(Sale)
admin.site.register(Production)
