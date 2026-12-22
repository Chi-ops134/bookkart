

# Create your models here.
from django.db import models
from django.contrib.auth.models import User

# Create your models here.
STATE_CHOICES = (
('Andaman & Nicobar Islands','Andaman & Nicobar Islands'), 
('Andhra Pradesh','Andhra Pradesh'),
('Arunachal Pradesh','Arunachal Pradesh'), 
('Assam','Assam'),
('Bihar','Bihar'), 
('Chandigarh','Chandigarh'), 
('Chattisgarh','Chattisgarh'),
('Dadra & Nagar Haveli','Dadra & Nagar Haveli'), 
('Daman and Diu','Daman and Diu'), 
('Delhi','Delhi'),
('Goa','Goa'),
('Gujrat','Gujrat'), 
('Haryana','Haryana'),
('Himachal Pradesh','Himachal Pradesh'), 
('Jammu & Kashmir','Jammu & Kashmir'), 
('Jharkhand','Jharkhand'), 
('Karnataka','Karnataka'), 
('Kerala','Kerala'), 
('Lakshadweep','Lakshadweep'),
('Madhya Pradesh','Madhya Pradesh'),
('Maharashtra','Maharashtra'), 
('Manipur','Manipur'), 
('Meghalaya','Meghalaya'), 
('Mizoram','Mizoram'), 
('Nagaland','Nagaland'), 
('Odisa','Odisa'), 
('Puducherry','Puducherry'), 
('Punjab','Punjab'), 
('Rajasthan','Rajasthan'), 
('Sikkim','Sikkim'),
('Tamil Nadu','Tamil Nadu'), 
('Telangana','Telangana'), 
('Tripura','Tripura'), 
('Uttarakhand','Uttarakhand'), 
('Uttar Pradesh','Uttar Pradesh'), 
('West Bengal','West Bengal'),
)

CATEGORY_CHOICES=(
    ('1Y','FIRST YEAR'),
    ('2Y','SECOND YEAR'),
    ('3Y','THIRD YEAR'),
    ('4Y','FINAL YEAR'),
    ('GH','MATHS'),
    ('CR','GRAPHICS'),
    ('IC','ENGLISH'),
    ('MS','GRAPH THEORY'),
    ('ML','LABCOAT'),
    ('NV','NOVELS'),
    ('OT','OTHER PRODUCTS'),
)


class Product(models.Model):
    title = models.CharField(max_length=100)
    selling_price = models.FloatField()
    discounted_price = models.FloatField()
    description = models.TextField()
    composition = models.TextField(default='')
    prodapp = models.TextField(default='')
    category = models.CharField(choices=CATEGORY_CHOICES, max_length=2)
    product_image = models.ImageField(upload_to='product')

    # The six pictures that came with the project are plain placeholders, so the
    # site draws a proper cover for those (and for items with no photo) instead.
    PLACEHOLDERS = {'maths.jpeg', 'graphics.jpeg', 'english.jpeg', 'engmaths.jpeg', 'labcoat.jpeg', 'calculator.jpeg'}

    @property
    def has_photo(self):
        return bool(self.product_image) and self.product_image.name.split('/')[-1] not in self.PLACEHOLDERS

    @property
    def look(self):
        return (self.id or 0) % 7

    @property
    def saving(self):
        return max(0, self.selling_price - self.discounted_price)

    def __str__(self):
        return self.title

class Customer(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    locality = models.CharField(max_length=200)
    city = models.CharField(max_length=50)
    mobile = models.IntegerField(default=0)
    zipcode = models.IntegerField()
    state = models.CharField(choices=STATE_CHOICES,max_length=100)
    def __str__(self):
        return self.name

class Cart(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    product = models.ForeignKey(Product,on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    @property
    def total_cost(self):
        return self.quantity * self.product.discounted_price

STATUS_CHOICES = (
    ('Accepted','Accepted'),
    ('Packed','Packed'),
    ('On The Way','On The Way'),
    ('Delivered','Delivered'),
    ('Cancel','Cancel'),
    ('Pending','Pending'),
)

class Payment(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE) 
    amount = models.FloatField()
    razorpay_order_id = models.CharField(max_length=100,blank=True,null=True)
    razorpay_payment_status = models.CharField(max_length=100,blank=True,null=True)
    razorpay_payment_id = models.CharField(max_length=100,blank=True,null=True)
    paid = models.BooleanField(default=False)

class OrderPlaced(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE) 
    customer = models.ForeignKey(Customer,on_delete=models.CASCADE)
    product = models.ForeignKey(Product,on_delete=models.CASCADE) 
    quantity = models.PositiveIntegerField(default=1)
    ordered_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=50,choices=STATUS_CHOICES, default='Pending')
    payment = models.ForeignKey(Payment,on_delete=models.CASCADE,null=True,blank=True)
    @property
    def total_cost(self):
        return self.quantity * self.product.discounted_price

class Attempt(models.Model):
    """One login, register or password reset try. Used by ratelimit.py and cleared after a few minutes."""
    key = models.CharField(max_length=64)
    at = models.DateTimeField()

    class Meta:
        indexes = [models.Index(fields=['key', 'at'], name='attempt_key_at')]

class Wishlist(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    product = models.ForeignKey(Product,on_delete=models.CASCADE)