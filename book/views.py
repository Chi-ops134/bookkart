from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.urls import reverse
from django.views import View
import razorpay
from difflib import get_close_matches
import re
from . models import CATEGORY_CHOICES, Cart, Customer, OrderPlaced, Payment, Product, Wishlist
from . forms import CustomerProfileForm, CustomerRegistrationForm, BookSellForm
from django.contrib import messages
from django.contrib.auth import login
from django.db.models import Q
from django.conf import settings
from django.contrib.auth.decorators import login_required 
from django.utils.decorators import method_decorator

# Create your views here.
SORTS = {'new': '-id', 'low': 'discounted_price', 'high': '-discounted_price', 'title': 'title'}

def sort_books(request, books):
    sort = request.GET.get('sort')
    sort = sort if sort in SORTS else 'new'
    return books.order_by(SORTS[sort]), sort

def words_in(text):
    return re.findall(r'[a-z0-9+#]+', text.lower())

def find_books(query):
    """Search titles, authors, subjects and years. Returns (books, exact)."""
    wanted = [w for w in words_in(query) if w not in ('the', 'a', 'an', 'of', 'and', 'for', 'book', 'books')] or words_in(query)
    if not wanted:
        return [], True
    names = dict(CATEGORY_CHOICES)
    shop = []
    for p in Product.objects.order_by('-id'):
        text = ' '.join(words_in(f'{p.title} {p.composition} {p.prodapp} {p.description} {names.get(p.category, "")}'))
        shop.append((p, ' ' + ' '.join(words_in(p.title)), ' ' + text))

    # A word counts when something in the listing starts with it. Longer words can match anywhere.
    def hit(word, text):
        return ' ' + word in text or (len(word) > 4 and word in text)

    def look(words, need_all):
        found = []
        for p, title, text in shop:
            hits = sum(hit(w, text) for w in words)
            if hits == len(words) or (hits and not need_all):
                found.append((-hits, -sum(hit(w, title) for w in words), len(found), p))
        return [f[-1] for f in sorted(found, key=lambda f: f[:3])]

    exact = look(wanted, True)
    if exact:
        return exact, True
    # Fix small spelling mistakes, then settle for listings that match some of the words
    known = {w for _, _, text in shop for w in text.split() if len(w) > 3}
    fixed = [w if any(hit(w, t) for _, _, t in shop) else (get_close_matches(w, known, 1, .8) or [w])[0] for w in wanted]
    return look(fixed, True) or look(fixed, False), False

@login_required
def home(request):
    totalitem = 0
    wishitem = 0
    if request.user.is_authenticated:
        totalitem = len(Cart.objects.filter(user=request.user))
        wishitem = len(Wishlist.objects.filter(user=request.user))
    everything = list(Product.objects.order_by('-id'))
    latest = everything[:12]
    piles = [everything[n:28:4] for n in range(4)]
    bargains = sorted(everything, key=lambda p: p.discounted_price)[:12]
    total = len(everything)
    return render(request, "home.html", locals())

@login_required
def about(request):
    totalitem = 0
    wishitem = 0
    if request.user.is_authenticated:
        totalitem = len(Cart.objects.filter(user=request.user))
        wishitem = len(Wishlist.objects.filter(user=request.user))
    return render(request, "about.html", locals())

@login_required
def contact(request):
    totalitem = 0
    wishitem = 0
    if request.user.is_authenticated:
        totalitem = len(Cart.objects.filter(user=request.user))
        wishitem = len(Wishlist.objects.filter(user=request.user))
    return render(request, "contact.html", locals())

@method_decorator(login_required, name='dispatch')
class CategoryView(View):
    def get(self, request, val):
        totalitem = 0
        wishitem = 0
        if request.user.is_authenticated:
            totalitem = len(Cart.objects.filter(user=request.user))
            wishitem = len(Wishlist.objects.filter(user=request.user))
        product = Product.objects.filter(category=val)
        title = Product.objects.filter(category=val).values('title')
        shelf_name = dict(CATEGORY_CHOICES).get(val, 'Books').capitalize()
        product, sort = sort_books(request, product)
        return render(request, "category.html", locals())

