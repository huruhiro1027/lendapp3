from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Prefetch
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CategoryForm, EquipmentForm
from .models import Category, Equipment, Loan


# 一覧（ログイン不要）
def equipment_list(request):
    categories = Category.objects.all()
    category_id = request.GET.get("category")
    selected = None
    for category in categories:
        if str(category.pk) == category_id:
            selected = category
            break

    active_loans = Loan.objects.filter(returned_at__isnull=True).select_related("borrower")
    items = Equipment.objects.select_related("category").prefetch_related(
        Prefetch("loans", queryset=active_loans, to_attr="active_loans")
    )
    if selected:
        items = items.filter(category_id=selected.pk)
    return render(request, "equipment/list.html", {
        "items": items,
        "categories": categories,
        "selected": selected,
        "today": timezone.localdate(),
    })


# 登録
@login_required
def equipment_create(request):
    if request.method == "POST":
        form = EquipmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("equipment:list")
    else:
        form = EquipmentForm()
    return render(request, "equipment/form.html", {"form": form})


# 編集（instance=item が「更新」の目印）
@login_required
def equipment_update(request, pk):
    item = get_object_or_404(Equipment, pk=pk)
    if request.method == "POST":
        form = EquipmentForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect("equipment:list")
    else:
        form = EquipmentForm(instance=item)
    return render(request, "equipment/form.html", {"form": form})


# 削除（GET は確認画面、POST で削除）
@login_required
def equipment_delete(request, pk):
    item = get_object_or_404(Equipment, pk=pk)
    if request.method == "POST":
        item.delete()
        return redirect("equipment:list")
    return render(request, "equipment/confirm_delete.html", {"item": item})


@login_required
@require_POST
@transaction.atomic
def equipment_lend(request, pk):
    item = get_object_or_404(Equipment.objects.select_for_update(), pk=pk)
    days = request.POST.get("days", "7")
    if days not in ("3", "7", "14"):
        return HttpResponseBadRequest("貸出期間は3日・7日・14日から選んでください。")
    if item.status == "available" and item.current_loan is None:
        Loan.objects.create(
            equipment=item,
            borrower=request.user,
            due_date=timezone.localdate() + timedelta(days=int(days)),
        )
        item.status = "lent"
        item.save(update_fields=["status"])
    return redirect("equipment:list")


@login_required
@require_POST
@transaction.atomic
def equipment_return(request, pk=None, loan_pk=None):
    if loan_pk is not None:
        loan = get_object_or_404(Loan, pk=loan_pk, borrower=request.user)
        pk = loan.equipment_id
    item = get_object_or_404(Equipment.objects.select_for_update(), pk=pk)
    active = item.current_loan
    if active and active.borrower_id == request.user.pk and (
        loan_pk is None or active.pk == loan_pk
    ):
        active.returned_at = timezone.now()
        active.save(update_fields=["returned_at"])
        item.status = "available"
        item.save(update_fields=["status"])
    return redirect("equipment:my_loans" if loan_pk is not None else "equipment:list")


@login_required
def my_loans(request):
    loans = Loan.objects.filter(borrower=request.user).select_related("equipment")
    return render(request, "equipment/my_loans.html", {
        "loans": loans, "today": timezone.localdate(),
    })


@login_required
def equipment_history(request, pk):
    item = get_object_or_404(Equipment, pk=pk)
    return render(request, "equipment/history.html", {
        "item": item, "loans": item.loans.select_related("borrower"),
        "today": timezone.localdate(),
    })


@login_required
def category_list(request):
    return render(request, "equipment/category_list.html", {"categories": Category.objects.all()})


# 備品の登録・編集と同じように、POSTされた内容をフォームで確認する
@login_required
def category_create(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("equipment:category_list")
    else:
        form = CategoryForm()
    return render(request, "equipment/category_form.html", {"form": form})


@login_required
def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            return redirect("equipment:category_list")
    else:
        form = CategoryForm(instance=category)
    return render(request, "equipment/category_form.html", {
        "form": form, "category": category,
    })


@login_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        category.delete()
        return redirect("equipment:category_list")
    return render(request, "equipment/category_confirm_delete.html", {"category": category})
