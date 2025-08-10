// Simple client-side cart handling (localStorage)
(function(){
  function getCart(){ return JSON.parse(localStorage.getItem('cart')||'[]'); }
  function setCart(c){ localStorage.setItem('cart', JSON.stringify(c)); document.getElementById('cart-count').innerText = c.length; }
  document.addEventListener('DOMContentLoaded', function(){
    try{ document.getElementById('cart-count').innerText = getCart().length; }catch(e){}
    document.body.addEventListener('click', function(ev){
      var btn = ev.target;
      if(btn && btn.id === 'add-to-cart'){
        var id = btn.dataset.id, price = btn.dataset.price;
        var cart = getCart();
        cart.push({id: parseInt(id), price: price, qty:1});
        setCart(cart);
        alert('Added to cart');
      }
    });
  });
})();