@method_decorator(login_required, name='dispatch')
class CategoryTitle(View):
    def get(self, request, val):
        product = Product.objects.filter(title=val)
        title = Product.objects.filter(category=product[0].category).values('title') if product.exists() else []
        totalitem = 0
        wishitem = 0
        if request.user.is_authenticated:
            totalitem = len(Cart.objects.filter(user=request.user))
            wishitem = len(Wishlist.objects.filter(user=request.user))
        return render(request, "category.html", locals())

@method_decorator(login_required, name='dispatch')
class ProductDetail(View):
    def get(self, request, pk):
        product = Product.objects.get(pk=pk)
        wishlist = Wishlist.objects.filter(Q(product=product) & Q(user=request.user))
        related = Product.objects.filter(category=product.category).exclude(pk=pk).order_by('-id')[:6]
        
        totalitem = 0
        wishitem = 0
        if request.user.is_authenticated:
            totalitem = len(Cart.objects.filter(user=request.user))
            wishitem = len(Wishlist.objects.filter(user=request.user))
        return render(request, "productdetail.html", locals())


class CustomerRegistrationView(View):
    def get(self, request):
        form = CustomerRegistrationForm()
        totalitem = 0
        wishitem = 0
        if request.user.is_authenticated:
            totalitem = len(Cart.objects.filter(user=request.user))
            wishitem = len(Wishlist.objects.filter(user=request.user))
        return render(request, 'customerregistration.html', locals())
    def post(self, request):
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to BookKart, {user.username}!")
            return redirect("home")
        else:
            messages.warning(request, "Invalid Input Data")
        return render(request, 'customerregistration.html', locals())

@method_decorator(login_required, name='dispatch')
class ProfileView(View):
    def get(self, request):
        form = CustomerProfileForm()
        totalitem = 0
        wishitem = 0
        if request.user.is_authenticated:
            totalitem = len(Cart.objects.filter(user=request.user))
            wishitem = len(Wishlist.objects.filter(user=request.user))
        return render(request, 'profile.html', locals())
    def post(self, request):
        form = CustomerProfileForm(request.POST)
        if form.is_valid():
            user = request.user
            name = form.cleaned_data['name']
            locality = form.cleaned_data['locality']
            city = form.cleaned_data['city']
            mobile = form.cleaned_data['mobile']
            state = form.cleaned_data['state']
            zipcode = form.cleaned_data['zipcode']

            reg = Customer(user=user, name=name, locality=locality, mobile=mobile, city=city, state=state, zipcode=zipcode)
            reg.save()
            messages.success(request, "Congratulations! Profile Saved Successfully")
        else:
            messages.warning(request, "Invalid Input Data")
        return render(request, 'profile.html', locals())

@login_required
def address(request):
    add = Customer.objects.filter(user=request.user)
    totalitem = 0
    wishitem = 0
    if request.user.is_authenticated:
        totalitem = len(Cart.objects.filter(user=request.user))
        wishitem = len(Wishlist.objects.filter(user=request.user))
    return render(request, 'address.html', locals())

@method_decorator(login_required, name='dispatch')
class updateAddress(View):
    def get(self, request, pk):
        try:
            add = Customer.objects.get(pk=pk, user=request.user)
        except Customer.DoesNotExist:
            return redirect("address")
        form = CustomerProfileForm(instance=add)
        totalitem = 0
        wishitem = 0
        if request.user.is_authenticated:
            totalitem = len(Cart.objects.filter(user=request.user))
            wishitem = len(Wishlist.objects.filter(user=request.user))
        return render(request, 'updateAddress.html', locals())
    def post(self, request, pk):
        form = CustomerProfileForm(request.POST)
        if form.is_valid():
            try:
                add = Customer.objects.get(pk=pk, user=request.user)
                add.name = form.cleaned_data['name']
                add.locality = form.cleaned_data['locality']
                add.city = form.cleaned_data['city']
                add.mobile = form.cleaned_data['mobile']
                add.state = form.cleaned_data['state']
                add.zipcode = form.cleaned_data['zipcode']
                add.save()
                messages.success(request, "Congratulations! Profile Updated Successfully")
            except Customer.DoesNotExist:
                messages.warning(request, "Address not found")
        else:
            messages.warning(request, "Invalid Input Data")
        return redirect("address")

