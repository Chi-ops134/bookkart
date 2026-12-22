$('.plus-cart').click(function(){
    var id = $(this).attr("pid").toString();
    var eml = this.parentNode.children[1];
    $.ajax({
        type: "GET",
        url: "/pluscart",
        data: {
            prod_id: id
        },
        success: function(data){
            eml.innerText = data.quantity;
            if (document.getElementById("amount")) {
                document.getElementById("amount").innerText = "Rs. " + data.amount;
            }
            if (document.getElementById("totalamount")) {
                document.getElementById("totalamount").innerText = "Rs. " + data.totalamount;
            }
        }
    });
});

$('.minus-cart').click(function(){
    var id = $(this).attr("pid").toString();
    var eml = this.parentNode.children[1];
    $.ajax({
        type: "GET",
        url: "/minuscart",
        data: {
            prod_id: id
        },
        success: function(data){
            eml.innerText = data.quantity;
            if (document.getElementById("amount")) {
                document.getElementById("amount").innerText = "Rs. " + data.amount;
            }
            if (document.getElementById("totalamount")) {
                document.getElementById("totalamount").innerText = "Rs. " + data.totalamount;
            }
        }
    });
});

$('.remove-cart').click(function(){
    var id = $(this).attr("pid").toString();
    var eml = this;
    $.ajax({
        type: "GET",
        url: "/removecart",
        data: {
            prod_id: id
        },
        success: function(data){
            if (document.getElementById("amount")) {
                document.getElementById("amount").innerText = "Rs. " + data.amount;
            }
            if (document.getElementById("totalamount")) {
                document.getElementById("totalamount").innerText = "Rs. " + data.totalamount;
            }
            $(eml).closest('.bk-cart-item').remove(); if (!$('.bk-cart-item').length) window.location.reload();
        }
    });
});

$('.plus-wishlist').click(function(){
    var id = $(this).attr("pid").toString();
    $.ajax({
        type: "GET",
        url: "/pluswishlist",
        data: {
            prod_id: id
        },
        success: function(data){
            window.location.reload();
        }
    });
});

$('.minus-wishlist').click(function(){
    var id = $(this).attr("pid").toString();
    $.ajax({
        type: "GET",
        url: "/minuswishlist",
        data: {
            prod_id: id
        },
        success: function(data){
            window.location.reload();
        }
    });
});
