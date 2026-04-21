from django.db import models

class Product(models.Model):
    query = models.CharField(max_length=200)  # Le terme recherché par l'utilisateur
    name = models.CharField(max_length=500)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image_url = models.URLField(max_length=500, blank=True)
    source = models.CharField(max_length=200)  # Nom du site marchand
    product_url = models.URLField(max_length=500)  # Lien vers le produit
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['price']  # Tri par prix par défaut

    def __str__(self):
        return f"{self.name} - {self.price} €"