@login_required
def add_to_cart(request):
    user = request.user
    product_id = request.GET.get('prod_id')
    if product_id:
        product = Product.objects.get(id=product_id)
        cart_item, created = Cart.objects.get_or_create(user=user, product=product)
        if not created:
            cart_item.quantity += 1
            cart_item.save()
    return redirect("/cart")

@login_required
def show_cart(request):
    user = request.user
    cart = Cart.objects.filter(user=user)
    amount = 0
    for p in cart:
        value = p.quantity * p.product.discounted_price
        amount = amount + value
    totalamount = amount + 40 if cart.exists() else 0
    totalitem = 0
    wishitem = 0
    if request.user.is_authenticated:
        totalitem = len(Cart.objects.filter(user=request.user))
        wishitem = len(Wishlist.objects.filter(user=request.user))
    return render(request, 'addtocart.html', locals())

@login_required
def show_wishlist(request):
    user = request.user
    totalitem = 0
    wishitem = 0
    if request.user.is_authenticated:
        totalitem = len(Cart.objects.filter(user=request.user))
        wishitem = len(Wishlist.objects.filter(user=request.user))
    product = Wishlist.objects.filter(user=user)
    return render(request, "wishlist.html", locals())

@login_required
def sell_book(request):
    totalitem = 0
    wishitem = 0
    if request.user.is_authenticated:
        totalitem = len(Cart.objects.filter(user=request.user))
        wishitem = len(Wishlist.objects.filter(user=request.user))
    if request.method == 'POST':
        form = BookSellForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Congratulations! Your book has been listed for sale.")
            return redirect('home')
        else:
            messages.warning(request, "Invalid Input Data")
    else:
        form = BookSellForm(initial={k: request.GET[k] for k in ('title', 'discounted_price') if request.GET.get(k)})
    return render(request, 'sell.html', locals())
    
@method_decorator(login_required, name='dispatch')
class checkout(View):
    def get(self, request):
        totalitem = 0
        wishitem = 0
        if request.user.is_authenticated:
            totalitem = len(Cart.objects.filter(user=request.user))
            wishitem = len(Wishlist.objects.filter(user=request.user))
        user = request.user 
        add = Customer.objects.filter(user=user) 
        cart_items = Cart.objects.filter(user=user)  
        famount = 0
        for p in cart_items:
            value = p.quantity * p.product.discounted_price
            famount = famount + value
        totalamount = famount + 40
        razoramount = int(totalamount * 100)
        
        order_id = "order_demo_12345"
        order_status = "created"
        try:
            client = razorpay.Client(auth=(settings.RAZOR_KEY_ID, settings.RAZOR_KEY_SECRET))
            data = { "amount": razoramount, "currency": "INR", "receipt": "order_rcptid_12"}
            payment_response = client.order.create(data=data)
            order_id = payment_response.get('id', order_id)
            order_status = payment_response.get('status', order_status)
        except Exception as e:
            print("Razorpay client fallback mode active:", e)

        if order_status == 'created':
             payment = Payment(
                 user=user,
                 amount=totalamount,
                 razorpay_order_id=order_id,
                 razorpay_payment_status=order_status
             )
             payment.save()
        return render(request, 'checkout.html', locals())

@login_required
def payment_done(request):
    order_id = request.GET.get('order_id') 
    payment_id = request.GET.get('payment_id') 
    cust_id = request.GET.get('cust_id') 
    user = request.user 
    customer = Customer.objects.get(id=cust_id) if cust_id else Customer.objects.filter(user=user).first()
    
    payment = Payment.objects.filter(razorpay_order_id=order_id).first()
    if not payment:
        payment = Payment.objects.create(user=user, amount=0, razorpay_order_id=order_id, razorpay_payment_status='created')
    
    payment.paid = True
    payment.razorpay_payment_id = payment_id or 'pay_demo_12345'
    payment.save()
    
    cart = Cart.objects.filter(user=user) 
    for c in cart:
        OrderPlaced(user=user, customer=customer, product=c.product, quantity=c.quantity, payment=payment).save()
        c.delete()
    return redirect("orders")

