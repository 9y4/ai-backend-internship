from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ProductForm
from .models import Product


def product_list(request):
    return render(request, "catalog/list.html", {
        "products": Product.objects.select_related("category")
    })


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, "catalog/detail.html", {"product": product})


@login_required
def product_form(request, pk=None):
    product = get_object_or_404(Product, pk=pk) if pk is not None else None
    form = ProductForm(
        request.POST if request.method == "POST" else None,
        instance=product
    )

    if request.method == "POST" and form.is_valid():
        product = form.save()
        return redirect("catalog:detail", pk=product.pk)

    return render(request, "catalog/form.html", {"form": form})


@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == "POST":
        product.delete()
        return redirect("catalog:list")

    return render(request, "catalog/delete.html", {"product": product})
