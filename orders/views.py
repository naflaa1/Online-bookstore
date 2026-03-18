from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Order, OrderItem
from .forms import CheckoutForm
from cart.views import get_or_create_cart

@login_required
def checkout_view(request):
    cart = get_or_create_cart(request)

    if not cart.items.exists():
        messages.warning(request, 'Your cart is empty!')
        return redirect('cart:cart')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.total_amount = cart.total_price
            order.save()

            # Create order items
            for item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    book=item.book,
                    quantity=item.quantity,
                    price=item.book.get_price
                )

            # Clear cart
            cart.items.all().delete()

            messages.success(request, f'Order {order.order_number} placed successfully!')
            return redirect('orders:order_detail', order_number=order.order_number)
    else:
        initial_data = {
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
            'phone': request.user.phone,
            'address': request.user.address,
            'city': request.user.city,
            'country': request.user.country,
            'postal_code': request.user.postal_code,
        }
        form = CheckoutForm(initial=initial_data)

    context = {
        'form': form,
        'cart': cart,
    }
    return render(request, 'orders/checkout.html', context)


@login_required
def order_history_view(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'orders/order_history.html', {'orders': orders})


@login_required
def order_detail_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})


@login_required
def cancel_order_view(request, order_number):
    """Delete a pending order (user-owned)."""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)

    if order.status != 'pending':
        messages.error(request, 'Only pending orders can be deleted.')
        return redirect('orders:order_detail', order_number=order_number)

    if request.method == 'POST':
        order.delete()
        messages.success(request, 'Order has been deleted successfully.')
        return redirect('orders:order_history')

    return redirect('orders:order_detail', order_number=order_number)