@login_required
def orders(request):
    totalitem = 0
    wishitem = 0
    if request.user.is_authenticated:
        totalitem = len(Cart.objects.filter(user=request.user))
        wishitem = len(Wishlist.objects.filter(user=request.user))
    order_placed = OrderPlaced.objects.filter(user=request.user) 
    return render(request, 'orders.html', locals())

@login_required
def plus_cart(request):
    if request.method == 'GET':
        prod_id = request.GET['prod_id']
        c = Cart.objects.get(Q(product=prod_id) & Q(user=request.user))
        c.quantity += 1
        c.save()
        user = request.user
        cart = Cart.objects.filter(user=user)
        amount = 0
        for p in cart:
            value = p.quantity * p.product.discounted_price
            amount = amount + value
        totalamount = amount + 40
        data = {
            'quantity': c.quantity,
            'amount': amount,
            'totalamount': totalamount
        }
        return JsonResponse(data)

@login_required
def minus_cart(request):
    if request.method == 'GET':
        prod_id = request.GET['prod_id']
        c = Cart.objects.get(Q(product=prod_id) & Q(user=request.user))
        if c.quantity > 1:
            c.quantity -= 1
            c.save()
        user = request.user
        cart = Cart.objects.filter(user=user)
        amount = 0
        for p in cart:
            value = p.quantity * p.product.discounted_price
            amount = amount + value
        totalamount = amount + 40
        data = {
            'quantity': c.quantity,
            'amount': amount,
            'totalamount': totalamount
        }
        return JsonResponse(data)

@login_required
def remove_cart(request):
    if request.method == 'GET':
        prod_id = request.GET['prod_id']
        c = Cart.objects.get(Q(product=prod_id) & Q(user=request.user))
        c.delete()
        user = request.user
        cart = Cart.objects.filter(user=user)
        amount = 0
        for p in cart:
            value = p.quantity * p.product.discounted_price
            amount = amount + value
        totalamount = amount + 40 if cart.exists() else 0
        data = {
            'amount': amount,
            'totalamount': totalamount
        }
        return JsonResponse(data)

@login_required
def plus_wishlist(request):
    if request.method == 'GET':
        prod_id = request.GET['prod_id']
        product = Product.objects.get(id=prod_id)
        user = request.user
        Wishlist.objects.get_or_create(user=user, product=product)
        data = {
            'message': 'Wishlist Added Successfully',
        }
        return JsonResponse(data)

@login_required
def minus_wishlist(request):
    if request.method == 'GET':
        prod_id = request.GET['prod_id']
        product = Product.objects.get(id=prod_id)
        user = request.user
        Wishlist.objects.filter(user=user, product=product).delete()
        data = {
            'message': 'Wishlist Removed Successfully',
        }
        return JsonResponse(data)

@login_required
def search(request):
    query = request.GET.get('search', '').strip()
    totalitem = len(Cart.objects.filter(user=request.user))
    wishitem = len(Wishlist.objects.filter(user=request.user))
    product, exact = find_books(query)
    if not product:
        others = Product.objects.order_by('-id')[:12]
    return render(request, "search.html", locals())

@login_required
def suggest(request):
    """Matches shown under the search box while typing."""
    found, _ = find_books(request.GET.get('q', ''))
    return JsonResponse({'books': [
        {'title': p.title, 'by': p.composition, 'price': f'{p.discounted_price:.0f}', 'url': reverse('product-detail', args=[p.id])}
        for p in found[:6]
    ]})

@login_required
def all_books(request):
    totalitem = len(Cart.objects.filter(user=request.user))
    wishitem = len(Wishlist.objects.filter(user=request.user))
    shelf_name = 'Every book'
    product, sort = sort_books(request, Product.objects.all())
    return render(request, "category.html", locals())
